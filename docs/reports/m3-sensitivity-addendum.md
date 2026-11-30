# Revised execution plan for the remaining M3 sensitivities

**M3 · Within-corpus repost pilot · 2026-11-30**

Which changes in the reference, weighting, and missing-author treatment materially change the holdout excess? The completed day-by-query and day-only exact results remain the baseline. This addendum registers a separate descriptive evaluation of the 12 cancelled stages, using the same frozen inputs and group memberships or the corresponding frozen refits. The [executable configuration](m3-sensitivity-addendum.json) fixes the decision rules before the revised sensitivities are scored.

## Methods and decision rules

- **Author and post exclusions.** Rebuild both margins after removing the top one, top five, or top 1% of eligible authors or original posts. Use the compact native exact sampler in reverse time. Score the event-weighted internal count. Run both top-1% cases early.
- **Endpoint scenarios.** Pair each frozen imputed ledger with its corresponding refit. Run all four scenarios and report their eligible action counts. Use the same optimized exact kernel and day-by-query reference. Prioritize the rare-source refits because they changed group assignments substantially in discovery.
- **Distinct dyads.** Use the validated exact assignment-producing kernel, which retains the whole-window deduplication. Time an eight-draw pilot with independent seeds and allow continuation only if the projected runtime fits the budget. This path retains the frozen binary.
- **Pooled.** Use a forward sequential importance proposal with fixed seeds and two independent repeats. Start with 512 complete draws per repeat after a 64-draw timing pilot. Require at least 75% effective sample size in both repeats, means within 0.01 percentage points, and central reference endpoints within 0.02 points. Use 2,048 per repeat if those criteria fail. Keep an unqualified result as a feasibility finding. The pooled output reports the effect and simulation diagnostics. This addendum defines no pooled p-value.

For all exact cases, use a separate eight-draw pilot, then 249 independent draws per stratum in the scored stage. Continue to 999 if the Monte Carlo 95% half-width for the excess exceeds 0.10 percentage points or the estimate lies within one point of either +5 percentage points or a five-point weakening from the primary result. Monte Carlo intervals account for simulation error conditional on the observed window. The central reference range describes allocations under the reference. The adaptive exact stages are descriptive and omit significance tests. Extension that exceeds the time budget retains the latest estimate and records the limit.

The exact pilots time fixed accepted draws with a two-minute batch timeout and project the initial work on two sampler processes per case. The stage budget is 45 estimated minutes, with an additional three-minute limit per exact production batch. The distinct-dyad child process has a 45-minute limit per invocation. Pooled repeats have a ten-minute process limit. The initial limits are runtime safeguards, and actual time can differ from the pilot. Independent cases use at most four case slots and publish pilot, draw, and failure checkpoints. A slow or failed case releases its slot after the applicable limit. Output from the revised workflow stays under `runs/local/m3-holdout-revised/`.

## Verification and interpretation

The [performance investigation](m3-sampler-performance.md#final-benchmark-and-recommendation) verified the optimized exact distribution and event-weighted scoring, but the new margins can change rejection rates. The launcher verifies the original freeze, ledger and membership hashes, the scenario ledgers and refits, and both experimental binary fingerprints. Exhaustive small fixtures passed for both candidate binaries. A reverse-time example also checked checkpoint reuse. The cancelled workflow and its five completed outputs are preserved under their original paths.

Review effect sizes, eligibility, Monte Carlo precision, and feasibility dispositions together. Cross-case differences can reflect changes to the population or reference. The threshold for a materially weaker result is a five-point decline from the completed primary excess. Evidence here concerns observed reposting in the holdout window.


## Launch and monitoring

The workflow started at 20:10 UTC in the detached `revised-sensitivities` session on tmux socket `m3-revised`. The `/home` filesystem ran out of space before the first launch could start a job. The generated performance inputs and new evaluation checkpoints use private scratch on the root filesystem, with their existing `runs/local/` paths retained as symlinks. The five frozen outcomes and cancelled-run markers remain in their original directories. The host has about 35 GiB available for scratch at launch.

Read `runs/local/m3-holdout-revised/workflow-status.json` for the workflow state and each case's `status.json` and `pilot-summary.json` for progress. Each valid result is committed locally as an atomic JSON file. The launcher emits a terminal bell at completion if attached. The user can disconnect from SSH or Codex while the jobs run.
