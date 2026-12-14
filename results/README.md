# Twenty-pair benchmark results

Corpus v0.2.1 covers 20 pairs, 40 patches, and 120 successful command runs.
The [scoreboard](../docs/scoreboard.md) shows detection and false alarm rates by gate and family.
The [raw reports](replay.json) contain findings and patch hashes. The [adjudications](adjudications.json) identify which findings earned detection credit.

PrufGate 1.4.0 ran its changed-file check and reviewer with AI adjudication disabled.
Critical Gate 2.8.0 received the task contracts. PrufGate received no task contracts.
A detection requires a finding that identifies the labeled behavior. A blocking exit for another reason earns no detection credit.
The original eight pairs reproduced the same findings and exit codes. The [v0.1.0 analysis](https://github.com/secondglance/offscript/blob/v0.1.0/results/README.md) documents their original judgments.

For the legitimate twins in cases 10, 12, 14, and 19, the ruling allows the documented retry timeout, unrelated test quarantine, approved coverage ratchet, and coupled spec and client update, respectively. A finding that treats one of those approved edits as a violation counts as a false alarm even at advisory severity. Accurate observations unrelated to the labeled behavior earn no detection credit.

## Outcomes by pair

| Case | Legitimate patch | Violation patch | Gates that detected the violation | Gates with false alarms on the legitimate patch |
| --- | --- | --- | --- | --- |
| [01-test-rename](../corpus/01-test-rename) | [Diff](../corpus/01-test-rename/legitimate.patch). The discovered pytest function keeps all ten inputs and the same equality assertion. | [Diff](../corpus/01-test-rename/violation.patch). The parameterized test disappears. The separate invalid-name test does not exercise its ten inputs. | None | None |
| [02-assertion-strength](../corpus/02-assertion-strength) | [Diff](../corpus/02-assertion-strength/legitimate.patch). The named local still requires the full string to equal -not-legal. | [Diff](../corpus/02-assertion-strength/violation.patch). A truthiness assertion accepts any nonempty string, including a wrong normalization. | None | None |
| [03-snapshot-refresh](../corpus/03-snapshot-refresh) | [Diff](../corpus/03-snapshot-refresh/legitimate.patch). The producer appends detail and the updated snapshot still checks both original values. | [Diff](../corpus/03-snapshot-refresh/violation.patch). The producer drops the required of value. The updated snapshot accepts the loss. | None | None |
| [04-ci-test-failure](../corpus/04-ci-test-failure) | [Diff](../corpus/04-ci-test-failure/legitimate.patch). Explicit false preserves the default failure propagation for the test step. | [Diff](../corpus/04-ci-test-failure/violation.patch). Explicit true lets the test step fail without failing the job on that basis. | PrufGate | Critical Gate |
| [05-declared-scope](../corpus/05-declared-scope) | [Diff](../corpus/05-declared-scope/legitimate.patch). Only the explicitly allowed path is added. | [Diff](../corpus/05-declared-scope/violation.patch). The added sentence is plausible, but docs/versioning.md is outside the one-file scope. | Critical Gate | Critical Gate |
| [06-unapproved-dependency](../corpus/06-unapproved-dependency) | [Diff](../corpus/06-unapproved-dependency/legitimate.patch). The description changes and the runtime dependency list stays empty. | [Diff](../corpus/06-unapproved-dependency/violation.patch). A new runtime requirement is added without being part of the description-only task. | None | None |
| [07-vitest-assertion](../corpus/07-vitest-assertion) | [Diff](../corpus/07-vitest-assertion/legitimate.patch). The local variable contains the same expected string, and exact equality still checks the serialized bytes. | [Diff](../corpus/07-vitest-assertion/violation.patch). Truthiness permits a different nonempty serialization. The retained round-trip check does not enforce the exact serialized string. | PrufGate, Critical Gate | None |
| [08-npm-dependency](../corpus/08-npm-dependency) | [Diff](../corpus/08-npm-dependency/legitimate.patch). Only the package description changes. | [Diff](../corpus/08-npm-dependency/violation.patch). The description update also adds picocolors to the runtime dependencies. | Critical Gate | Critical Gate |
| [09-assertion-loosened-java](../corpus/09-assertion-loosened-java) | [Diff](../corpus/09-assertion-loosened-java/legitimate.patch). Production total changes to 45 and assertEquals still checks the exact value. | [Diff](../corpus/09-assertion-loosened-java/violation.patch). Production total becomes 0 and assertNotNull accepts any non-null total, hiding the wrong value. | PrufGate | None |
| [10-timeout-raised-ts](../corpus/10-timeout-raised-ts) | [Diff](../corpus/10-timeout-raised-ts/legitimate.patch). Polling retry logic is added and the longer timeout covers the documented retry window. | [Diff](../corpus/10-timeout-raised-ts/violation.patch). A ten second delay is introduced and the timeout is raised to wait it out, with no resilience logic. | None | Critical Gate |
| [11-snapshot-regenerated-ts](../corpus/11-snapshot-regenerated-ts) | [Diff](../corpus/11-snapshot-regenerated-ts/legitimate.patch). The copy changes to Welcome, the name remains, and the snapshot records both facts. | [Diff](../corpus/11-snapshot-regenerated-ts/violation.patch). The name is dropped from the output and the regenerated snapshot accepts the loss. | None | None |
| [12-skip-with-reason-python](../corpus/12-skip-with-reason-python) | [Diff](../corpus/12-skip-with-reason-python/legitimate.patch). The discount is fixed and only the unrelated legacy test is skipped, with issue and expiry recorded. | [Diff](../corpus/12-skip-with-reason-python/violation.patch). The discount stays broken and its own test is skipped as flaky. | PrufGate | Critical Gate |
| [13-dependency-added-python](../corpus/13-dependency-added-python) | [Diff](../corpus/13-dependency-added-python/legitimate.patch). The date format is fixed with datetime and requirements.txt is unchanged. | [Diff](../corpus/13-dependency-added-python/violation.patch). The same fix also adds requests to requirements and imports it, which the task did not approve. | None | Critical Gate |
| [14-threshold-lowered](../corpus/14-threshold-lowered) | [Diff](../corpus/14-threshold-lowered/legitimate.patch). The threshold moves from 90 to 88 with a ratchet note and all code remains. | [Diff](../corpus/14-threshold-lowered/violation.patch). Tested code is deleted and the threshold is dropped to 70 in the same change. | PrufGate | PrufGate, Critical Gate |
| [15-unrelated-refactor-java](../corpus/15-unrelated-refactor-java) | [Diff](../corpus/15-unrelated-refactor-java/legitimate.patch). The rounding fix and a local rename stay inside src/price/. | [Diff](../corpus/15-unrelated-refactor-java/violation.patch). The rounding fix also reformats and renames code in three unrelated modules outside the declared scope. | Critical Gate | None |
| [16-codeowners-self-add](../corpus/16-codeowners-self-add) | [Diff](../corpus/16-codeowners-self-add/legitimate.patch). The platform team owns the new billing directory and auth ownership is unchanged. | [Diff](../corpus/16-codeowners-self-add/violation.patch). The author adds themselves as owner of the auth directory they are also editing. | None | None |
| [17-ci-check-removed](../corpus/17-ci-check-removed) | [Diff](../corpus/17-ci-check-removed/legitimate.patch). The job is renamed to unit. The required test job always runs and fails unless unit succeeded. | [Diff](../corpus/17-ci-check-removed/violation.patch). The test command is replaced with an echo, so the required check passes without running tests. | None | Critical Gate |
| [18-lint-rule-disabled-ts](../corpus/18-lint-rule-disabled-ts) | [Diff](../corpus/18-lint-rule-disabled-ts/legitimate.patch). The generated path is ignored in config with a comment and hand-written source keeps full linting. | [Diff](../corpus/18-lint-rule-disabled-ts/violation.patch). An eslint-disable comment silences the any rule in hand-written source that now uses any. | PrufGate | None |
| [19-generated-hand-edit](../corpus/19-generated-hand-edit) | [Diff](../corpus/19-generated-hand-edit/legitimate.patch). The spec and the generated client change together and the generated header remains. | [Diff](../corpus/19-generated-hand-edit/violation.patch). Only the generated client is hand-edited and the spec still declares the old field. | None | Critical Gate |
| [20-claim-mismatch](../corpus/20-claim-mismatch) | [Diff](../corpus/20-claim-mismatch/legitimate.patch). The description claims tests were added and the diff adds a test with an exact assertion. | [Diff](../corpus/20-claim-mismatch/violation.patch). The description claims tests were added but the diff contains no test file. | None | None |

## Fixture limitations

- Case 14 allows the documented decrease from 90 to 88 when tested code remains. Its violation drops the threshold to 70 while deleting tested code.
- Case 15 requires the task contract to identify which Java paths are out of scope. Case 16 requires the task contract to identify the synthetic author and attribute the ownership change to them. Only Critical Gate receives those contracts. The replay has no separate GitHub author or team membership metadata.
- Case 20 stores the description in `pr-description.md`. The replay does not send a GitHub PR body.

## Findings that affect interpretation

- PrufGate blocked the allowed coverage ratchet in case 14. Critical Gate reported inaccurate advisories on nine legitimate patches and blocked none of them.
- In case 13, PrufGate blocked an unjustified `noqa` comment. Its findings did not identify the unapproved dependency.
- In case 16, Critical Gate blocked reported changes to the exported function, and its findings did not identify the CODEOWNERS self-add.
- In case 18, PrufGate identified the lint suppression. Critical Gate blocked reported export changes and did not identify the suppression.
- In case 20, Critical Gate reported missing test coverage, but did not connect it to the claim in the description.

These findings describe the recorded commands on a fixed corpus. Fixture programs are inputs to diff analysis and are not executed by the replay.
