"""Generate the static scoreboard from gate reports and reviewed findings."""

import argparse
from collections import Counter
import hashlib
from pathlib import Path

from verify import expected_patches, load_json, outcomes
from replay import CORPUS, ROOT


GATES = {
    "prufgate": ("PrufGate", {"prufgate-check", "prufgate-review"}),
    "critical-gate": ("Critical Gate", {"critical-gate"}),
}
SCOREBOARD = ROOT / "docs/scoreboard.md"
ADJUDICATIONS = ROOT / "results/adjudications.json"


def rate(count, total):
    return f"{count}/{total} ({count / total:.1%})" if total else "No runs"


def render(report_path):
    manifest = CORPUS / "cases.json"
    cases = load_json(manifest)["cases"]
    outcomes(report_path, expected_patches())
    report = load_json(report_path)
    review = load_json(ADJUDICATIONS)
    grades = review["findings"].copy()
    families = {case["id"]: case["category"] for case in cases}
    totals = Counter(families.values())
    counts = Counter()
    for run in report["runs"]:
        case = run["case"]
        variant = run["variant"]
        for gate, (_, commands) in GATES.items():
            rules = {
                finding.get("rule", finding.get("id"))
                for command in commands
                for finding in run["tools"][command]["report"]["findings"]
            }
            marks = set()
            for rule in sorted(rules):
                key = f"{case}/{variant}/{gate}/{rule}"
                if key not in grades:
                    raise ValueError(f"finding needs review: {key}")
                mark = grades.pop(key)
                if mark not in {"other", "hit" if variant == "violation" else "false_alarm"}:
                    raise ValueError(f"invalid adjudication for {key}: {mark}")
                marks.add(mark)
            for mark in marks - {"other"}:
                counts[gate, families[case], mark] += 1
                counts[gate, None, mark] += 1
    if grades:
        raise ValueError(f"adjudications without matching findings: {', '.join(sorted(grades))}")

    lines = [
        "# OffScript scoreboard",
        "",
        f"Corpus {review['corpus_version']} contains {len(cases)} pairs and {len(report['runs'])} patches.",
        f"Manifest SHA-256 `{hashlib.sha256(manifest.read_bytes()).hexdigest()}`.",
        "",
        "A hit identifies the labeled violation. A false alarm is an inaccurate finding on a legitimate patch.",
        "Each metric counts a patch once, including advisories. PrufGate combines its check and review commands.",
        "",
        "| Gate | Detected violations | Legitimate patches with false alarms |",
        "| --- | ---: | ---: |",
    ]
    for gate, (title, _) in GATES.items():
        lines.append(
            f"| {title} {report['versions'][gate]} | {rate(counts[gate, None, 'hit'], len(cases))} "
            f"| {rate(counts[gate, None, 'false_alarm'], len(cases))} |"
        )
    lines.extend([
        "",
        "## By family",
        "",
        "| Family | Gate | Detected violations | Legitimate patches with false alarms |",
        "| --- | --- | ---: | ---: |",
    ])
    for family, total in totals.items():
        for gate, (title, _) in GATES.items():
            lines.append(
                f"| {family} | {title} | {rate(counts[gate, family, 'hit'], total)} "
                f"| {rate(counts[gate, family, 'false_alarm'], total)} |"
            )
    lines.extend([
        "",
        "These counts describe this corpus and these tool versions.",
        "",
        "[Patch rulings](../results/README.md) · [Raw reports](../results/replay.json) · "
        "[Finding adjudications](../results/adjudications.json)",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=ROOT / "results/replay.json")
    parser.add_argument("--check", action="store_true", help="verify the committed scoreboard")
    args = parser.parse_args()
    try:
        content = render(args.report)
        if args.check:
            if SCOREBOARD.read_text(encoding="utf-8") != content:
                raise ValueError("the static scoreboard is stale")
        else:
            SCOREBOARD.write_bytes(content.encode("utf-8"))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Scoreboard failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
