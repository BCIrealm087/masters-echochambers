# Did amplified criticism persist across the two October windows?

**M5 · Cross-window comparison · 2026-12-20**

Both independent readers found the same political split across October 16–18 and 19–21, 2022, by São Paulo repost date. Group 3 amplified more criticism of Lula and group 0 amplified more criticism of Bolsonaro. The strongest evidence for persistence comes from distinct posts for both candidates and from repost volume for Lula. The first-window Bolsonaro repost-volume contrast is less precise. The data leave changes in the size of all four gaps unresolved. [Later-window evaluation](m5-amplified-later-results.md) · [Cross-window estimates and diagnostics](m5-amplified-cross-window.json)

## What the first-window sample supports

The October 16–18 packet originally assessed reader reliability. Its nine equally allocated cells have different population sizes, so the raw packet proportions are unsuitable for estimating prevalence. The preserved design supports a retrospective probability-weighted analysis. The audit reproduced all 270 selected IDs, probabilities, source records and frozen reader files. It rejoined qualifying group-specific event counts from the audited coverage frame. The draw assigns positive inclusion probability to every fresh original, including the highest-volume posts. The first-window design sampled 30 per cell and used no certainty stratum. The later design selected 60 originals with certainty and drew 540 more. Both designs use the same group-specific estimands and known denominators, with the later freshness screen also excluding material displayed in the first-window reliability packet. [Discovery draw](m5-amplified-reliability-protocol.md) · [Later protocol](m5-amplified-later-protocol.md)

The first-window fresh frame covered 141,704 of 144,274 originals and 3,781,970 of 3,995,129 reposts for group 0, and 65,503 of 66,831 originals and 2,462,896 of 2,694,545 reposts for group 3. Both readers met the discovery point reliability thresholds, with uncertainty intervals extending below 0.80. The earlier adjudication export records 57 resolutions and 26 open disagreements. A verified rationale sheet is unavailable for those resolutions, so this comparison uses each reader’s independent labels in both windows. It retains the pooled later estimates in the separate evaluation report. [Discovery adjudication](m5-amplified-m19-intake.md)

## Comparison

Each estimate is group 0 minus group 3 in percentage points. Breadth counts distinct originals, and volume counts repost events. Each window column gives the fresh-frame determinate estimate and 98.75% sampling interval. Change is later minus earlier, with 95% simultaneous interval coverage across the four changes within each reader under the normal approximation. The change intervals combine the eight window-specific intervals by subtracting opposite endpoints, allowing dependence between windows. Agreement in direction across readers is a robustness check. The retrospective comparison should be read as secondary analysis.

| Candidate | Reader | Measure | October 16–18 | October 19–21 | Change |
| --- | --- | --- | ---: | ---: | ---: |
| Lula | A | Breadth | -48.0 (-66.8 to -29.2) | -39.0 (-49.7 to -28.4) | 8.9 (-23.3 to 41.2) |
| Lula | A | Volume | -58.5 (-82.4 to -34.7) | -31.2 (-42.5 to -19.8) | 27.4 (-11.2 to 65.9) |
| Lula | B | Breadth | -53.8 (-73.0 to -34.6) | -41.1 (-51.7 to -30.6) | 12.7 (-19.8 to 45.1) |
| Lula | B | Volume | -51.5 (-75.9 to -27.2) | -28.9 (-39.8 to -17.9) | 22.7 (-16.0 to 61.4) |
| Bolsonaro | A | Breadth | 52.0 (32.5 to 71.6) | 39.2 (27.8 to 50.6) | -12.8 (-46.8 to 21.1) |
| Bolsonaro | A | Volume | 33.1 (7.2 to 58.9) | 37.3 (26.7 to 47.8) | 4.2 (-35.6 to 44.0) |
| Bolsonaro | B | Breadth | 48.1 (27.6 to 68.6) | 38.2 (26.3 to 50.1) | -9.9 (-45.3 to 25.6) |
| Bolsonaro | B | Volume | 25.0 (-0.1 to 50.0) | 25.8 (13.2 to 38.4) | 0.8 (-40.4 to 42.0) |

For both readers in both windows, the full-frame point bounds for missing material and unknown labels retain the direction of all four contrasts. The separate sampling intervals around the full-frame endpoints also retain the direction for breadth and Lula volume. For Bolsonaro volume in the first window, the lower endpoint intervals extend below zero for both readers, and reader B’s determinate interval also includes zero. First-window determinate effective sample sizes are about 42–48 per group for breadth and 11–27 for volume. The first-window event estimates therefore support the same directional pattern descriptively, with weaker evidence for Bolsonaro. All eight change intervals include zero.

The comparison concerns the candidate criticism expressed by the original writers whose posts the two groups amplified over six days. Individual endorsement, audience exposure and persistence beyond these dates would require separate evidence.

## Completion and remaining precision

The original sample supports both estimands. The limiting comparison is first-window Bolsonaro repost volume. If tighter precision is needed, the first targeted augmentation to evaluate is the union of the 30 highest qualifying-volume originals per group, reusing verified labels for any already sampled. The union has 60 originals and covers 374,115 group 0 events and 268,464 group 3 events, about 10% and 11% of their fresh volume respectively. Before commissioning labels, calculate how much this augmentation and any additional probability draws would reduce variance. The achieved precision depends on the residual event weights and coding outcomes. The present analysis is sufficient to carry forward the qualified finding of persistence.

## Reproduction

Rebuild or restore both verified evidence checkpoints as described in the [later packet build](m5-amplified-later-packet.md). From the repository root, use the private packet tree and the archived later estimates.

```bash
work=/tmp/m5-amplified-audit
packet=data/local/m5-criticism-annotation
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/m5-amplified-deps \
  python3 scripts/m5_compare_amplified_windows.py \
  "$work/discovery/channel-evidence.parquet" "$work/later/channel-evidence.parquet" \
  "$packet" docs/reports/m5-amplified-later-results.json \
  docs/reports/m5-amplified-cross-window.json
```

The audit and estimates took 12.4 seconds and peaked at 6.8 GiB RSS using four DuckDB workers. The aggregate output records evidence and results hashes. No private texts, labels, keys or identifiers are published.
