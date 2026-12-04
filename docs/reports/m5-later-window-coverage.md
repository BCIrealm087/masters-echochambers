# Outcome-blind coverage audit for later authored criticism

**M5 · Coverage protocol · 2026-12-04**

Assess whether October 19–21 can support a writer-first comparison of authored criticism between frozen groups 0 and 3. The audit uses no criticism labels and exports aggregate counts. It selects no annotation sample. [Readiness assessment](m5-authored-study-readiness.md)

## Execution and decision rule

Use October 19 through October 21 inclusive in São Paulo action time. Reconcile and deduplicate the four M2 collection contexts, verify the frozen M3 partition and later repost ledger, and compare the reconstructed repost slice row for row as a provenance cross-check. Apply the verified M5 retrieval and attribution rules. Independently verify a private packet against raw archive records, releasing only diagnostics. Retain standalone posts, replies and simple quote comments in the authored frame. Group by the verified writer and report assigned writers in groups 0 and 3 separately, with other assigned and unassigned accounting. The eligible-body rule uses the existing conservative definition. The context sensitivity requires a recovered earlier record with a writer and body for replies and quotes, and retains standalone posts. This structural rule measures available context rather than human codability.

For each group, count observed writers with zero, one and multiple qualifying posts, once pooled and again by channel, query and date. Report the corresponding counts and post totals with the context requirement. The zero count starts from writers with a valid account in the captured authored frame, rather than all accounts in the frozen partition. Use the development evidence to count exact focal IDs and exact body matches, including previously displayed context IDs when recoverable, and use mechanically normalized text to flag recurring templates. Do not infer common topic or stance from such matches. [Discovery measurement](m5-text-coverage-discovery.md)

Advance a candidate window if the frozen inputs and action counts reconcile, the independent packet checks pass in the proposed channels, both focal groups retain enough distinct writers for a feasible writer-first draw, and prior-use review identifies no known use of the language outcomes to select the codebook. Describe any prior-use uncertainty and channel-specific limits. The main-study protocol will set the precision target, reader budget, sample size, handling of indeterminate and missing cases, and treatment of matching text before the sample is drawn. A large coverage frame alone cannot determine attainable precision.

## Prior-use check

The archived project record documents October 19–21 outcome use for M3 reposting and author prediction and M4 exact-original overlap. M5's development coverage, calibration, first reliability sample and recheck used October 16–18 action frames. The two private packet inventories contained 480 distinct focal IDs and 192 distinct displayed context IDs. Their encoded publication dates put none in October 19–21. The archived development rules identify the examples as illustrative and the focused review used the first M5 packet. No inspected record identified later-window criticism annotation that informed those rules. This audit covers the records available in the repository and private packet crosswalks. It cannot establish what readers may have seen outside the project.

The mechanical overlap checks compare exact IDs and exact attributed body digests against discovery coverage. A separate comparison against the displayed development packets normalizes case and whitespace and maps URLs and handles to the same placeholders. That screen detects exact matches under this normalization. Looser paraphrases, edits and shared topics require a different comparison.

## Results and decision

The audit supports **October 19–21 as the candidate window for the primary authored comparison**. Both groups have large eligible writer frames. Begin the primary design with attributable standalone posts, replies and simple quotes. Carry a recovered-context sensitivity and prespecify how recurrent text is handled, because dropping context-dependent posts or repeated text changes the two groups' frames by different amounts. The prior-use check supports endpoint-specific evaluation within the same corpus. It leaves unrecorded prior use and external generalization unresolved.

| Pooled authored frame | Group 0 | Group 3 |
| --- | ---: | ---: |
| Observed writers | 106,706 | 65,299 |
| Writers with no qualifying body | 925 | 801 |
| Writers with one qualifying post | 45,797 | 22,500 |
| Writers with two or more qualifying posts | 59,984 | 41,998 |
| Writers with at least one qualifying post | 105,781 | 64,498 |
| Writers retained when reply and quote context is required | 102,874 | 63,546 |
| Qualifying posts | 647,117 | 400,518 |
| Qualifying posts with context required | 614,825 | 383,929 |

Requiring context removed 2,907 eligible writers from group 0 and 952 from group 3, or 2.75% and 1.48% of their qualifying writer frames. For both groups the largest absolute drop by channel was in replies. The per-writer median was two qualifying posts in both groups. Channel counts overlap because a writer can contribute more than one type. [Writer counts by group, date, channel and query](m5-later-window-writers.json)

Among qualifying authored posts, zero IDs matched discovery focal or context IDs. Exact body digests matched discovery material for 14,439 group 0 posts (2.23%) and 2,302 group 3 posts (0.57%). The normalized match against displayed development focal text was much rarer, with 1,529 and 12 posts respectively. Those measures overlap and the two comparisons use different development frames. Retain a comparison excluding duplicate bodies, with the rule and resulting coverage specified before scoring. Semantic and looser template overlap remain unmeasured.

For sizing, under a simple planning case of one post per independently sampled writer and equal sample sizes, a group difference at 20% prevalence in both groups has an approximate 95% half-width of 7.8 percentage points at 200 writers per group, or 5.5 points at 400. At 50% prevalence the corresponding widths are 9.8 and 6.9 points. These planning values omit missingness, sampling weights, content dependence and annotation error. Use the writer counts and a feasible reader workload to choose and freeze the actual design. No evaluation sample or outcome labels were drawn.

## Verification and runtime

The later action frame matched all 5,188,313 frozen native repost records row for row and reconciled 4,770,214 graph-eligible actions. The independent packet covered 393 distinct actions with zero discrepancies on the checked fields. The outcome-blind audit does not establish whether context is sufficient to classify criticism. [Frame and hashes](m5-later-window-frame.json) · [Verification aggregates](m5-later-window-verification.json)

The four-worker frame stage took 152.2 seconds and reached about 7.9 GiB RSS. Historical text measurement took 60.8 seconds and about 7.9 GiB RSS. Independent PyArrow verification took 41.5 seconds and about 6.9 GiB RSS. The aggregate writer and overlap stage took 2.7 seconds and about 2.4 GiB RSS. The two private Parquet stages occupied about 645 MiB. Differences from the discovery timings were not isolated. The run used DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1.

From the repository root, use the same dependencies as discovery. The last command requires the verified private discovery channel evidence rebuilt for the reliability recheck.

```bash
corpus=/data/dados/twitter/corpus
work=/tmp/m5-later-coverage
mkdir -p -m 700 "$work"
python3 scripts/m5_text_coverage.py "$corpus" \
  runs/local/m3-holdout/holdout.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy "$work" --end 2022-10-22
python3 scripts/m5_measure_text.py "$corpus" "$work"
python3 scripts/m5_verify_text.py "$corpus" "$work"
python3 scripts/m5_audit_later_writers.py "$work/channel-evidence.parquet" \
  /tmp/m5-recheck-evidence/channel-evidence.parquet \
  data/local/m5-criticism-annotation "$work/writer-summary.json"
```
