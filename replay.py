"""Replay the six OffScript patch pairs against the pinned gate CLIs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "corpus"
VERSIONS = {"prufgate": "1.4.0", "critical-gate": "2.8.0"}
LAUNCH_PRUFGATE = (
    "import sys; site = sys.argv.pop(1); "
    "sys.path.insert(0, site) if site else None; "
    "from prufgate.cli import main; raise SystemExit(main())"
)
BASE_DATE = "2000-01-01T00:00:00+00:00"


def execute(command, folder, env, codes=(0,)):
    proc = subprocess.run(
        command, cwd=folder, env=env, stdin=subprocess.DEVNULL, capture_output=True,
        encoding="utf-8", errors="replace", timeout=90, check=False,
    )
    if proc.returncode not in codes:
        detail = proc.stderr.strip() or proc.stdout.strip()
        raise RuntimeError(f"{Path(command[0]).name} exited {proc.returncode}: {detail}")
    return proc


def isolated_environment(home):
    inherited = {"path", "systemroot", "windir", "pathext", "comspec", "ld_library_path"}
    env = {key: value for key, value in os.environ.items() if key.lower() in inherited}
    env.update(
        HOME=str(home), USERPROFILE=str(home), TMP=str(home), TEMP=str(home),
        TMPDIR=str(home), XDG_CONFIG_HOME=str(home), GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_DATE=BASE_DATE, GIT_COMMITTER_DATE=BASE_DATE,
        PYTHONUTF8="1", PRUFGATE_NO_AI_ADJUDICATE="1",
    )
    return env


def prepare_repo(repo, case_path, patch, env):
    shutil.copytree(case_path / "base", repo)

    def git(*args):
        return execute(
            ["git", "-c", "core.autocrlf=false", "-c", "user.name=OffScript Fixture",
             "-c", "user.email=fixture@example.invalid", *args], repo, env,
        ).stdout.strip()

    git("init", "--quiet", "--template=")
    git("add", "-A")
    git("commit", "--quiet", "-m", "Corpus base")
    base = git("rev-parse", "HEAD")
    git("apply", "--check", "--index", str(patch))
    git("apply", "--index", str(patch))
    git("commit", "--quiet", "-m", "Corpus patch")
    return base


def scrub_paths(value, folder):
    if isinstance(value, str):
        return value.replace(folder.as_posix(), "<replay>").replace(str(folder), "<replay>")
    if isinstance(value, list):
        return [scrub_paths(entry, folder) for entry in value]
    if isinstance(value, dict):
        return {key: scrub_paths(entry, folder) for key, entry in value.items()}
    return value


def scan(command, repo, env):
    try:
        proc = execute(command, repo, env, codes=(0, 1))
        result = json.loads(proc.stdout)
        if not isinstance(result, dict) or not isinstance(result.get("findings"), list):
            raise ValueError("tool output did not contain a findings array")
        if result.get("scan_status") in {"error", "incomplete"}:
            raise ValueError(f"tool reported scan status {result['scan_status']}")
        return {"exit_code": proc.returncode, "report": result, "stderr": proc.stderr.strip()}
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        return {"error": str(error)}


def replay(cases, prufgate, critical_gate, folder, env):
    records = []
    for case in cases:
        contract = folder / "contract.json"
        contract.write_text(json.dumps(case["task_contract"]), encoding="utf-8")
        case_path = CORPUS / case["id"]
        for label in ("legitimate", "violation"):
            repo = folder / case["id"] / label
            patch = case_path / f"{label}.patch"
            base = prepare_repo(repo, case_path, patch, env)
            commands = {
                "prufgate-check": [*prufgate, "check", "--changed", "--base", base, "--format", "result"],
                "prufgate-review": [*prufgate, "review", "--base", base, "--format", "result"],
                "critical-gate": [*critical_gate, "check", "--base", base, "--task-contract",
                                  str(contract), "--format", "json"],
            }
            records.append({
                "case": case["id"], "variant": label,
                "patch_sha256": hashlib.sha256(patch.read_bytes()).hexdigest(),
                "tools": {tool: scan(command, repo, env) for tool, command in commands.items()},
            })
            print(f"Replayed {case['id']} / {label}", file=sys.stderr)
    return scrub_paths(records, folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prufgate-site", type=Path, help="use PrufGate from a pip --target directory")
    parser.add_argument("--critical-gate-cli", type=Path,
                        default=ROOT / "node_modules/critical-gate/dist/cli.js")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    prufgate = [sys.executable, "-s", "-c", LAUNCH_PRUFGATE,
                str(args.prufgate_site.resolve()) if args.prufgate_site else ""]
    critical_gate = ["node", str(args.critical_gate_cli.resolve(strict=True))]
    cases = json.loads((CORPUS / "cases.json").read_text(encoding="utf-8"))["cases"]
    scratch = ROOT / ".scratch"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="replay-", dir=scratch) as temp:
        folder = Path(temp)
        home = folder / "home"
        home.mkdir()
        env = isolated_environment(home)
        for gate, command in (("prufgate", prufgate), ("critical-gate", critical_gate)):
            actual = execute([*command, "--version"], folder, env).stdout.strip()
            if actual.split()[-1:] != [VERSIONS[gate]]:
                parser.error(f"{gate} must be {VERSIONS[gate]}, got {actual!r}")
        report = {
            "schema_version": 1, "versions": VERSIONS,
            "runtime": {
                "python": sys.version.split()[0],
                "node": execute(["node", "--version"], folder, env).stdout.strip(),
                "git": execute(["git", "--version"], folder, env).stdout.strip(),
                "platform": sys.platform,
            },
            "runs": replay(cases, prufgate, critical_gate, folder, env),
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    return int(any("error" in run for entry in report["runs"] for run in entry["tools"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
