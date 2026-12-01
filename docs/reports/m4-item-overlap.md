# Do the dominant repost groups circulate the same original posts?

**M4 · Distinct-item circulation · Design and pilot · 2026-12-01**

The two largest frozen M3 groups shared **6,273 distinct originals** in the 16–18 October 2022 discovery window. That is **3.06% of the union** of their repertoires. More than half of all observed account–original links point to those shared items. The measured overlap is therefore small by distinct-item counts and prominent by volume. The degree-preserving reference is being tested before interpreting whether that overlap is unusual. [Observed aggregates](m4-item-overlap-observed.json)

## Population and observed overlap

One side of the bipartite graph contains sharing accounts and the other contains original post IDs. A binary edge records at least one verified native repost by that account of that exact original. This pilot uses the M3 graph eligibility rules for comparability, including resolved historical authors and the exclusion of self-reposts. It reads the 16–18 October São Paulo discovery ledger and frozen membership at their pinned hashes. It uses 6,764,928 actions, collapsed into 6,763,712 unique links from 631,099 sharers to 212,305 originals. The focal groups are the two largest by frozen account count, with canonical group label as a tie-break. Other groups stay in the graph and contribute to the original-post audience margins.

| Quantity | Count or share |
| --- | ---: |
| Distinct originals shared by the larger group | 144,274 |
| Distinct originals shared by the second group | 66,831 |
| Shared originals | 6,273 |
| Union of the two repertoires | 204,832 |
| Shared fraction of the larger group's repertoire | 4.35% |
| Shared fraction of the second group's repertoire | 9.39% |
| Jaccard overlap | 3.06% |
| Share of all account–original links pointing to shared items | 55.95% |

The last quantity includes sharers in other groups. Among originals with audiences of 100 or more observed sharers, 2,383 of 7,316 appeared in both focal repertoires. These are observations from the same interval used to learn groups. Exact post IDs measure common items. Political similarity and shared topics require content evidence. [M3 discovery freeze](m3-discovery-freeze.json) · [Item overlap design](reflexive-report-3.md)

## Degree-preserving reference

