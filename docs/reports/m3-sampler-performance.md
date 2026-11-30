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
