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

## Verification against the original reader exports

The two M18 attachments consolidate the three batches into one TSV per reader and name the item key `id`. Each contains all 270 distinct keys. Every focal text and context field matches the frozen packet. All 1,080 candidate labels match the original-label columns of M19. Each own-criticism label has an evidence entry, and each indeterminate label has an uncertainty entry. The exports omit the timing column. The intake check verifies field completion and preservation of ratings. It does not assess the substance of the supplied evidence spans.

The independent estimates and their intervals are confirmed. Both candidates clear the point gates and retain uncertainty below 0.80. Advance to the later-window sampling protocol with a separate reliability check on the later annotation sample. Preserve the 26 unresolved cases as unknown. The raw exports remain private. To repeat the direct comparison, pass the private reader export directory via `--reader-dir` to the intake checker.