The target is uniform over simple bipartite graphs with the observed number of distinct items per account and number of distinct sharers per item. Group repertoire sizes emerge from the account-level allocations, so the reference measures their sizes as well as shared counts and Jaccard. Each lazy transition selects two edges uniformly, retains invalid proposals as self-transitions, and otherwise exchanges their original endpoints. This preserves both degree sequences and excludes duplicate pairs. The reverse switch has the same probability. Legal two-edge switches connect the simple bipartite degree-sequence space in the absence of additional edge restrictions. The target distribution is uniform. Convergence on this large, heterogeneous graph remains an empirical question. [Kannan, Tetali and Vempala](https://doi.org/10.1002/%28SICI%291098-2418%28199907%2914%3A4%3C293%3A%3AAID-RSA1%3E3.0.CO%3B2-G) · [Switch-chain mixing study](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0201995)

The [extractor](../../scripts/m4_item_overlap.py) built the graph in 1.3 seconds using DuckDB 1.5.6 and four workers. The [compiled switch kernel](../../scripts/m4_bipartite_switch.cpp) stores a flat edge list with a hashed duplicate check. It reuses hash nodes and updates the repertoire counts only for swaps involving different sides. It independently recomputes post degrees and overlap before exiting. The [small-graph check](../../scripts/m4_check_switch.py) enumerated 15 legal states and verified symmetric transitions and connectivity. Both observed and greedy-start compiled chains reproduced the enumerated score distribution within the fixture tolerance.

The [two-start host pilot](../../scripts/m4_overlap_pilot.py) uses 16 sweeps of 6,763,712 proposals per chain and logs one aggregate record per sweep. One chain starts at the observed graph. The other starts at a greedy realization of the same margins. The 16-core host uses two single-threaded chain processes. The 78 MiB graph and logs stay in private scratch, under `runs/local/m4-item-overlap`. The first launch lacked the NumPy dependency path and exited before processing. The corrected detached launch uses tmux socket `m4-item-overlap` and session `overlap-reference-pilot`. Check `reference-pilot.exit` and `reference-pilot.log`.

## Completion criteria

Check throughput and whether the two pilot trajectories approach the same range. Before interpreting an empirical reference, verify agreement across longer dispersed chains and report effective sample size and Monte Carlo error for shared counts and Jaccard. Examine overlap by audience band and assess sensitivity to date or query restrictions, which change the reference. The present reference preserves account activity and audiences across the three-day window. It does not condition on item availability for individual accounts. If the reference cannot be validated at scale, report observed overlap and the feasibility limit. A confirmatory claim requires a separately registered, untouched interval.

## Reference pilot checkpoint

Both 16-sweep chains finished with their degree and counter checks intact in **41.1 seconds wall time**. About 44% of all proposals were accepted, including the effect of the explicit laziness. In the last eight sweeps, the observed-start trace showed 79,567–79,930 shared originals and the greedy-start trace showed 79,547–79,950. Final Jaccard overlap was 37.85% and 37.81%, respectively. The observed 3.06% is far below both preliminary traces. Their agreement supports extending the reference diagnostics. These short traces provide neither a calibrated reference interval nor a p-value. [Two-start trace and runtime](m4-item-overlap-reference-pilot.json)

## Longer reference diagnostics

Launched four independent, single-threaded 64-sweep chains on the same discovery graph on 2026-12-01. Two start at the observed graph and two at the greedy realization. The [diagnostic runner](../../scripts/m4_overlap_diagnostics.py) uses distinct seeds, verifies the graph fingerprint, records shared counts by the observed audience bands, and saves each verified chain atomically for reuse. The compiled kernel again passed the exhaustive fixture. The review will use sweeps 17–64 to check agreement and estimate Monte Carlo precision, with the full trajectories retained for assessing the initial transient. The four chains use four of the host's 16 available CPUs and private scratch on `/tmp`, where 34 GiB was available at launch. The pilot timing projects roughly three minutes, subject to contention. The detached run writes `diagnostics.exit` and `diagnostics.log` under `runs/local/m4-item-overlap`. Date or query restrictions remain a separate sensitivity check within this task.

## Discovery reference diagnostic review

All four chains completed and passed the runner's integrity checks in 176.5 seconds wall time on four single-threaded workers. Across sweeps 17–64, the four chain means for shared originals ranged from 79,780 to 79,853. The observed-start means were 79,832 and 79,853, and the greedy-start means were 79,818 and 79,780. The pooled mean was 79,821 and the retained draws ranged from 79,417 to 80,190. Jaccard averaged 37.800% and ranged from 37.609% to 37.972%.

| Metric | Observed | Reference mean | Classical split R-hat | Approx. ESS | Monte Carlo SE of mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared originals | 6,273 | 79,820.7 | 1.0102 | 126 | 11.0 originals |
| Jaccard | 3.063% | 37.800% | 1.0099 | 130 | 0.0051 percentage points |

The precision estimates use 24 nonoverlapping eight-sweep batch means across the four chains. Approximate effective sample size divides draw variance by squared Monte Carlo standard error and is capped at the 192 retained draws. These diagnostics describe agreement and precision for the measured statistics and support a discovery comparison against the pooled reference. The retained range describes the sampled trajectories. It provides no calibrated tail probability.

| Distinct observed sharers per original | Observed shared | Reference mean shared | Difference |
| --- | ---: | ---: | ---: |
| 1 | 0 | 0 | 0 |
| 2–9 | 1,774 | 48,480.7 | 46,706.7 |
| 10–99 | 2,116 | 24,024.1 | 21,908.1 |
| 100+ | 2,383 | 7,316.0 | 4,933.0 |

Originals with 2–9 sharers account for about 64% of the absolute shortfall. Even the 100+ band has much less observed sharing across focal groups than the pooled reference. Under this reference, observed group repertoires share about 73,548 fewer originals on average. The pooled model permits reallocations across days and collection queries, and the group membership was learned in the same discovery window. The next sensitivity is to establish a feasible restricted reference and determine how much of the gap survives that comparison.

Reproduce this review with `python3 scripts/m4_review_overlap.py runs/local/m4-item-overlap/reference-diagnostics.json`. The [aggregate diagnostic evidence](m4-item-overlap-diagnostics.json) records fingerprints, seeds and the review settings.

## Date-restricted comparison

The daily reference asks how much of the overlap gap remains when each account's number of distinct originals and each original's number of distinct sharers are fixed separately for each São Paulo action date. Each daily graph is simple and has its own independently seeded uniform switch chain. Their product is the reference for the three-day statistic. All days share an original-ID index. At each sweep, take each group's union across dates and intersect those unions. This counts an item once even if each group shared it on a different day. It permits the same account–item pair to appear on several dates and preserves each day's binary margins. Audience-band labels use the observed pooled number of distinct sharers.

The [date-restricted runner](../../scripts/m4_overlap_by_day.py) checks the pooled observed link count, the observed pooled repertoire counts and band totals, and the agreement between the kernel and reconstructed daily counts at every sweep. The kernel's exhaustive 15-state fixture passed with the updated executable. The date restriction captures differences in observed daily activity and item audiences. Collection context and within-day availability remain outside this reference.

The two-start pilot ran four sweeps per day and finished in 15.3 seconds wall time, including 1.6 seconds to verify inputs and export 6,764,570 day-specific links. The daily graphs contained 3,194,015, 1,929,456 and 1,641,099 links. The largest graph and the two smaller graphs all ran in the pilot. The observed-start union exactly reproduced the pooled observed counts. A separate two-day fixture recovered a shared original from groups appearing on different dates. The two pilot chains ended at 79,747 and 79,562 shared originals. The four-chain launch uses four single-threaded workers on the 16-CPU host, with one date processed at a time per worker and temporary masks on the separate scratch filesystem. The pilot projects about four minutes at 64 sweeps per date, subject to contention. Each verified three-day chain is saved atomically for reuse. [Pilot aggregates and fingerprints](m4-item-overlap-day-pilot.json)

Reproduce the run from the repository root with DuckDB 1.5.6 and the existing M3 Python dependencies. The host build used GCC 11.4.0.

```bash
work=runs/local/m4-item-overlap/by-day
g++ -O3 -march=native -std=c++17 -Wall -Wextra \
  scripts/m4_bipartite_switch.cpp -o "$work/switch"
python3 scripts/m4_check_switch.py "$work/switch"
OPENBLAS_NUM_THREADS=1 python3 scripts/m4_overlap_by_day.py \
  runs/local/m3-discovery/discovery.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy \
  runs/local/m4-item-overlap/observed.json "$work/switch" "$work/diagnostics.json"
```

### Date-restricted result, 2026-12-01

Fixing the margins by date lowered the reference mean by 84 originals. The observed repertoires still shared approximately 73,464 fewer originals than this reference mean. Over 99.8% of the pooled absolute gap remained. An independent SQL aggregation by date and original verified the three observed daily shared counts of 3,283, 2,009 and 1,811. Of the 6,273 originals shared in the three-day union, 6,138 appeared in both groups on at least one common date and 135 qualified through sharing on different dates.

| Metric | Observed | Date-restricted mean | Pooled mean | Date-restricted split R-hat | Approx. ESS | Monte Carlo SE of restricted mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared originals | 6,273 | 79,737.1 | 79,820.7 | 1.0099 | 150 | 8.7 originals |
| Jaccard | 3.063% | 37.761% | 37.800% | 1.0134 | 144 | 0.0043 percentage points |

The four restricted chain means ranged from 79,720 to 79,756. Retained sweeps 17–64 ranged from 79,411 to 80,002 shared originals. As for the pooled review, these diagnostics support precision for the reference mean and do not calibrate a tail probability. The 2–9 observed-sharer band still accounted for about 63% of the gap. The restricted reference can generate overlap for some originals with one observed pooled sharer, because independently assigned daily audiences can include different accounts on different dates.

The four workers completed 1.73 billion proposals in 168.6 seconds wall time, including 1.2 seconds for graph export and input verification. End-to-end throughput was 10.3 million proposals per second across all workers, with about 45% accepted. Each chain took 166.9–167.5 seconds. This uses the same switch and degree checks as the pooled run, plus mask output, daily score verification and three-day union aggregation. [Four-chain traces and diagnostic summary](m4-item-overlap-day-diagnostics.json)

This discovery result supports limited circulation of the same original posts across the two frozen groups relative to both tested degree-preserving references. The date comparison addresses differences represented by daily account activity and item audience margins. Collection-query effects, within-day opportunities and confirmation in a separately registered interval remain open.
