# Does limited overlap of original posts persist after discovery?

**M4 · Later-window item-overlap evaluation · 2026-12-01**

The two largest frozen groups shared **5,467 original posts** on 19–21 October 2022, or **3.46%** of the union of their repertoires. The date-restricted reference averaged **60,170** shared originals. The observed count was **90.91% below** that mean and below every retained reference draw. Conditioning on collection query as well as date lowered the reference mean by about 470 originals. The shortfall persisted beyond the discovery window. [Evaluation protocol](m4-item-overlap-evaluation-protocol.md)

## Population and observed repertoires

The São Paulo action-date ledger, account array and weighted directed Leiden partition matched the frozen SHA-256 fingerprints. All nine eligible day-by-query action totals matched M3. The eligible 4,770,214 native reposts yielded 4,769,185 pooled account–original links from 320,729 assigned sharers to 160,262 originals. The focal repertoires had 104,200 and 59,285 originals, with a union of 158,018. The 5,467 shared originals drew 2,920,077 links, or **61.23%** of the pooled links across all assigned sharers. An independent SQL set intersection reproduced both repertoire sizes, the intersection and the shared-item link count. The discovery graph also reproduced its prior fingerprint through the updated extractor. [Observed aggregates, coverage and fingerprints](m4-item-overlap-holdout-observed.json)

## Reference results

| Interval and reference | Observed shared | Reference mean shared | Absolute shortfall | Relative shortfall | Observed Jaccard | Mean reference Jaccard |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Discovery, date | 6,273 | 79,737 | 73,464 | 92.13% | 3.06% | 37.76% |
| Later window, date | 5,467 | 60,170 | 54,703 | 90.91% | 3.46% | 37.65% |
| Later window, date and query | 5,467 | 59,700 | 54,233 | 90.84% | 3.46% | 37.36% |

The simulated repertoire sizes averaged 115,324 and 104,652 for the date reference and 115,760 and 103,752 for the date-and-query reference. Controlling for collection query left **99.14%** of the absolute gap measured by the date reference. The shortfall was somewhat smaller in relative terms than during discovery and remained large in both later-window comparisons.

| Observed distinct sharers per original | Observed shared | Date reference mean | Date-and-query reference mean |
| --- | ---: | ---: | ---: |
| 1 | 0 | 13.8 | 13.7 |
| 2–9 | 1,507 | 37,532.7 | 37,067.0 |
| 10–99 | 1,797 | 17,251.9 | 17,247.2 |
| 100+ | 2,163 | 5,372.0 | 5,372.0 |

The 2–9 sharer band contributes about 66% of the primary shortfall. The bands use observed pooled audiences. An original with one observed pooled sharer can acquire different sharers across dates in the reference.

| Reference | Range across retained draws | Range of chain means | Split R-hat | Approx. ESS | Monte Carlo SE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Date | 59,965–60,383 | 60,143–60,187 | 1.030 | 125 | 8.1 originals |
| Date and query | 59,447–59,936 | 59,662–59,715 | 1.016 | 108 | 9.5 originals |

Both comparisons passed the registered split R-hat and effective sample size criteria. In each, the observed count was below every retained draw. All eight chains completed with the degree-preservation and score checks intact. Each observed-start trace reconciled both the stratum counts and the pooled original-ID union. Regenerating the reviews from the archived traces reproduced the summary metrics. The comparisons support a descriptive replication and supply no calibrated tail probability. [Date traces and diagnostics](m4-item-overlap-holdout-date.json) · [Date-and-query traces and diagnostics](m4-item-overlap-holdout-date-query.json)

## Interpretation

In two chronological windows, the two frozen groups maintained largely separate exact-post repertoires. In the later window, a small shared set still accounted for over three-fifths of account–original links. Holding daily activity and item audiences fixed, then also holding their margins fixed within collection queries, leaves a large overlap shortfall. The result describes sharing among assigned accounts in the captured reposts. Individual exposure, political meaning, and how the archive sampled posts within each collection query remain unresolved.

## Reproduction

The host used DuckDB 1.5.6 and GCC 11.4.0. The compiled kernel passed the exhaustive fixture. Use the M3 Python dependencies and build from the repository root.

```bash
work=runs/local/m4-item-overlap/holdout
mkdir -p -m 700 "$work"
g++ -O3 -march=native -std=c++17 -Wall -Wextra \
  scripts/m4_bipartite_switch.cpp -o "$work/switch"
python3 scripts/m4_check_switch.py "$work/switch"
ledger=runs/local/m3-holdout/holdout.parquet
accounts=runs/local/m3-discovery/leiden-weighted/accounts.npy
labels=runs/local/m3-discovery/leiden-weighted/0.5-3.npy
export OPENBLAS_NUM_THREADS=1
python3 scripts/m4_item_overlap.py "$ledger" "$accounts" "$labels" "$work" --holdout
python3 scripts/m4_overlap_by_day.py "$ledger" "$accounts" "$labels" \
  "$work/observed.json" "$work/switch" "$work/date.json" --holdout
python3 scripts/m4_overlap_by_day.py "$ledger" "$accounts" "$labels" \
  "$work/observed.json" "$work/switch" "$work/date-query.json" --holdout --by-query
```

The two reference runs were launched concurrently in detached tmux with four single-threaded chain workers each on the 16-CPU host, holding each stratum's masks in private temporary scratch. Completed chains are checkpointed as aggregate traces. The launch used four DuckDB threads per export. The discovery benchmark processed 6.76 million daily links with four workers in 169 seconds. The later window has about 70% as many links per reference, with simultaneous execution potentially adding memory and CPU contention. [Discovery runtime](m4-item-overlap.md#date-restricted-result-2026-12-01)

Both references processed 4,769,889 within-stratum links and 1.221 billion proposals each. Date took **166.6 seconds** with 7.33 million proposals per second and 44.60% acceptance. Date and query took **160.3 seconds** with 7.62 million proposals per second and 44.29% acceptance. Export and input checks took 1.1 and 1.7 seconds, respectively. The date run used three graphs of 1.56–1.65 million links and the sensitivity used nine graphs of 0.21–0.93 million links. These are timings from concurrent execution. The smaller sensitivity graphs had slightly higher throughput in this run, with the effect of graph size and shared host resources unmeasured separately.
