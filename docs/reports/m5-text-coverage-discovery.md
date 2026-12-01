# Portuguese text coverage across the discovery window

**M5 · Discovery coverage extension · 2026-12-01**

The three-day audit found high attributable body coverage on all dates for standalone posts, replies, simple quotes and native repost originals. Repost-source coverage remained higher in group 0 than group 3, and combined quote/reply coverage was markedly uneven. The results support developing a candidate-directed criticism study with channel-specific missingness checks and a dedicated review of context sufficiency. The comparison retains separate denominators for authored posts, writers, amplified originals and repost events. [Pilot results](m5-text-coverage-pilot.md) · [Attribution runbook](m5-text-coverage-pilot-runbook.md)

## Design and execution

Use the same reconciled action and historical source rules as the pilot. Process the complete October 16–18 São Paulo discovery window in one batch. This provides an October 16 regression check and allows one historical source lookup for the window. It also allows direct deduplication of pooled writers and originals across dates. Report daily coverage by candidate query and group. The pooled comparative audience strata use distinct observed sharers and mark originals shared by both focal groups. No October 19–21 actions enter the audit frame.

The pilot measured 147.7 seconds for action reconciliation, 145.2 seconds for text lookup and grouping, and 45.7 seconds for independent verification. The largest measured peak was about 5.6 GiB RSS. The extension still scans the same archive and has more matched IDs to reconcile and group. Use four DuckDB workers and an 8 GiB memory limit with roughly 34 GiB free in private scratch at launch. All stages run sequentially in detached tmux. The frame and evidence checkpoints let the independent verifier and aggregate summaries rerun from saved work. The sample now selects routine and diagnostic cases per date with the pilot's seed and caps.

## Reproduction

Use the M3 Python, DuckDB and PyArrow dependencies. From the repository root on the research host:

```bash
corpus=/data/dados/twitter/corpus
work=/tmp/m5-text-coverage-discovery
mkdir -p -m 700 "$work"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 scripts/m5_text_coverage.py "$corpus" \
  runs/local/m3-discovery/discovery.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy "$work" --end 2022-10-19
python3 scripts/m5_measure_text.py "$corpus" "$work"
python3 scripts/m5_verify_text.py "$corpus" "$work"
```

The tmux socket is `m5-text-coverage` and the session is `discovery`. Each stage writes its log and exit marker under the private work directory. The existing pilot behavior remains the default end date for the frame builder.

## Reconciled action frame

The October 16–18 slice matched all **6,800,676** frozen native repost records row for row, including **6,764,928** assigned-sharer graph-eligible actions. The scan counted 10,880,372 seed copies, all in file-date partitions different from the corresponding action date. It identified 775,305 standalone posts, 1,379,492 replies, 210,239 quotes, 17,201 combined quote/replies and 25 conflicting-type actions. The last group is outside the text channels. Frame reconciliation and export took 165.8 seconds wall time on four workers and peaked at about 7.9 GiB RSS. The private frame was 190 MiB. [Aggregate frame and input hashes](m5-text-coverage-discovery-frame.json)

## Coverage and differences between groups

The table uses the pilot's conservative available-body definition. It requires an attributed writer and excludes URL-only bodies, conflicting bodies and possible truncation flagged by a terminal ellipsis. For native reposts, the writer and body are those of the original source.

| Channel | Available body and writer / pooled actions | Group 0 | Group 3 |
| --- | ---: | ---: | ---: |
| Standalone | 761,816 / 775,305 (98.26%) | 98.56% | 97.56% |
| Reply | 1,343,551 / 1,379,492 (97.39%) | 97.83% | 97.24% |
| Simple quote | 209,754 / 210,239 (99.77%) | 99.89% | 99.59% |
| Combined quote/reply | 16,440 / 17,201 (95.58%) | 99.19% | 88.18% |
| Native repost original | 6,696,163 / 6,800,676 (98.46%) | 99.36% | 97.19% |

- **Repost original recovery.** Group 0 exceeded group 3 on all three days. The action-level gap fell from 2.83 percentage points on October 16 to 2.32 on October 17 and 0.85 on October 18. Across the full window, 217,832 of 223,991 distinct referenced originals had qualifying bodies and writers. The five original IDs responsible for the most unavailable group 3 repost events accounted for 38,593 of that group's 76,196 unavailable events, about 51%. Source-level missingness can carry much more event weight than its count would suggest.
- **Authored material.** Across standalone posts, replies and simple quotes, 154,821 of 155,889 group 0 authors and 75,411 of 76,292 group 3 authors had at least one qualifying body. These totals deduplicate writers across dates and channels. They describe mechanical availability among participating writers.
- **Query and context.** Within focal date-by-query cells, simple-quote coverage ranged from 98.97% to 99.95%, and reply coverage from 96.90% to 98.15%. Combined quote/reply coverage fell to 38.45% in group 3's October 17 shared-query cell. The ellipsis flag accounted for 298 of its 301 unavailable bodies. Review whether terminal ellipses indicate actual truncation before using this channel in comparisons. The reference roles remain unresolved throughout the combined channel. A context record with a body and writer was available for 1,279,218 replies (92.73%) and 206,792 simple quotes (98.36%). Context recovery and sufficient context for interpreting criticism are distinct outcomes.
- **Hashtags.** Native repost sources had positive parsed tag records for 1,152,900 events and verified zero tags for 5,625,222 events. These counts describe the archived entities. Candidate target and stance still require contextual reading.

[Coverage, attrition, query and audience tables](m5-text-coverage-discovery-aggregates.json)

## Verification and runtime

All three stages completed successfully. The independent PyArrow packet contained 420 selections covering 390 distinct actions and 627 requested record IDs. The action counts by date were 126, 131 and 133. The checked fields, including action provenance, writer, exact body, hashtag state and applicable references, showed zero discrepancies. The October 16 coverage tables exactly reproduced the pilot, and date-by-channel action counts reconciled to the frame and attrition totals. The packet supports the extraction checks. It does not estimate semantic usability or a corpus-wide error rate. [Independent verification aggregates](m5-text-coverage-discovery-verification.json)

The text stage handled 9,182,913 actions in 104.7 seconds wall time and used 8.4 GiB peak RSS. This is about 87,700 actions per second for lookup, grouping and evidence output together. It ran faster than the one-day text stage despite a larger frame. The audit did not isolate cache, concurrent load or scan effects. Independent verification took 59.0 seconds and peaked at 8.5 GiB RSS. Across the three sequential stages, measured wall time totaled about 5.5 minutes. The private frame and channel evidence occupied about 622 MiB. The archived tables contain only aggregates.

## Feasibility decision

Advance to a **bounded Portuguese codebook and sampling design** for standalone posts, reply and simple-quote comments, and native repost originals. Budget independent review for reply and quote context and test the ellipsis rule during calibration. Keep combined quote/reply material separate pending a credible context-role procedure. Plan both distinct-original and event-weighted analyses and include a source concentration check because a few missing sources can carry substantial event weight. Before substantive scoring, define candidate target independently of collection query and verify an outcome-blind evaluation window. Coverage alone leaves stance prevalence, coding reliability and cross-group comparability on matched topics open.
