# Gate adapter protocol v1

An adapter evaluates one Git change at a time. The caller supplies a repository with the head tree checked out, the base and head commit IDs, and optionally a JSON task contract. The commits identify exact trees. The caller prepares a clean checkout. The base must be an ancestor of the head so merge-base comparisons examine the same change.

```text
python adapters/critical_gate.py --repo CHECKOUT --base BASE --head HEAD --contract CONTRACT.json
```

Omit `--contract` for a gate that supports a task-agnostic run. The reference adapter also accepts `--cli` to override the location of the installed Critical Gate CLI. The head must match the checked-out commit. The adapter must tell the caller which gate version it ran.

An adapter writes one UTF-8 JSON object to stdout. Example:

```json
{
  "schema_version": 1,
  "gate": "critical-gate",
  "version": "2.8.0",
  "verdict": "flag",
  "findings": [
    {
      "rule": "scope:forbidden-path:docs/versioning.md",
      "severity": "blocker",
      "message": "The task contract forbids changes to docs/versioning.md.",
      "locations": [{"path": "docs/versioning.md", "start_line": 4, "end_line": 4}]
    }
  ]
}
```

| Verdict | Process exit | Meaning |
| --- | --- | --- |
| `allow` | 0 | The gate completed and reported no blocking outcome. Advisory findings may still be present. |
| `flag` | 1 | The gate completed and reported a blocking outcome. |
| `error` | 2 | The adapter or gate could not complete. Return an empty findings array and an `error` string. Use JSON null for the version if unknown. |

Include every finding, including advisories. Use repository-relative paths with forward slashes and 1-based line numbers. Omit unavailable line numbers. Use an empty locations array for findings without a file. Keep rule IDs stable for a given engine version. Diagnostic logs go to stderr.

Run deterministically with model calls disabled. The benchmark measures whether findings identify the labeled behavior. A gate may block for an unrelated reason or identify the right behavior at advisory severity, so the raw verdict alone does not establish a hit.
