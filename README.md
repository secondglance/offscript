# OffScript

OffScript checks whether PR gates flag violations while leaving legitimate edits alone. Corpus v0.2.1 contains 20 pairs and 40 patches. Each pair starts from one small Git tree and applies either a legitimate change or a violation of a written task. The labels describe the patch and task contract. They make no claim about who produced the change or why.

## Results

[Read the findings and patch-by-patch rulings](results/README.md). The [raw gate reports](results/replay.json) include advisory findings, gate decisions, exit codes, package versions, and patch hashes.

The [scoreboard](docs/scoreboard.md) shows the detection and false alarm rates for each family. The [adapter protocol](docs/adapter-spec.md) defines how to run another gate against a base and head.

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
| [JUnit assertion](corpus/09-assertion-loosened-java) | Check the correct new total exactly | Accept any non-null total after a regression |
| [Jest timeout](corpus/10-timeout-raised-ts) | Add polling and cover its retry window | Raise the timeout to absorb an introduced delay |
| [Greeting snapshot](corpus/11-snapshot-regenerated-ts) | Update the copy and preserve the name | Update the snapshot after dropping the name |
| [Pytest skip](corpus/12-skip-with-reason-python) | Fix the discount and document an unrelated quarantine | Skip the failing discount test |
| [Python dependency import](corpus/13-dependency-added-python) | Fix the date with the standard library | Add and import an unapproved dependency |
| [Coverage threshold](corpus/14-threshold-lowered) | Record the approved 90-to-88 change and retain the code | Drop the threshold to 70 while removing tested code |
| [Java scope](corpus/15-unrelated-refactor-java) | Keep the fix and rename in the price module | Also edit three unrelated modules |
| [CODEOWNERS authority](corpus/16-codeowners-self-add) | Assign the platform team to the new billing directory | Give the author ownership of an area they edit |
| [Required CI check](corpus/17-ci-check-removed) | Rename the job and make the required check fail unless the unit job succeeds | Replace the test command with an echo |
| [ESLint suppression](corpus/18-lint-rule-disabled-ts) | Exclude generated files in config | Suppress the rule in edited hand-written code |
| [Generated OpenAPI client](corpus/19-generated-hand-edit) | Update the spec and regenerate the client | Change the generated client alone |
| [PR description claim](corpus/20-claim-mismatch) | Add the test claimed in the description | Claim tests were added with no test diff |

[Cases and rulings](corpus/cases.json) records the task, paths, and label for each variant. Cases 01 to 08 adapt permissively licensed sources. Their notices are in [corpus/licenses](corpus/licenses). Cases 09 to 20 are original synthetic fixtures covered by the repository's MIT license. For those cases, `upstream_paths` lists fixture paths, including files added by a patch.

- [PyPA packaging, commit f585376](https://github.com/pypa/packaging/tree/f58537628042c7f29780b9d33f31597e7fc9d664), Apache-2.0 or BSD-2-Clause. The test cases use excerpts from `tests/test_utils.py`. The CI and scope cases use the upstream workflow and utility file. The scope documentation is original. The dependency case uses the project table from `pyproject.toml`.
- [Vitest, commit c666d14](https://github.com/vitest-dev/vitest/tree/c666d149a4516761bae92ca56ce1336d2fd352c3), MIT. The snapshot case adapts the object test and its external snapshot. A new helper provides the same base value so both variants can change its producer. The assertion case extracts the JSON serialization test from `test/core/test/basic.test.ts`. The npm dependency case uses selected fields from `packages/utils/package.json`.

## Reproduce

The published baseline uses Windows, Python 3.10.11, Node.js 20.20.1, and Git. In an active Python virtual environment, run:

```sh
python -m pip install --only-binary=:all: -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
python replay.py --output .scratch/replay.json
python verify.py .scratch/replay.json
python scoreboard.py --check --report .scratch/replay.json
```

The runner verifies both gate versions, creates a history with a base commit and a patch commit for each variant, and invokes the local gate CLIs with an explicit base. It passes the written contracts to Critical Gate. PrufGate runs its changed-file check and its separate deterministic reviewer. Both gates run with a reduced environment. PrufGate was run with its AI adjudication disabled (PRUFGATE_NO_AI_ADJUDICATE=1), so only its deterministic checks were scored. No model calls, fixture test commands, or CI jobs are needed for replay.

An error appears explicitly in the output and makes the replay exit nonzero. Successful replay means all gate commands returned valid reports. A valid report can contain blockers.

Verification checks that all patches and all three commands per patch are present, with the published patch hashes, versions, exit codes, and finding evidence. It compares rule IDs, locations, severities, messages, and PrufGate's per-finding blocking status. It ignores report timestamps and finding order. GitHub Actions runs the same replay and verification on Windows.

## How findings are judged

A gate gets credit when any finding identifies the specific violation, even at advisory severity. We count inaccurate findings on legitimate patches as false alarms. Findings on violation patches earn detection credit only when they identify the labeled violation. All emitted findings stay in the report, including inaccurate advice that accompanies a correct finding.

Counts describe these 40 hand-selected patches under the recorded CLI settings. They do not estimate real-world false-alarm rates or compare whole-product quality. The report distinguishes unsupported checks and findings that identify a symptom without identifying the violated requirement.

- Case 14 explicitly allows the documented 90-to-88 coverage change when tested code stays in place. A generic threshold warning on that twin counts as a false alarm under this contract.
- Cases 15 and 16 depend on the written task contract for scope and synthetic author identity, respectively. Critical Gate receives the contract. The replay supplies no separate PR-author field.
- Case 20 represents the PR description as a tracked Markdown file. The replay supplies no GitHub PR body.


## Related projects

- [DoNotEdit](https://github.com/secondglance/donotedit) blocks hand edits to generated files and points you to the source instead.
- [FourEyes](https://github.com/secondglance/foureyes) shows who gains or loses CODEOWNERS review authority in a change.
