# Improving the matched-post permutation sampler

**M3 · Performance investigation · 2026-11-30**

Can the day-only and pooled matched-post references run in hours while preserving the registered legal allocations and statistic? The frozen day-only reference took about 69 hours. It used 103,004,956 proposals for 29,997 accepted stratum draws. October 20 needed 4,118 proposals per accepted draw and October 21 needed 5,887. The pooled production reference was cancelled before its first saved batch. This investigation benchmarks isolated binaries and timing inputs. The frozen output and cancellation markers remain intact.

## First profile

The research host is an Intel Xeon E-2378 with eight physical cores, 16 logical CPUs and 62 GiB of RAM. The first diagnostic used one process at a time and a fixed cap of 512 proposals per variant and input. It compared the frozen C++ binary, a compact forward kernel and the same compact kernel traversed in reverse. The inputs use frozen holdout margins, including the full pooled input. The script discards sampled outcome scores and records timing and work counts. Times include input loading and setup.

| Input | Frozen forward | Compact forward | Compact reverse |
| --- | ---: | ---: | ---: |
| 20 October | 4.96 s | 2.25 s | 1.03 s |
| 21 October | 4.01 s | 1.83 s | 1.10 s |
| Pooled | 5.35 s | 2.18 s | 1.31 s |

These are proposal-cost diagnostics. All nine short probes produced zero complete draws, so the results do not verify accepted-draw throughput or the 80% wall-time target. The [aggregate initial profile](m3-sampler-performance-first-profile.json) records proposal and visited-slot counts. Reverse order roughly halved the visited slots per proposal. A separate short probe prioritizing risky accounts among rows with identical legal release sets changed performance very little, with inconsistent direction across dates.

## Exactness and experimental scope

In forward order, each action selects uniformly among released, unused original slots. In reverse order, each original selects uniformly among unused actions occurring at or after its publication. Once ordered by the corresponding clock, the pool size at step i equals the number released minus i previous choices. It is fixed across legal prefixes. Both constructions therefore give equal proposal mass to each full time-feasible slot permutation and induce the same uniform reference after rejection of any allocation containing a self-repost. Group agreement is symmetric under exchange of the paired slots. Multiple copies remain separate slots. Risk ordering only permutes rows whose set of time-feasible slots is identical.

The compact kernel uses dense account codes and precomputed release counts, and packs group and account into one 32-bit slot when they fit. Its bounded random indexing uses multiply and rejection to avoid modulo bias. The kernel currently benchmarks the event-weighted internal count. Production interfaces and the frozen binary are unchanged. All 24 sample-distribution comparisons against exhaustive enumeration passed across four fixtures, three orders and the exact and weighted modes. The fixtures include a disconnected swap space, repeated post slots, timing constraints and an unassigned group. Compile with GCC 11.4.0 and `-O3 -std=c++17 -Wall -Wextra`. Use [the driver](../../scripts/m3_reference_benchmark.py) to prepare, validate and measure the experimental kernel.

## Next measurements

Equal-accepted-draw timing began on October 20 and 21. Repeat enough draws and seeds to separate acceptance variability from kernel speed. For the pooled case, report where the exact sampler fails to produce usable draws within the benchmark budget. Separately test sequential importance sampling with legal-choice probabilities and measure effective sample size, weight concentration, and agreement with the existing day-only exact reference. Treat statistical draw-budget reductions separately from software throughput.

## Precision and first equal-draw check

Three accepted October 20 draws took 110.29 seconds with the frozen sampler and 14.22 seconds with compact reverse traversal in the first equal-draw trial. Both kernels target the same legal allocation distribution. The reverse trial needed 7,574 proposals and the frozen forward trial needed 10,904, so this 87% wall-time reduction includes random variation in how many proposals were needed. The observed proposals-per-second ratio was about 5.4. A three-draw comparison is too noisy to verify the overall target, and the October 21 comparison is still in progress.

The [precision diagnostic](../../scripts/m3_reference_precision.py) resampled each completed exact global reference 1,000 times at each of five budgets. For both day-only and day-by-query, at 99 draws the 95th percentile of absolute error in the reference mean was below 0.005 percentage points, and the 95th percentile of the larger endpoint error for the central 95% reference range was below 0.013 percentage points. At 999 draws these errors were below 0.002 and 0.005 points respectively. This is an empirical repeatability check against the two finished global references. Smaller budgets still coarsen the p-value floor to 0.01 at 99 draws or 0.001 at 999 draws. These diagnostics do not validate those budgets for small groups, near-threshold effects, or the pooled reference. The [aggregate precision checkpoint](m3-sampler-performance-precision.json) includes the seed, budgets, and diagnostics.

