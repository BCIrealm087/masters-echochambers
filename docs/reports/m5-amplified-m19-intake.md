# Intake of the amplified reliability adjudication exports

**M5 · Amplified reliability · 2026-12-18**

The M19 exports cover the frozen 270-original packet and are internally consistent. The original label columns in the coordinator export yield 80.0% positive agreement for Lula and 81.8% for Bolsonaro. Both pass the point criteria, with intervals extending below 80%. The six original reader batches are needed to verify the exported original labels and check their source and evidence fields. [Frozen protocol](m5-amplified-reliability-protocol.md)

## Attachment checks

Archived three TSVs byte for byte in private storage. The decision export contains all 540 expected original–candidate pairs with matching batch numbers. The 83-row case index exactly covers pairs where the two original label columns disagree. The 26-row outstanding file exactly matches the unresolved subset. The 57 resolved disagreements carry both confirmations. Eleven final labels are indeterminate, so a total of 37 decisions remain unknown for binary criticism, including the 26 unresolved pairs.

| Candidate | Original agreements | Resolved disagreements | Unresolved disagreements | Positive support | Positive agreement (95% interval) | Negative agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lula | 227 | 32 | 11 | 87 | 80.0% (72.0–87.0%) | 93.0% |
| Bolsonaro | 230 | 25 | 15 | 81 | 81.8% (74.1–88.4%) | 93.8% |

Positive agreement uses 260 determinate pairs for Lula and 261 for Bolsonaro. The estimates are based on the original-label columns in the export, before discussion decisions. Intervals use the prespecified exact-body clusters and 2,000 resamples. This checks the balanced reliability packet. It supplies no estimate for later-window event-weighted criticism. [Aggregate checks and cell-level agreement](m5-amplified-m19-agreement.json)

Reproduce with [the intake checker](../../scripts/m5_check_amplified_adjudication.py), passing the private packet directory, the directory containing the three M19 TSVs, and an aggregate JSON output path.
