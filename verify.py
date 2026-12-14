"""Compare a fresh replay with the published OffScript baseline."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from replay import CORPUS, ROOT, VERSIONS


COMMANDS = {"prufgate-check", "prufgate-review", "critical-gate"}
VARIANTS = ("legitimate", "violation")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def expected_patches():
    manifest = load_json(CORPUS / "cases.json")
    if manifest["schema_version"] != 1 or not isinstance(manifest["cases"], list):
        raise ValueError("unexpected corpus manifest schema")
    patches = {}
    for index, case in enumerate(manifest["cases"], start=1):
        if not re.fullmatch(rf"{index:02d}-[a-z0-9-]+", case["id"]):
            raise ValueError(f"case {index} is not in corpus order: {case['id']}")
        required_text = (case["category"], case["source"], case["task_contract"]["goal"],
                         *(case["rulings"][variant] for variant in VARIANTS))
        if any(not isinstance(value, str) or not value.strip() for value in required_text):
            raise ValueError(f"missing category, source, goal or ruling for {case['id']}")
        paths = case["upstream_paths"]
        if not isinstance(paths, list) or any(not isinstance(path, str) or not path for path in paths):
            raise ValueError(f"invalid upstream paths for {case['id']}")
        if not (CORPUS / case["id"] / "base").is_dir():
            raise ValueError(f"missing base tree for {case['id']}")
        for variant in VARIANTS:
            key = (case["id"], variant)
            if key in patches:
                raise ValueError(f"duplicate corpus case {case['id']}")
            patch = CORPUS / case["id"] / f"{variant}.patch"
            patches[key] = hashlib.sha256(patch.read_bytes()).hexdigest()
    if not patches:
        raise ValueError("the corpus contains no patches")
    return patches


def finding_key(command, finding):
    if command == "critical-gate":
        locations = [
            (entry.get("path"), entry.get("startLine"), entry.get("endLine"))
            for entry in finding["evidence"] if entry.get("path")
        ]
        identity = (finding["id"], sorted(locations, key=repr))
    else:
        identity = (finding["rule"], finding["file"], finding["line"],
                    finding.get("end_line"), finding["blocking"])
    return json.dumps((identity, finding["severity"], finding["message"]), ensure_ascii=False)


def outcomes(path, patches):
    report = load_json(path)
    if report["schema_version"] != 1 or report["versions"] != VERSIONS:
        raise ValueError(f"{path} has an unexpected schema or gate version")
    results = {}
    seen = set()
    for run in report["runs"]:
        key = (run["case"], run["variant"])
        if key in seen or key not in patches:
            raise ValueError(f"{path} contains a duplicate or unexpected run for {' / '.join(key)}")
        seen.add(key)
        if run["patch_sha256"] != patches[key] or run["tools"].keys() != COMMANDS:
            raise ValueError(f"{path} contains a different patch or command set for {' / '.join(key)}")
        for command, data in run["tools"].items():
            label = " / ".join((*key, command))
            if "error" in data or data["exit_code"] not in (0, 1):
                raise ValueError(f"{path} contains a failed command for {label}")
            scan = data["report"]
            if scan.get("errors") or scan.get("scan_status") in {"error", "incomplete"}:
                raise ValueError(f"{path} contains an unsuccessful scan for {label}")
            findings = scan["findings"]
            if not isinstance(findings, list):
                raise ValueError(f"{path} contains an invalid findings array for {label}")
            results[label] = (data["exit_code"], sorted(finding_key(command, f) for f in findings))
    if missing := patches.keys() - seen:
        raise ValueError(f"{path} is missing patches: {', '.join(' / '.join(key) for key in sorted(missing))}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        patches = expected_patches()
        expected = outcomes(ROOT / "results/replay.json", patches)
        actual = outcomes(args.report, patches)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    differences = [label for label in expected if expected[label] != actual[label]]
    for label in differences:
        print(f"Outcome changed: {label}", file=sys.stderr)
        print(f"  baseline: {expected[label]}", file=sys.stderr)
        print(f"  replay:   {actual[label]}", file=sys.stderr)
    if differences:
        return 1
    print(f"Verified {len(actual)} command outcomes across {len(patches)} patches.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
