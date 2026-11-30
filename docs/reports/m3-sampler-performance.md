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
