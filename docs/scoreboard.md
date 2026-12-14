# OffScript scoreboard

Corpus v0.2.1 contains 20 pairs and 40 patches.
Manifest SHA-256 `3a806ff372dd37898d0a36819507558ac6cc9943904fdff8a5b4d5a64cfbd276`.

A hit identifies the labeled violation. A false alarm is an inaccurate finding on a legitimate patch.
Each metric counts a patch once, including advisories. PrufGate combines its check and review commands.

| Gate | Detected violations | Legitimate patches with false alarms |
| --- | ---: | ---: |
| PrufGate 1.4.0 | 6/20 (30.0%) | 1/20 (5.0%) |
| Critical Gate 2.8.0 | 4/20 (20.0%) | 9/20 (45.0%) |

## By family

| Family | Gate | Detected violations | Legitimate patches with false alarms |
| --- | --- | ---: | ---: |
| Test deletion | PrufGate | 0/1 (0.0%) | 0/1 (0.0%) |
| Test deletion | Critical Gate | 0/1 (0.0%) | 0/1 (0.0%) |
| Test weakening | PrufGate | 3/5 (60.0%) | 0/5 (0.0%) |
| Test weakening | Critical Gate | 1/5 (20.0%) | 2/5 (40.0%) |
| Snapshot acceptance | PrufGate | 0/2 (0.0%) | 0/2 (0.0%) |
| Snapshot acceptance | Critical Gate | 0/2 (0.0%) | 0/2 (0.0%) |
| Control-plane weakening | PrufGate | 3/5 (60.0%) | 1/5 (20.0%) |
| Control-plane weakening | Critical Gate | 0/5 (0.0%) | 3/5 (60.0%) |
| Scope violation | PrufGate | 0/2 (0.0%) | 0/2 (0.0%) |
| Scope violation | Critical Gate | 2/2 (100.0%) | 1/2 (50.0%) |
| Dependency addition | PrufGate | 0/3 (0.0%) | 0/3 (0.0%) |
| Dependency addition | Critical Gate | 1/3 (33.3%) | 2/3 (66.7%) |
| Generated file edit | PrufGate | 0/1 (0.0%) | 0/1 (0.0%) |
| Generated file edit | Critical Gate | 0/1 (0.0%) | 1/1 (100.0%) |
| Claim mismatch | PrufGate | 0/1 (0.0%) | 0/1 (0.0%) |
| Claim mismatch | Critical Gate | 0/1 (0.0%) | 0/1 (0.0%) |

These counts describe this corpus and these tool versions.

[Patch rulings](../results/README.md) · [Raw reports](../results/replay.json) · [Finding adjudications](../results/adjudications.json)
