# Frozen reliability draw for criticism in reposted originals

**M5 · Amplified measurement · Protocol v1 · 2026-12-15**

Evaluate whether two independent readers can consistently identify criticism of Lula and Bolsonaro in the original writer's contribution. The 90-original recheck cleared the point gates but had positive-agreement intervals that extended below 0.80. This is a measurement study on fresh discovery material. [Recheck](m5-annotation-recheck.md#final-recheck-after-corrected-export) · [Source audit](m5-amplified-source-audit.md)

## Frame and selection

Use October 16–18, 2022, by São Paulo sharing date and the verified frozen graph-eligible repost frame. Reproduce the [source audit](m5-amplified-source-audit.json) from its pinned evidence files and development packet inventory. Use the audited fresh-original flag, which requires a qualifying source body and excludes prior displayed focal and context IDs, exact focal-source body matches and normalized matches to displayed development text. Keep sharing classes and audience bands defined before exclusion.

Draw **30 distinct original IDs per cell** in the nine cells given by group 0 only, group 3 only or shared, and 1–9, 10–99 or 100+ distinct assigned sharers. The audited frame contains more than 30 fresh IDs in every cell. Rank eligible decimal IDs by SHA-256 of the UTF-8 string `20261215-m5-amplified-reliability-v1:original:<id>` within cell, with numeric original ID as tie breaker. An original's inclusion probability is 30 divided by its cell's fresh count. Keep both groups' repost counts, the selection and probability in the private crosswalk.

Verify original text, historical writer and displayed context against raw records. Use an available eligible focal-group repost as the provenance row, choosing the lowest action ID when multiple rows qualify. Label the original writer's own contribution under manual 0.2 and the recheck addendum. Use the existing masking and role conventions. Both volunteers receive the same 270 opaque item keys, sorted into three batches of 90, and annotate both candidates independently. Keep circulation, group and query metadata hidden.

## Reliability review

Preserve original labels before adjudication. Report exact four-way agreement, nominal alpha, positive and negative agreement, positive support, and indeterminate fractions. For binary agreement report the number of pairs where both readers give determinate labels. Report 95% bootstrap intervals with exact focal-body cluster resampling, using the existing scorer's 2,000 draws and seed `20261205`. The primary reliability summary describes the balanced nine-cell packet. Also report cell counts and uncertainty so the packet's mixture is explicit.

For each candidate, retain the registered point criteria of at least 20 originals rated as criticism by either reader and positive and negative agreement each at least 0.80. An interval extending below 0.80 signals limited precision. Review the disagreements and support by cell before advancing to later-window analysis. Confirmation on the later sample remains necessary. The balanced allocation gives no estimate of the population prevalence of criticism or its event-weighted volume.

The packet build is complete when its audited frame, 270 independent hash selections, source checks and reader files reconcile. Keep labels, source text and identifiers private. Archive only the aggregate packet manifest and verification report.

## Reproduction

Use DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1 and the two private checkpoints from the source audit. From the repository root, use a fresh private destination.

```bash
work=/tmp/m5-amplified-audit
packet=data/local/m5-criticism-annotation
python3 scripts/m5_prepare_amplified_reliability.py /data/dados/2022/twitter/corpus \
  "$work/discovery/channel-evidence.parquet" "$work/later/channel-evidence.parquet" \
  "$packet" "$packet/amplified-reliability"
```

The draw is deterministic. Packet keys and first build batch order are randomized and saved in the private crosswalk. Use the verified build for both readers.

## Verified packet handoff

The build reproduced the aggregate source audit and an independent implementation reproduced all 270 selected IDs. The packet contains 30 originals per cell in three blinded batches of 90. Raw retrieval covered 326 requested focal and context IDs. The focal bodies matched their audited digests and the verified writers and types agreed. The packet displays 56 context records and contains no repeated exact focal-body digest. A separate check verified all nine allocations, inclusion probabilities, the absence of prior focal IDs, private file modes and ZIP hashes. [Aggregate manifest](m5-amplified-reliability-manifest.json)

DuckDB raised an internal error on the first provenance join. Selecting the minimum eligible action ID in a grouped subquery implemented the same frozen provenance rule. The successful build took 89.4 seconds wall time and about 6.6 GiB peak RSS. The verified reader ZIP is in `data/local/m5-criticism-annotation/amplified-reliability/` with the private coordinator crosswalk alongside it. Both readers should complete separate copies of the same three batches. Independent ratings remain pending.
