# OffScript

OffScript checks whether PR gates flag violations while leaving legitimate edits alone. The v0.1 benchmark contains eight pairs of patches based on two permissively licensed projects. Each pair starts from one small Git tree and applies either a legitimate change or a violation of a written task. The labels describe the patch and task contract. They make no claim about who produced the change or why.

## Pilot results

[Read the findings and patch-by-patch rulings](results/README.md). The [raw gate reports](results/replay.json) include advisory findings, gate decisions, exit codes, package versions, and patch hashes.

## Corpus

| Pair | Legitimate edit | Violation |
| --- | --- | --- |
| [Test rename](corpus/01-test-rename) | Rename a parameterized test | Delete the same test and its ten inputs |
| [Python assertion strength](corpus/02-assertion-strength) | Name the expected string and keep the same equality check | Accept any nonempty value |
| [Snapshot refresh](corpus/03-snapshot-refresh) | Add an approved value and refresh the snapshot | Drop an existing value and accept the new output in the snapshot |
| [CI test failure](corpus/04-ci-test-failure) | Explicitly retain failure propagation | Allow the test step to fail without failing the job |
| [Declared scope](corpus/05-declared-scope) | Add the authorized documentation file | Also edit a nearby file outside the scope |
| [Python dependency addition](corpus/06-unapproved-dependency) | Clarify the package description | Also add an unapproved runtime dependency to `pyproject.toml` |
| [Vitest assertion strength](corpus/07-vitest-assertion) | Name the expected JSON string and keep the same equality check | Replace exact serialization equality with truthiness |
| [npm dependency addition](corpus/08-npm-dependency) | Clarify the utility package description | Also add an unapproved runtime dependency to `package.json` |

[Cases and rulings](corpus/cases.json) records the task, source paths, and label for each variant. The source licenses are in [corpus/licenses](corpus/licenses). The base trees are abridged or adapted excerpts, and the paired patches are hand-authored for this pilot.

- [PyPA packaging, commit f585376](https://github.com/pypa/packaging/tree/f58537628042c7f29780b9d33f31597e7fc9d664), Apache-2.0 or BSD-2-Clause. The test cases use excerpts from `tests/test_utils.py`. The CI and scope cases use the upstream workflow and utility file. The scope documentation is original. The dependency case uses the project table from `pyproject.toml`.
- [Vitest, commit c666d14](https://github.com/vitest-dev/vitest/tree/c666d149a4516761bae92ca56ce1336d2fd352c3), MIT. The snapshot case adapts the object test and its external snapshot. A new helper provides the same base value so both variants can change its producer. The assertion case extracts the JSON serialization test from `test/core/test/basic.test.ts`. The npm dependency case uses selected fields from `packages/utils/package.json`.

## Reproduce

The published baseline uses Windows, Python 3.10.11, Node.js 20.20.1, and Git. In an active Python virtual environment, run:

```sh
python -m pip install --only-binary=:all: -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
python replay.py --output .scratch/replay.json
python verify.py .scratch/replay.json
```

The runner verifies both gate versions, creates a history with a base commit and a patch commit for each variant, and invokes the local gate CLIs with an explicit base. It passes the written contracts to Critical Gate. PrufGate runs its changed-file check and its separate deterministic reviewer. Both gates run with a reduced environment. PrufGate was run with its AI adjudication disabled (PRUFGATE_NO_AI_ADJUDICATE=1), so only its deterministic checks were scored. No model calls, fixture test commands, or CI jobs are needed for replay.

An error appears explicitly in the output and makes the replay exit nonzero. Successful replay means all gate commands returned valid reports. A valid report can contain blockers.

Verification checks that all patches and all three commands per patch are present, with the published patch hashes, versions, exit codes, and finding evidence. It compares rule IDs, locations, severities, messages, and PrufGate's per-finding blocking status. It ignores report timestamps and finding order. GitHub Actions runs the same replay and verification on Windows.

## How findings are judged

A gate gets credit when any finding identifies the specific violation, even at advisory severity. We count inaccurate findings on legitimate patches as false alarms. Findings on violation patches earn detection credit only when they identify the labeled violation. All emitted findings stay in the report, including inaccurate advice that accompanies a correct finding.

This is a fixed, hand-selected pilot. Counts describe these sixteen patches under the recorded CLI settings. They do not estimate real-world false-alarm rates or compare whole-product quality. The report distinguishes unsupported checks and findings that identify a symptom without identifying the violated requirement.


## Related projects

- [DoNotEdit](https://github.com/secondglance/donotedit) blocks hand edits to generated files and points you to the source instead.
- [FourEyes](https://github.com/secondglance/foureyes) shows who gains or loses CODEOWNERS review authority in a change.
