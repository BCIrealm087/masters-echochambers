# Second review of the frozen repost holdout

**M3 · Within-corpus repost pilot · 2026-11-30**

Does the excess internal reposting survive changes in the reference, weighting, source concentration and missing-author treatment? **Yes, across all 12 completed sensitivity comparisons.** The excess ranged from **+40.75 to +46.77 percentage points**, against **+45.54 points** in the primary reference. Removing the top 1% of authors produced the largest weakening, **4.79 points**, and removed **83.26%** of the eligible actions. This is evidence of persistent internal reposting among the frozen groups in the tested windows. The concentration result matters for describing how broadly that finding applies across sources.

## Reference and weighting

The discovery graph uses accounts as nodes and count-weighted directed arcs from sharers to historical original authors on 16–18 October 2022. The analysis scores verified holdout reposts from 19–21 October, São Paulo time, under the frozen partition or the matching refit for each endpoint scenario. The matched reference randomizes original slots while preserving sharer activity and original-post popularity and enforcing timing and self-repost constraints. [Evaluation freeze](m3-evaluation-freeze.md) · [Revised sensitivity addendum](m3-sensitivity-addendum.md)

| Comparison | Observed internal share | Reference mean | Excess |
| --- | ---: | ---: | ---: |
| Primary, day by query | 96.27% | 50.74% | +45.54 pp |
| Day-only | 96.27% | 49.58% | +46.69 pp |
| Pooled, weighted estimate | 96.27% | 49.50% | +46.77 pp |
| Equal weight per sharer | 91.31% | 49.89% | +41.42 pp |
| Equal weight per distinct dyad | 94.97% | 50.05% | +44.91 pp |

Both completed registered exact tests used 9,999 independent draws and gave one-sided Monte Carlo p = 0.0001 with the plus-one correction. The distinct-dyad result covers 3,161,473 observed ordered sharer–author pairs and recomputes the distinct-pair denominator after each reallocation. The equal-sharer and distinct-dyad comparisons use different units and both show large excesses.

The two pooled repeats each used 512 weighted draws and achieved effective sample sizes of 511.3. Their means differed by 0.0012 points and their central range endpoints by at most 0.0022 points. The central ranges were both about 49.46–49.55%. The pooled excess is a weighted descriptive estimate under the addendum, with no pooled p-value. [Aggregate results](m3-holdout-second-review.json)

## Source concentration and missing authors

| Comparison | Eligible actions | Observed internal | Reference mean | Excess |
| --- | ---: | ---: | ---: | ---: |
| Exclude top author | 4,569,785 | 96.12% | 50.34% | +45.78 pp |
| Exclude top five authors | 4,272,716 | 95.87% | 50.25% | +45.62 pp |
| Exclude top 1% of authors | 798,704 | 88.34% | 47.59% | +40.75 pp |
| Exclude top original post | 4,750,519 | 96.26% | 50.66% | +45.60 pp |
| Exclude top five original posts | 4,684,885 | 96.22% | 50.54% | +45.67 pp |
| Exclude top 1% of original posts | 1,671,573 | 93.57% | 50.52% | +43.05 pp |
| Internal, frequent-source completion | 4,776,150 | 96.47% | 50.79% | +45.68 pp |
| External, frequent-source completion | 4,776,150 | 96.37% | 50.81% | +45.56 pp |
| Internal, rare-source completion | 4,776,150 | 86.54% | 42.16% | +44.39 pp |
| External, rare-source completion | 4,776,150 | 86.53% | 42.15% | +44.38 pp |

The top-1% author exclusion reached 999 draws under the registered guard band. The estimated reduction was 4.79 points, just below the five-point weakening screen. Its 95% Monte Carlo interval for the revised excess was +40.743 to +40.749 points. The precision describes simulation error conditional on the retained population. The exclusion changes the set of actions sharply, so the difference cannot isolate a causal effect of popular authors. Removing the top 1% of posts removed 64.96% of actions and lowered the excess by 2.49 points. All other new exact comparisons used 249 draws and met the precision criterion.

The rare-source refits changed group membership substantially and reduced the raw internal share by about ten points. Their matched expectations also fell, leaving the excess within about 1.2 points of the primary estimate. This supports stability of the aggregate excess across these stress scenarios. It leaves open which finer group boundaries best describe the observed network. [Discovery refit review](m3-endpoint-refit-review.json) · [Finer-grained follow-up](m3-holdout-first-review.md#follow-up-on-finer-grained-communities)

## What follows?

The pilot supports a structural baseline of persistent internal reposting. Two dominant groups supplied 99.43% of primary eligible actions. The [first holdout review](m3-holdout-first-review.md) separately found that membership improved author prediction by 0.406 nats per action over prior ties and by 0.052 over popularity alone. Together these results justify carrying the frozen groups into the item-circulation and prior-contact studies. The results concern recorded sharing in three holdout days. Political alignment, exposure, trust and endorsement require their own evidence. The [thesis roadmap](thesis-direction-synthesis.md) places distinct-item circulation and the prior-contact coverage audit next, with finer subdivisions and linguistic repertoires available for later independently validated studies.

## Performance record

The revised run completed all 12 stages in **15 minutes 53 seconds**. The compact event-weighted cases took approximately 20–171 seconds each after input preparation, and the two pooled weighted repeats plus pilot took about 140 seconds. Distinct-dyad scoring on two workers used the frozen assignment-producing kernel and determined the workflow’s duration. Its eight-draw pilot projected 26.4 minutes for the stage, compared with 15.9 minutes observed including the pilot. These measurements describe a combined change in sampler, draw budget and scheduling, so the total runtime does not isolate any one optimization. Keep the measured pilot and stage times for planning future assignment-level analyses. [Runtime and result record](m3-holdout-second-review.json) · [Controlled sampler benchmark](m3-sampler-performance.md#final-benchmark-and-recommendation)
