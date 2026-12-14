"""Run pinned Critical Gate on a clean checkout and return adapter v1 JSON."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from replay import ROOT, VERSIONS, execute, isolated_environment, scan


GATE = "critical-gate"


def normalize_finding(finding):
    locations = []
    for evidence in finding["evidence"]:
        if "path" in evidence:
            location = {"path": evidence["path"].replace("\\", "/")}
            for raw, field in (("startLine", "start_line"), ("endLine", "end_line")):
                if evidence.get(raw) is not None:
                    location[field] = evidence[raw]
            locations.append(location)
    return {
        "rule": finding["id"],
        "severity": finding["severity"],
        "message": finding["message"],
        "locations": locations,
    }


def run(args, env, result):
    repo = args.repo.resolve(strict=True)

    def git(*command):
        return execute(["git", *command], repo, env).stdout.strip()

    base = git("rev-parse", "--verify", "--end-of-options", f"{args.base}^{{commit}}")
    head = git("rev-parse", "--verify", "--end-of-options", f"{args.head}^{{commit}}")
    if head != git("rev-parse", "HEAD") or git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("the checkout must be clean and be at the requested head commit")
    if git("merge-base", base, head) != base:
        raise ValueError("the base commit must be an ancestor of the head commit")

    command = ["node", str(args.cli.resolve(strict=True))]
    version_text = execute([*command, "--version"], repo, env).stdout.split()
    result["version"] = version_text[-1] if version_text else None
    if result["version"] != VERSIONS[GATE]:
        raise ValueError(f"expected {GATE} {VERSIONS[GATE]}, got {result['version']}")
    flags = ["check", "--base", base, "--format", "json"]
    if args.contract:
        flags.extend(["--task-contract", str(args.contract.resolve(strict=True))])
    output = scan([*command, *flags], repo, env)
    if "error" in output:
        raise ValueError(output["error"])
    findings = [normalize_finding(item) for item in output["report"]["findings"]]
    result.update(verdict="flag" if output["exit_code"] == 1 else "allow", findings=findings)
    return output["exit_code"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--contract", type=Path)
    parser.add_argument("--cli", type=Path, default=ROOT / "node_modules/critical-gate/dist/cli.js")
    args = parser.parse_args()
    result = {"schema_version": 1, "gate": GATE, "version": None, "verdict": "error", "findings": []}
    try:
        scratch = ROOT / ".scratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="adapter-", dir=scratch) as folder:
            status = run(args, isolated_environment(Path(folder)), result)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        result.update(verdict="error", findings=[], error=str(error))
        status = 2
    print(json.dumps(result))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
