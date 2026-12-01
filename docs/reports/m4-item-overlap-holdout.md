# Does limited overlap of original posts persist after discovery?

**M4 · Later-window item-overlap evaluation · 2026-12-01**

The two largest frozen groups shared **5,467 original posts** on 19–21 October 2022, or **3.46%** of the union of their repertoires. The registered evaluation compares this count with references that preserve daily account activity and original-post audiences, with and without conditioning on collection query. [Evaluation protocol](m4-item-overlap-evaluation-protocol.md)

## Population and observed repertoires

The São Paulo action-date ledger, account array and weighted directed Leiden partition matched the frozen SHA-256 fingerprints. All nine eligible day-by-query action totals matched M3. The eligible 4,770,214 native reposts yielded 4,769,185 pooled account–original links from 320,729 assigned sharers to 160,262 originals. The focal repertoires had 104,200 and 59,285 originals, with a union of 158,018. The 5,467 shared originals drew 2,920,077 links, or **61.23%** of the pooled links across all assigned sharers. An independent SQL set intersection reproduced both repertoire sizes, the intersection and the shared-item link count. The discovery graph also reproduced its prior fingerprint through the updated extractor. [Observed aggregates, coverage and fingerprints](m4-item-overlap-holdout-observed.json)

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