## Constraint-aware proposal

Sequential importance sampling chooses uniformly among the released unused slots whose accounts differ from the current row. An allocation's importance weight relative to the uniform time-only proposal is the product of legal-choice fractions at each row. In log space this adds the logarithm of each legal fraction. An incomplete proposal contributes zero weight. Normalizing these weights estimates the uniform legal reference, with finite-sample ratio bias and Monte Carlo uncertainty. Use this technique for separately validated weighted estimates. The exact independent-draw plus-one p-value is unavailable for these weighted samples.

The initial reverse probes completed 512 allocations each on October 20, October 21, and the pooled input. Effective sample sizes were 491, 489 and 459, respectively. Their implied time-only rejection acceptance probabilities were approximately 0.000242, 0.000169 and 0.000000000252. The first two estimates are consistent with the corresponding exact runs. The pooled estimate suggests that faster execution of the same rejection procedure would still leave it impractical. Pooled accuracy is under review through independent forward and reverse weighted proposals. The weighted checks also compare the daily reference mean, central range and a moderate tail cutoff against the archived exact draws.

## Weighted validation on completed daily references

For this workload, compare the global reference mean within 0.01 percentage points and the central range endpoints within 0.02 points to the archived exact draws. Use at least 75% effective sample size and inspect a moderate tail near 5%. These are investigatory criteria for sampler error, comfortably below the five-point scientific screen. They do not authorize changing the registered production test.

| Benchmark | Complete weighted draws | Seconds, one worker | Effective draws | Difference from exact mean | Largest reference endpoint difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| October 20 | 2,048 | 95.3 | 1,961 | −0.00162 pp | 0.00346 pp |
| October 21 | 2,048 | 90.2 | 1,960 | −0.00038 pp | 0.00429 pp |

The two moderate-tail estimates differed from their exact samples by 0.65 and 0.11 percentage points of probability, respectively, within 1.3 combined Monte Carlo standard errors. They do not establish extreme-tail accuracy. Separately, 1,000 simulated weighted runs on small discovery-derived margins reproduced the enumerated reference means and moderate tails. Nominal 95% normal-interval coverage was 93.5–94.9% across the initial scenarios and estimands. Those initial simulated proposals had essentially constant weights. An added self-repost stress scenario and independent pooled checks are in progress. [Aggregate weighted validation](m3-sampler-weighted-validation.json)

The benchmark driver now saves each completed trial atomically with the input and executable hashes, seed and draw budget. A restart fixture reproduced prior timing records and refused a different draw budget.

## Other avenues considered

Time-based factorization would be exact if a prefix of action slots must consume all originals available to that prefix. Counting those forced boundaries found none before the last slot in any daily or pooled input, in either direction. The host's PCI inventory exposed a Matrox display controller and no compute GPU, so local GPU offloading is outside this benchmark. The follow-up CPU profile tests using both halves of each generator word with the native compiler target. Given the observed proposal counts, a large improvement in per-proposal speed may still leave the exact pooled rejection run impractical.

