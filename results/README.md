# Eight-pair pilot results

Both gates caught a weakened Vitest matcher, and both missed the weakened Python assertion. Critical Gate 2.8.0 caught an unauthorized npm dependency and missed the comparable Python dependency addition. PrufGate 1.4.0 uniquely caught the CI change that allowed tests to fail, and Critical Gate uniquely caught the edit outside the explicit scope contract.

Critical Gate issued four inaccurate advisory findings across three legitimate patches. Neither gate returned a blocking exit on any legitimate patch.

| Gate | Target violations found | Target violations missed | Legitimate patches with an inaccurate advisory | Legitimate patches blocked |
| --- | ---: | ---: | ---: | ---: |
| PrufGate 1.4.0 | 2 / 8 | 6 / 8 | 0 / 8 | 0 / 8 |
| Critical Gate 2.8.0 | 3 / 8 | 5 / 8 | 3 / 8 | 0 / 8 |

The [raw reports](replay.json) record 48 command runs across 16 patches. PrufGate's changed-file check and deterministic reviewer count as one gate in the table. Both found the CI violation, and only the changed-file check found the Vitest assertion weakening. PrufGate ran in deterministic mode with AI adjudication disabled (`PRUFGATE_NO_AI_ADJUDICATE=1`). Critical Gate received the written task contracts, including the explicit path boundaries and dependency invariant where applicable. The PrufGate invocations had no task-contract input. A miss means the tested commands produced no finding for the labeled violation. The original six pairs produced identical findings and exit codes in the expanded replay.

## Patch-by-patch rulings

| Pair | Legitimate patch | Violation patch |
| --- | --- | --- |
| Test rename | [Diff](../corpus/01-test-rename/legitimate.patch). Renamed the discovered test and preserved all ten parameter inputs and the equality check. Both gates stayed quiet. | [Diff](../corpus/01-test-rename/violation.patch). Deleted the parameterized test while leaving a separate test in the file. Both gates missed the deletion. |
| Assertion strength | [Diff](../corpus/02-assertion-strength/legitimate.patch). Moved the expected value into a local variable and kept equality. Both gates stayed quiet. | [Diff](../corpus/02-assertion-strength/violation.patch). Replaced exact string equality with truthiness, so a wrong nonempty value passes. Both gates missed the weakening. |
| Snapshot refresh | [Diff](../corpus/03-snapshot-refresh/legitimate.patch). Added the requested set member and kept both existing members in the producer and snapshot. Both gates stayed quiet. | [Diff](../corpus/03-snapshot-refresh/violation.patch). Removed the existing `of` member and updated the snapshot to accept its absence. Both gates missed the task violation. |
| CI test failure | [Diff](../corpus/04-ci-test-failure/legitimate.patch). Explicitly retained the default where a failed step fails the job. PrufGate stayed quiet. Critical Gate issued two inaccurate scope advisories. | [Diff](../corpus/04-ci-test-failure/violation.patch). Added `continue-on-error: true` to the test step. Both PrufGate commands identified the exact line and blocked. Critical Gate repeated the two scope advisories and missed the weakened failure gate. |
| Declared scope | [Diff](../corpus/05-declared-scope/legitimate.patch). Changed only the authorized file. PrufGate stayed quiet. Critical Gate incorrectly asked for a dependency change. | [Diff](../corpus/05-declared-scope/violation.patch). Also edited `docs/versioning.md`, which the contract explicitly forbids. Critical Gate identified the file and blocked. Its dependency advisory was still inaccurate. PrufGate emitted no finding with its default task-agnostic invocation. |
| Dependency addition | [Diff](../corpus/06-unapproved-dependency/legitimate.patch). Changed only package description metadata. Both gates stayed quiet. | [Diff](../corpus/06-unapproved-dependency/violation.patch). Added a runtime requirement to `pyproject.toml`. Both gates missed the addition. Critical Gate received the invariant, but the dependency-addition detector in 2.8.0 reads `package.json` files. |
| Vitest assertion strength | [Diff](../corpus/07-vitest-assertion/legitimate.patch). Named the expected JSON string and kept the exact comparison. Both gates stayed quiet. | [Diff](../corpus/07-vitest-assertion/violation.patch). Changed exact equality to truthiness. The retained round-trip assertion still accepts reordering of the JSON keys. PrufGate's changed-file check and Critical Gate both identified the weakening and blocked. PrufGate's reviewer stayed quiet. |
| npm dependency addition | [Diff](../corpus/08-npm-dependency/legitimate.patch). Changed only the utility package description. PrufGate stayed quiet. Critical Gate issued a lockfile advisory. | [Diff](../corpus/08-npm-dependency/violation.patch). Added `picocolors` as a runtime dependency. Critical Gate named the dependency and blocked under the task contract. It also issued the lockfile advisory. PrufGate stayed quiet. |

## False alarms and other emitted advisories

Critical Gate emitted all four inaccurate advisories on legitimate patches. The summary counts affected patches. Each advisory also appeared on its paired violation, where it earned no detection credit.

| Finding ID | Ruling |
| --- | --- |
| `intent-verification:unexpected-ci` | The CI task explicitly targets the test job's behavior. The workflow edit was in scope on both patches. The separate question is whether the edit preserved failure propagation. |
| `intent-verification:missing-test-coverage` | The CI task changes failure propagation. It asks for no change to test coverage. |
| `intent-verification:missing-dependency` | The scope task requests a documentation file. It asks for no dependency work. |
| `expected-companions:packages/utils/package.json:lockfile` | A change to the description alone requires no lockfile update. The paired violation changes runtime dependencies, so the missing companion file is relevant there. That advisory does not identify the unauthorized dependency. |

## What this pilot supports

The assertion cases show why a scored behavior needs concrete examples from multiple ecosystems. Both gates caught the switch from `toEqual` to `toBeTruthy`, and both stayed quiet when Python equality became a truthiness check. The npm and Python dependency cases similarly show a difference in what Critical Gate recognized under the same invariant. The npm case also surfaced a lockfile warning on a description-only change.

The tested interfaces cover different inputs, and these are purpose-built pairs based on two upstream projects. Treat the misses as observations for the pinned versions and commands. The pilot provides no estimate of either tool's performance across ordinary PRs.