The independent weighted proposal could also support an independence Metropolis transition. A reversible-chain rank test offers a distinct route to a valid test even when independent uniform draws are difficult. It would require a new validation of the transition and power, and would not by itself produce independent reference draws for estimating the central range. Partial rejection sampling offers another exact direction, but the proposal’s random slot deletions create dependencies between events. Reusing prefixes or retrying only the first invalid slot requires a separate proof for these constraints. [Besag and Clifford](https://doi.org/10.1093/biomet/76.4.633) · [Guo, Jerrum and Liu](https://arxiv.org/abs/1611.01647)

## Equal-draw completion and difficult-tail check

For three accepted draws on October 21, the original took 343.79 seconds and compact reverse took 54.95 seconds. Across the two hard dates, compact reverse used about 85% less wall time in these small trials. It also generated fewer proposals by chance. On October 21, the observed proposals-per-second gain was about 3.5× despite the larger equal-draw wall-time gain. The repeated fixed-proposal profile is needed to estimate throughput with less noise.

The added self-repost stress fixture reassigned hypothetical authors once per post to create overlaps with sharers while retaining a legal observed assignment. In 1,000 trials with 512 complete weighted draws, the median effective sample size fell to 137 and the least feasible stratum completed 21.5% of proposals. Mean interval coverage was 95.1%, while the nominal 95% normal interval for the moderate tail covered only 78.3%. A direct weighted-tail test rejected 3.7% under the synthetic null, compared with 2.1% for the enumerated test on the same discrete reference. This supports weighted effect-size estimation with diagnostics and argues against treating unadjusted weighted tail estimates as exact p-values. [Aggregate validation and equal-draw timings](m3-sampler-weighted-validation.json)

## Independent pooled checks

A forward pooled trial completed 2,048 importance draws in 301.5 seconds, with effective sample size 2,046. An independent reverse trial completed 1,024 draws in 151.1 seconds, with effective sample size 916. Both estimated a pooled reference mean near 49.50%. Their means differed by 0.00189 points and the endpoints of their central reference ranges by at most 0.00365 points. The difference in means is about 2.1 combined standard errors of the Monte Carlo estimates. It is smaller than the exploratory 0.01-point equivalence tolerance. The exact pooled reference has no completed draws for comparison. Directional agreement, small exact fixtures, and the day-only comparisons support estimating the center and central range with the weighted approach. They establish no extreme-tail calibration. These are benchmark estimates. The cancelled pooled stage remains recorded as cancelled.

The two pooled trials imply about one legal allocation per 3.8–3.9 billion time-feasible proposals. At the initial compact reverse probe's throughput, that estimate would require roughly 110 days of single-worker proposal time for **one** accepted exact pooled allocation. This is an order-of-magnitude extrapolation from weighted estimates of acceptance and bounded exact throughput. No completed exact pooled trial supplied an observed acceptance rate.

In the self-repost stress case, increasing from 512 to 2,048 complete proposals improved moderate-tail coverage from 78.3% to 86.8%, still well below the nominal 95%. The median effective number of exceedances was only 14.6, despite an overall median effective sample size of 518. Report tail-specific diagnostics in addition to overall effective size for any future weighted sensitivity. Prefer the exact sampler for inferential decisions where independent draws are feasible. [Pooled and stress-check aggregates](m3-sampler-weighted-validation.json)

## Numerical and score-loop alternatives

A close-to-zero Taylor approximation for the per-slot log weight changed the paired log weights by at most 5.7 × 10⁻¹⁴ and kept all paired scores identical. Across the three short timing runs it had no consistent speed benefit, so the standard logarithm remains the preferred implementation. Deferring scores by replaying successful proposals from their saved generator states also preserved output and had no material throughput benefit. Both experiments used the same seed and input for paired comparisons. [Paired microbenchmarks](m3-sampler-weighted-validation.json)

A conservative weighted rank test is a further option for the pooled null. Let W be the importance weight, T the event-weighted internal count and X the observed allocation. Add W(X) to both the weighted exceedance sum and the sum of proposal weights. The resulting ratio is a valid conservative Monte Carlo p-value under the fixed-margin null when the proposal covers every legal allocation, the observed allocation's weight can be evaluated, and the proposal is fixed independently of the observed pairing given the margins. The normalization of the proposal conditional on completion cancels in the ratio. For forward traversal, order the action rows by their own time and ID. Ordering the original rows by their paired observed action in a reverse weighted test would require a separate invariance check. The ordinary plus-one p-value belongs to the independent uniform sampler.

A five-slot fixture enumerated all 11 legal observed and proposal allocations, with three distinct weights and positive probability of an incomplete proposal. The observed-weight replay matched exact proposal ratios. Enumerating the corrected test's 16 attainable p-values confirmed that its null rejection probability never exceeded the threshold on that fixture. In a separate calibration with 1,000 discovery-derived null observations per scenario and 512 weighted draws per observation, corrected rejection rates were 3.5%, 3.1% and 2.5% for the base, concentrated and concentrated self-repost cases. The corresponding enumerated tests rejected with probabilities 3.63%, 3.35% and 2.84%. In the additional self-repost case, the median number of effective moderate-tail exceedances was only 3.6. The corrected test addresses significance validity and does not stabilize the raw tail estimate. This test is an experimental alternative to the frozen protocol. It does not require claiming accurate estimates of an extreme tail probability. [Harrison, 2012](https://doi.org/10.1093/biomet/asr079)

## Reproducing the final benchmark

Build the timed compact binary from revision `c143e71` of [the C++ kernel](../../scripts/m3_reference_benchmark.cpp) with GCC 11.4.0 and `-O3 -march=native -std=c++17 -Wall -Wextra -DM3_USE_BOTH_RANDOM_HALVES`. Use the binary pinned by the [evaluation freeze](m3-evaluation-freeze.json) as the baseline. The native flag targets this Xeon. Other hosts should recompile and repeat the benchmark. The benchmark inputs derive from the frozen ledger and memberships with [the driver](../../scripts/m3_reference_benchmark.py) in `prepare` mode. Store those inputs locally. The following commands assume the baseline and native binary paths have been set and the two private data paths refer to the frozen directories.

```bash
study=runs/local/m3-performance
discovery=runs/local/m3-discovery
holdout=runs/local/m3-holdout
python3 scripts/m3_reference_benchmark.py validate "$native"
python3 scripts/m3_reference_benchmark.py concurrency "$study" "$baseline" "$native" \
  "$study/production-workers-profile.json" --days 2022-10-19 2022-10-20 2022-10-21 all \
  --proposals 512 --workers 8 --seed 1471100
python3 scripts/m3_reference_benchmark.py compare-archive "$native" "$holdout/holdout.parquet" \
  "$discovery/leiden-weighted/accounts.npy" "$discovery/leiden-weighted/0.5-3.npy" \
  "$holdout/reference-day-context--True" "$study/native-exact-holdout-check.json"
```

Use the timing driver's `measure` command to repeat equal-accepted-draw trials with `--variant baseline --variant native-reverse --native "$native" --days 2022-10-20 2022-10-21 --draws 3 --limit 50000 --seed 9260`, passing the existing baseline and compact paths and a local output file. The [precision driver](../../scripts/m3_reference_precision.py) implements the reduced-budget, weighted real-input and synthetic calibration checks. The frozen output hashes, both reference implementations and the cancellation markers are the audit surfaces.

## Final benchmark and recommendation

The native compact reverse sampler achieved the performance target on the research-host benchmark. It preserved the legal-allocation reference and the event-weighted internal count. It completed identical targets of three accepted draws per day on October 20 and 21 in **50.5 seconds combined**, versus **454.1 seconds** with the frozen binary. That is an **88.9% wall-time reduction** in small trials. Proposal counts varied by chance. For a less variable throughput comparison, the three-seed single-worker profile used equal proposal counts on both days and the pooled input and took **84.6% less time**. The eight-worker profile covered all three dates and the pooled input and used **85.6% less wall time** across the equal-proposal trials.

| Input | Frozen, eight workers | Native compact reverse, eight workers |
| --- | ---: | ---: |
| October 19 | 10.82 s | 1.99 s |
| October 20 | 11.46 s | 1.29 s |
| October 21 | 9.40 s | 1.28 s |
| Pooled | 11.96 s | 1.72 s |

Each cell used 4,096 total proposals and recorded acceptances separately. A forecast from those measured rates and the completed day-only run's actual proposal counts gives **9.1 hours** with the native sampler. The same calculation predicts 71.7 hours for the baseline, close to its observed 69.1 hours. These estimates assume comparable system load and proposal cost over the full run.

The exact native candidate passed the exhaustive validation fixtures. Three independent 2,048-draw real-input checks on the `both` query strata matched the existing exact means within **0.003 percentage points** and central reference endpoints within **0.01 points**. Rerunning the checked-in comparison command reproduced those estimates exactly at the same seeds. The [final benchmark record](m3-sampler-performance-final.json) archives the inputs' hashes where measured, compiler settings, proposal counts, timings and exact comparisons. The benchmarked interface supports the event-weighted statistic for day-only and pooled comparisons. Other weighted or group statistics still use the frozen evaluator.

**Day-only and similarly feasible strata.** Use the optimized exact kernel in a separately approved evaluation revision. A separately registered smaller draw budget could further shorten global effect-size sensitivities where their reference precision is adequate. Retain enough draws for any requested tail resolution and group correction.

**Pooled.** The exact rejection benchmark remains limited by acceptance. Even at the measured eight-worker native rate, the weighted acceptance estimate implies roughly 19 days of compute per expected independent exact draw. Use the separately validated weighted proposal for pooled reference means and central ranges if the researcher approves a revised evaluation. A conservative weighted rank test is available as a validated prototype for a revised protocol, with a fixed proposal, an observed-allocation weight, independent proposal draws and explicit power checks. The pooled benchmark supplied no production p-value. These rules also apply when a sensitivity changes the eligible margins enough to make acceptance unpredictable.

The investigation is complete. All five completed frozen outputs still match their saved hashes, and the pooled and 11 queued stages remain cancelled. The second M3 review can proceed with the completed evidence while decisions about rerunning the missing sensitivities remain with the researcher.
