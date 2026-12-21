# Research progress

Last updated 2026-12-21.

| Current milestone | Current task | Status |
| --- | --- | --- |
| M6 · Language and repost prediction | [Set the scope of the language-prediction evaluation](docs/reports/m6-development-controls.md#decision-before-evaluation) | Development control audit complete. October 22–24 reserved from scoring. |

## M6 · Language and repost prediction

**Article handoff, 2026-12-21.** The [research article](README.md) brings the network, circulation and political language findings together for computer science and political science readers. The [update protocol](readme-protocol) runs only on explicit request. The active research task is the development benchmark.

**Readiness handoff, 2026-12-21.** The [outcome-blind audit](docs/reports/m6-language-prediction-readiness.md) identified October 22–24 as the candidate reserve and 2,452,087 eligible actions with a known author and at least three earlier qualifying posts for both endpoints. The next task is a development-only matched benchmark. Complete it after verifying feature provenance, candidate normalization, topic and stance controls, computation cost and a score-ready protocol. Keep the reserve closed to prediction scoring until the protocol is frozen.

**Development benchmark handoff, 2026-12-21.** The [matched benchmark](docs/reports/m6-development-benchmark.md) verified exact normalization on common author support. Bigram similarity improved the October 21 development log score chiefly on familiar ties and high-volume authors. The current topic and stance proxies do not establish a controlled language effect. Validate the controls and refine the comparison in development before freezing a reserve test.

**Development control audit handoff, 2026-12-21.** The [criticism validation and matched lexical sensitivity](docs/reports/m6-development-controls.md) found limited transfer for the classifier and zero calibrated bigram weight once single-word similarity was shared. The archived labels cover candidate criticism. Evaluating prediction beyond topic and stance requires independent references for those constructs. Set the scope before freezing a reserve comparison.

## M5 · Text coverage and attribution

**Objective.** Establish whether the archive supports attributable Portuguese text and hashtag measurements for the frozen repost groups.

**Runbook handoff, 2026-12-01.** Completed the [October 16 pilot specification](docs/reports/m5-text-coverage-pilot-runbook.md) with input, attribution, sampling, reconciliation and verification rules. Next implement and run the bounded audit. Completion of the pilot requires reconciled aggregate coverage, independent source checks and a decision on which channels to extend.

**Pilot frame checkpoint, 2026-12-01.** The October 16 actions reconciled to all 3,212,220 frozen repost records. Archived [counts and runtime](docs/reports/m5-text-coverage-pilot.md#reconciled-action-frame). Text coverage and source checks are running in detached tmux.

**Pilot handoff, 2026-12-01.** [Completed text coverage and independent verification](docs/reports/m5-text-coverage-pilot.md). Recoverable attributed bodies covered 98.17% of repost events and 97.53%–99.70% across standalone, reply and simple quote channels. All 126 sampled actions agreed on the fields checked. Extend the audit to the remaining discovery dates and retain unresolved combined quote/reply roles as a separate limitation.

**Discovery coverage extension start, 2026-12-01.** Recompute coverage for October 16–18 in one scan to obtain disjoint daily and deduplicated pooled totals. Complete after verifying the frozen action frame and independent packet, comparing missingness across dates and groups and recording a feasibility decision.

**Discovery coverage handoff, 2026-12-01.** Completed and independently checked the [October 16–18 coverage audit](docs/reports/m5-text-coverage-discovery.md). Repost body-and-writer coverage was 99.36% in group 0 and 97.19% in group 3. Combined quote/reply coverage and context roles limit that channel. The next task is to design the bounded Portuguese codebook and sample, with context and source-concentration checks.

**Annotation design handoff, 2026-12-01.** Drafted the [Portuguese criticism codebook](docs/reports/m5-codebook-critica.md) and [bounded pilot design](docs/reports/m5-criticism-annotation-pilot.md), including probability frames, a separate challenge sample, blinded double annotation and reliability criteria. The next task is to prepare the private packets and arrange the independent judgments.

**Packet preparation start, 2026-12-01.** Build private routine, calibration and challenge packets with a separate crosswalk. Complete after reconciling the sample counts, checking body and context retrieval and verifying the blinding fields.

**Packet handoff, 2026-12-01.** Verified the [private packet build](docs/reports/m5-annotation-packet-handoff.md#verified-handoff). It contains 24 calibration items and 246 independent items, including 210 routine and 36 challenge items. The next task is calibration and independent double annotation.

**Calibration revision, 2026-12-01.** Consolidated both readers’ feedback in [codebook v0.2](docs/reports/m5-codebook-critica.md). Recorded the reported original independent agreement of 89.58%. The proposed blank-field convention remains open for joint confirmation before the independent packet is annotated.

**Codebook freeze, 2026-12-01.** Both volunteers confirmed [version 0.2](docs/reports/m5-codebook-critica.md), including the blank-field convention. The private reader kit now contains the official manual. The reported independent calibration agreement remains 89.58%. Next collect the two independent annotations.

**Calibration archive checkpoint.** Saved the revised calibration TSV in private project storage. It contains all 24 original item keys, unchanged focal and context fields, and 48 populated candidate labels. It is recorded as a revised copy. The two original independent submissions are needed to verify the reported 89.58% calibration agreement.

**Independent annotation intake, 2026-12-03.** Archived both emailed TSVs unchanged in private storage. Reader A’s file matched all 246 item keys and source fields and supplied 492 recognized labels. Reader B’s file had 245 matching keys, 239 rows with extra fields, and one row with a missing field. Apparent label and source-field mismatches are confounded by malformed rows. Hold agreement scoring until a corrected independent export is available. Preserve both original submissions.

**Independent annotation checkpoint, 2026-12-03.** Accepted B’s corrected export and scored both readers on the 246-item packet. Authored criticism passed the numerical agreement gates for both candidates. Amplified criticism missed the positive-agreement threshold. [Reliability report](docs/reports/m5-annotation-reliability.md). Next review disagreement evidence before finalizing the main-study scope.

**Disagreement worksheet handoff, 2026-12-03.** Prepared two private worksheet views covering 72 candidate-level disagreements across 67 items, including 27 amplified cases and 15 Lula reply cases. The reader view hides previous judgments. The coordinator view retains both judgments and provides separate adjudication fields. The next step is independent explanations followed by discussion.

**Focused review intake, 2026-12-04.** Archived both returned worksheets privately and verified all 72 cases and agreement between their final decision fields. The [aggregate review](docs/reports/m5-focused-disagreement-review.md) records 18 documented written convergences and 54 arbitrations without subsequent confirmation from B. The original independent reliability estimates govern the next design decision.

**Reliability recheck start, 2026-12-04.** Drafted the [Portuguese clarifications](docs/reports/m5-codebook-recheck-addendum.md) and fixed the fresh-draw plan. Complete preparation after checking rebuilt coverage and verifying a private packet with no prior focal items or exact source-body reuse. Independent reader judgments follow.

**Reliability recheck packet handoff, 2026-12-04.** Rebuilt coverage matched the archive. The [verified private packet](docs/reports/m5-annotation-recheck.md#verified-packet-handoff) contains 210 fresh focal items without prior ID or exact displayed-body reuse. Collect two independent annotations under manual 0.2 and the addendum.

**Reliability recheck intake, 2026-12-04.** Both originals archived privately. A passed validation. B had extra fields on 171 rows and one changed focal text. Unique rating pairs allowed [provisional scoring](docs/reports/m5-annotation-recheck.md#returned-submissions-and-provisional-results) on 209 unchanged items. All four comparisons passed the point gates. A corrected B export is pending for final disposition.

**Reliability recheck handoff, 2026-12-04.** B’s corrected TSV passed strict validation. All four comparisons passed the registered point gates using all 210 items. The [final report](docs/reports/m5-annotation-recheck.md#final-recheck-after-corrected-export) advances authored criticism as primary and retains amplification as secondary pending more precise reliability evidence.

**Authored main-study readiness assessment, 2026-12-04.** Reviewed the documented direction, reliability evidence, later-window history and current coverage code. The [assessment](docs/reports/m5-authored-study-readiness.md) identifies an outcome-blind coverage runbook and frame decision as the next prerequisites to freezing the main-study protocol. No later-window language outcomes were opened in this review.

**Later-window coverage handoff, 2026-12-04.** The [outcome-blind audit](docs/reports/m5-later-window-coverage.md#results-and-decision) reconciled the frozen action ledger, verified 393 sampled actions and found 105,781 and 64,498 qualifying writers in the two focal groups. Advance October 19–21 as the candidate authored evaluation window. Freeze the main-study estimand, sample size, context, duplicate-text and missingness rules before drawing an annotation sample.

**Authored main-study protocol handoff, 2026-12-04.** Froze the [October 19–21 protocol](docs/reports/m5-authored-criticism-main-protocol.md) before sampling or opening outcomes. The primary design draws 300 writers per focal group and one post per writer, with independent double coding, missingness bounds, and context and duplicate-text sensitivities. Packet construction is next.

**Authored main-study packet handoff, 2026-12-04.** Verified the [private 600-item packet](docs/reports/m5-authored-main-packet.md#verified-handoff), with 300 writers per group and six blinded batches of 100. The shareable manifest records the pinned inputs and aggregate draw. Next distribute identical reader files independently and collect the two completed sets.

**Authored main-study annotation intake, 2026-12-15.** Archived all 12 submissions privately and verified 600 items per reader. [Independent agreement](docs/reports/m5-authored-main-reliability.md) passed the point gates for Lula. Bolsonaro positive agreement fell below 80%. A private worksheet covers all 115 disagreements. Next record confirmed adjudication before estimating the Lula group contrast and report Bolsonaro by reader under the protocol.

**Authored main-study handoff, 2026-12-15.** Archived both adjudication returns privately and verified all 49 joint Lula decisions. The [main-study report](docs/reports/m5-authored-main-results.md) records a group 0 minus group 3 Lula contrast of −32.0 percentage points among determinate posts. The missing-label bounds and registered sensitivities preserve the direction. Bolsonaro estimates are reader-specific under the reliability rule. The authored study is complete. The amplified criticism comparison remains a separate task.

**Amplified criticism design handoff, 2026-12-15.** Drafted the [secondary amplification design](docs/reports/m5-amplified-criticism-design.md), with distinct-original and repost-event estimands and a proposed fresh amplified reliability sample. Complete the source-frame audit before freezing allocations or drawing items.

**Amplified source audit handoff, 2026-12-15.** Rebuilt both private evidence windows from the relocated corpus and verified the frozen counts. The [source audit](docs/reports/m5-amplified-source-audit.md#findings-and-decision) supports the planned 270-original discovery reliability packet and records unequal prior-use exclusions and concentrated event weights. Next freeze and build the independent reliability packet.

**Amplified reliability packet handoff, 2026-12-15.** Verified the [270-original packet](docs/reports/m5-amplified-reliability-protocol.md#verified-packet-handoff), with 30 originals per cell and three blinded batches of 90. Independent double annotation is next.

**Amplified annotation distribution, 2026-12-17.** Emailed both private ZIPs together to the researcher. The reader kit contains three blinded batches and Portuguese instructions. The coordinator kit includes original batches, protocol, crosswalk, manifest and a submission-validation and review tool verified on synthetic ratings. The [project instructions](AGENTS.md#human-annotation-handoffs) now establish this handoff as the standard for annotation with independent reading and discussion.

**Supervisor figure handoff, 2026-12-18.** Archived [four shareable PNG and PDF figures](docs/figures/m5-supervisor/README.md) for held-out internal reposting, shared originals, authored criticism and directed group flows. The graph reconciles the frozen holdout margins. The amplified reliability task still awaits independent annotations.

**Amplified M19 intake, 2026-12-18.** Archived three private TSVs and reconciled all 540 frozen pairs. The [intake report](docs/reports/m5-amplified-m19-intake.md) records 57 jointly confirmed resolutions, 26 outstanding disagreements and agreement from the original-label columns. Direct comparison with the six original reader files remains pending.

**Amplified reliability handoff, 2026-12-18.** Both consolidated M18 reader exports matched the frozen packet and all 1,080 pre-adjudication labels in M19. The [verified agreement](docs/reports/m5-amplified-m19-intake.md#verification-against-the-original-reader-exports) supports drafting the later-window protocol, with a fresh reliability check before pooling later judgments.

**Later amplified protocol freeze, 2026-12-18.** Refreshed the prior-use inventory after the discovery reliability packet and froze the [600-original design](docs/reports/m5-amplified-later-protocol.md) before drawing IDs or opening evaluation outcomes. The plan combines a 60-original certainty stratum with 540 probability selections and defines separate breadth and volume contrasts, full-frame missingness bounds and a later reliability gate.

**Later amplified packet build started, 2026-12-19.** Rebuilding private coverage from the frozen ledgers and preparing separate reader and coordinator materials. Complete after reproducing the frozen selection, verifying source text and writer attribution, and checking the role-specific archives. [Build record](docs/reports/m5-amplified-later-packet.md)

**Later amplified packet handoff, 2026-12-19.** The rebuilt evidence reproduced the frozen planning totals. Verified the [600-original reader and coordinator ZIPs](docs/reports/m5-amplified-later-packet.md#verified-handoff) and tested the packaged review utility with synthetic ratings. Both readers can now annotate separate copies of the same six blinded batches.

**Later amplified intake and analysis, 2026-12-20.** Verified both private reader exports and all coordinator rows against the frozen packet. The [independent results](docs/reports/m5-amplified-later-results.md) agree in direction on all four contrasts. Both candidates meet the point reliability gate. Complete the pooling review after verifying the written rationales for the 91 jointly confirmed resolutions.

**Later amplified coordinator intake, 2026-12-20.** Verified the [keyed rationales](docs/reports/m5-amplified-later-results.md#coordinator-sheet-verification) against all 145 cases. The export identifies the review fields as `model_A` and `model_B`. Confirm that the two human readers personally approved the 91 resolutions before using them for the pooled estimates.

**Later amplified evaluation handoff, 2026-12-20.** The researcher confirmed that both human readers personally approved the 91 resolutions and used AI to repair the coordinator TSV formatting. Completed the [pooled comparisons](docs/reports/m5-amplified-later-results.md#pooled-results), carrying 54 unresolved cases and 11 indeterminate decisions as unknown. The later-window amplified comparison is complete.

**Cross-window amplified comparison queued, 2026-12-20.** Before proceeding to advisor synthesis or further study work, assess whether the 270-original discovery reliability sample supports the same breadth and repost-volume contrasts as the later evaluation. Complete this task with verified comparable estimates and uncertainty, or a documented feasibility finding and the smallest additional evidence needed. [Roadmap and completion criteria](docs/reports/thesis-direction-synthesis.md#next-m5-task-cross-window-persistence-of-amplified-criticism)

**Cross-window amplified comparison handoff, 2026-12-20.** Reproduced the discovery probability draw and ran the [matched reader-specific comparisons](docs/reports/m5-amplified-cross-window.md). Both candidates show persistent separation in distinct originals. Lula also shows persistent separation by repost volume. The earlier Bolsonaro volume result is less precise, and changes in the gaps remain unresolved. The next task is advisor synthesis across the authored and amplified studies.

**Advisor synthesis handoff, 2026-12-21.** Archived the [M3–M5 synthesis](docs/reports/m5-advisor-synthesis.md) and [supervisor figures](docs/figures/m5-supervisor/README.md) covering structural reposting, authored criticism and amplification across both windows. Additional labeling for first-window Bolsonaro repost volume is deferred. The [decision record](docs/reports/m5-amplified-annotation-follow-up.md) archives the literature and conditions for reconsidering after advisor review.

## M4 · Distinct-item circulation and prior contact

**Objective.** Establish whether the archive can link a prior reply to a quote of the exact item, and measure coverage before interpreting same-item contact and distinct-item circulation across the frozen groups.

**Prior-contact audit completion condition.** Reconcile the discovery join and denominators, verify positive links and near misses independently, and archive aggregate coverage, runtime and a feasibility decision. The next task is to specify, implement and verify the distinct-original overlap comparison.

**Pilot launch, 2026-11-30.** Passed synthetic extraction and match checks and started the [bounded October 16 host audit](docs/reports/m4-contact-coverage.md), with the previous day of reply coverage.

**Coverage checkpoint, 2026-11-30.** The [one-day pilot](docs/reports/m4-contact-coverage.md#one-day-pilot-result-and-full-scan) reconciled 3,212,220 focal reposts in 43.3 seconds. Started the full three-day extraction. Independent source validation remains pending.

**Prior-contact audit handoff, 2026-11-30.** The [verified three-day audit](docs/reports/m4-contact-coverage.md#independent-verification-and-decision) found 14 internal reposts with a documented outside quoter among 6,679,479 eligible internal actions. All 283 blind packet rows agreed with independent source retrieval. Treat the trace as a sparse descriptive finding and advance the companion item-overlap comparison next.

**Item-overlap checkpoint, 2026-12-01.** Measured [6,273 shared originals](docs/reports/m4-item-overlap.md) across the two largest frozen-group repertoires. Validated the simple bipartite switch reference on an exhaustive fixture. Both host pilot traces approached about 79,800 shared items in 41 seconds. Finish the reference diagnostics and archive an interpretation or feasibility limit.

**Overlap diagnostics launch, 2026-12-01.** Started four 64-sweep [discovery reference chains](docs/reports/m4-item-overlap.md#longer-reference-diagnostics) to measure between-chain agreement, Monte Carlo precision and overlap by item audience size. Completion requires reviewing the checked chains and assessing the date or query restrictions before interpreting the reference.

**Overlap diagnostic review, 2026-12-01.** Verified all four 64-sweep chains and [reviewed pooled reference precision and overlap by audience size](docs/reports/m4-item-overlap.md#discovery-reference-diagnostic-review). The pooled reference averaged 79,821 shared originals against 6,273 observed. The 2–9 sharer band accounts for 64% of the gap. Assess a date- or query-restricted reference before closing the discovery validation.

**Date-restricted comparison start, 2026-12-01.** Preserve account activity and item audiences within São Paulo action dates. Complete after reproducing the observed union and checking agreement and precision for the restricted reference, or documenting a feasibility limit.

**Item-overlap discovery handoff, 2026-12-01.** Verified the [date-restricted comparison](docs/reports/m4-item-overlap.md#date-restricted-result-2026-12-01). It averaged 79,737 shared originals against 6,273 observed, retaining over 99.8% of the pooled absolute gap. This completes the planned restricted discovery comparison. Query-specific sensitivity and untouched confirmation remain open.

**Item-overlap evaluation registration, 2026-12-01.** Verified the frozen later-window inputs and reviewed prior M3 use. Registered the [evaluation protocol](docs/reports/m4-item-overlap-evaluation-protocol.md) before calculating the M4 overlap outcome. Registration is complete. The next task is to execute the frozen comparison and archive the diagnostics and interpretation or feasibility limit.

**Evaluation execution start, 2026-12-01.** Run the frozen date and date-by-query comparisons. Complete after reconciling the nine coverage cells and archiving diagnostics and interpretation or a feasibility limit.

**Evaluation launch checkpoint, 2026-12-01.** Reconciled all nine coverage cells, independently verified 5,467 shared originals and launched both registered references. Chain diagnostics remain pending. [Evaluation report](docs/reports/m4-item-overlap-holdout.md)

**M4 holdout handoff, 2026-12-01.** Completed the [later-window comparison and sensitivity](docs/reports/m4-item-overlap-holdout.md#reference-results). The groups shared 5,467 originals against means of 60,170 with date fixed and 59,700 with date and query fixed. All eight chains passed the integrity checks and each comparison passed the registered diagnostics. The M4 circulation task is complete.

**Post-M4 roadmap assessment, 2026-12-01.** Reviewed the language-study plans against M3 and M4 and archived the [readiness assessment and recommended sequence](docs/reports/m5-language-roadmap-assessment.md). The assessment is complete. The next proposed task is the bounded text-coverage and attribution runbook. Text extraction and annotation remain pending.

## M3 · Within-corpus repost pilot

**Objective.** Measure excess internal reposting in frozen account groups and test whether groups improve prediction beyond prior sharer–author ties.

**Completion condition.** Archive a reproducible discovery freeze, validated comparisons, holdout estimates and sensitivity results or a documented feasibility limit.

**Disposition.** Complete. The [second review](docs/reports/m3-holdout-second-review.md) archives the primary and day-only exact tests, all 12 revised sensitivity comparisons, and performance measurements. The pooled sensitivity has a weighted descriptive estimate.

**Specification handoff, 2026-11-26.** Registered [protocol v1](docs/reports/m3-repost-pilot-specification.md) with a discovery-only selection rule, matched post-slot reference, history-aware prediction and interpretation thresholds. The executable manifest and fitted partition are pending implementation and verification.

**Implementation checkpoint, 2026-11-26.** Reconciled 6,764,928 eligible discovery actions, matching M2 coverage in all nine discovery strata. Both optimizers passed the directed fixture, and small synthetic inference and prediction checks passed. The empirical grid, discovery calibration and executable freeze are pending. [Implementation report](docs/reports/m3-discovery-implementation.md) · [Aggregate extract](docs/reports/m3-discovery-extract.json)

**Discovery fitting checkpoint, 2026-11-26.** Rechecked the M2 footer fingerprint and ran discovery-only calibration for context and tie history across 3,570,755 validation actions. Weighted and binary Leiden, fold Leiden, weighted Louvain and Infomap fits are underway. Group calibration and partition-dependent perturbations await the selected grids. [Implementation report](docs/reports/m3-discovery-implementation.md#discovery-fitting-checkpoint)

**Thesis direction handoff, 2026-11-26.** The [integrated synthesis](docs/reports/thesis-direction-synthesis.md) sets out the structural baseline, distinct-item circulation and a priority study of Brazilian Portuguese repertoires. The [M3 protocol](docs/reports/m3-repost-pilot-specification.md) governs the current pilot. The language extension starts with a coverage and attribution audit before independent coding, graph comparisons or prediction with language features.

**Operational checkpoint, 2026-11-26.** Added [large data run guidance](AGENTS.md#large-data-runs) for host-aware performance, resumable execution and completion notifications before the discovery review and manifest freeze.

**Discovery freeze handoff, 2026-11-26.** Verified the [frozen partition, sensitivities and prediction settings](docs/reports/m3-discovery-freeze.json). The [discovery review](docs/reports/m3-discovery-implementation.md#discovery-freeze--2026-11-26) explains the Leiden result and the scale benchmark for exact rejection. The benchmark supports implementing the reference scorer. The holdout gate remains closed pending scoring and simulation checks.

**Reference validation handoff, 2026-11-27.** The [reference validation report](docs/reports/m3-reference-validation.md) records exhaustive fixture checks, a resumable 64-draw corpus benchmark, and 1,000 null and injected-affinity replicates per scenario. The primary scorer and its aggregate evidence are archived. The holdout evaluation entry point and secondary and sensitivity statistics remain pending.

**Holdout preparation checkpoint, 2026-11-27.** Implemented and rehearsed the [margin checks, primary and restricted references, and prediction comparisons](docs/reports/m3-holdout-preparation.md) on discovery data. Group-level inference, weighting and missing-endpoint checks remain in preparation.

**Sensitivity checkpoint, 2026-11-27.** Validated [group tests with Holm correction, equal-sharer and distinct-dyad weighting, raw missing-endpoint bounds and circulation diagnostics](docs/reports/m3-holdout-sensitivities.md) on discovery inputs. Matched-reference endpoint completions and corresponding discovery refits remain open.

**Endpoint completion checkpoint, 2026-11-27.** Verified [four post-level discovery completions](docs/reports/m3-endpoint-completions.md) covering 22,464 previously unresolved actions. Started all four registered refits with per-seed recovery in a detached tmux session. Refit results and matched-reference feasibility remain pending.

**Circulation follow-up handoff, 2026-11-27.** Adopted a [literature-based protocol for prior contact about the same item](docs/reports/repost-intermediaries.md). The [reference query](scripts/repost_prior_contact.sql) passed its synthetic checks. After the M3 baseline, audit the discovery-period quote and reply joins alongside distinct-item circulation. The deliverable is the rate of documented cross-group contact before internal reposts, with its coverage, or the measured reason it cannot be estimated. M3 v1 governs the active endpoint refits and holdout preparation.

**Evaluation freeze handoff, 2026-11-27.** Reviewed the 480 discovery refits, verified 4,770,214 eligible holdout actions and five group-test margins, and froze the [executable evaluation](docs/reports/m3-evaluation-freeze.json). The [advisor report](docs/reports/m3-evaluation-freeze.md) records partition sensitivity and legality checks. No outcome scoring has started.

**Evaluation launch checkpoint, 2026-11-27.** Started the [frozen holdout workflow](docs/reports/m3-evaluation-freeze.md#holdout-launch) in detached tmux after verifying its inputs and implementation. Primary reference and prediction started together. The remaining registered comparisons are queued.

**Operational guidance, 2026-11-28.** Expanded the [large data run guidance](AGENTS.md#large-data-runs) to consider SIMD, GPU offloading and other implementation options during planning for multi-hour jobs. Record measured performance as meaningful batches finish and consult those reports when designing future runs.

**First holdout review, 2026-11-28.** The [advisor report](docs/reports/m3-holdout-first-review.md) records +45.54 percentage points of internal reposting above the registered reference and +0.406 nats per action of predictive gain over the history model. Runtime evidence is archived. The second review awaits the remaining sensitivity results or feasibility dispositions.

**Granularity follow-up, 2026-11-28.** Registered a [finer-grained community comparison](docs/reports/m3-holdout-first-review.md#follow-up-on-finer-grained-communities) for consideration after M3. The two dominant groups accounted for 99.43% of eligible holdout reposts.

**Run disposition, 2026-11-30.** The day-only sensitivity finished. The researcher stopped the pooled reference and cancelled the 11 queued sensitivity stages. The five completed outputs were verified against their saved hashes. The second review can use the completed outputs and record the cancelled comparisons.

**Sampler performance checkpoint, 2026-11-30.** The [initial profile](docs/reports/m3-sampler-performance.md) found substantially cheaper proposals with compact storage and reverse-time traversal. Equal-draw timing and weighted-sampler validation are underway.

**Sampler precision checkpoint, 2026-11-30.** Archived [draw-budget and weighted-proposal diagnostics](docs/reports/m3-sampler-performance.md#precision-and-first-equal-draw-check). The first equal-draw trial favored compact reverse sampling. Cross-stratum timing and weighted tail validation remain in progress.

**Weighted validation checkpoint, 2026-11-30.** On the two hardest completed daily strata, 2,048 weighted proposals per stratum reproduced the [exact reference means and central ranges](docs/reports/m3-sampler-performance.md#weighted-validation-on-completed-daily-references) within the benchmark tolerances. Pooled checks and exact throughput replication remain active.

**Pooled benchmark checkpoint, 2026-11-30.** Independent weighted traversals agreed on the [center and central range of the pooled benchmark](docs/reports/m3-sampler-performance.md#independent-pooled-checks). Validated a conservative weighted-test correction on small fixtures and discovery-derived simulations. The exact timing replication remains in progress, and cancelled stages remain stopped.

**Sampler performance handoff, 2026-11-30.** The [final benchmark](docs/reports/m3-sampler-performance.md#final-benchmark-and-recommendation) measured 85.6% lower wall time at eight workers for equal proposal counts and 88.9% lower wall time in the paired exact-draw trials. A separately validated weighted method provides a feasible pooled alternative. The cancelled production stages remain stopped.

**Revised sensitivity plan, 2026-11-30.** The researcher approved the [addendum](docs/reports/m3-sensitivity-addendum.md), which sets pilot gates, draw budgets, effect-size precision targets and a separate weighted pooled comparison. The original frozen outputs remain preserved.

**Revised sensitivity launch, 2026-11-30.** Started all 12 [addendum cases](docs/reports/m3-sensitivity-addendum.md#launch-and-monitoring) in a detached workflow. The two top-1% exclusions, distinct dyads, and weighted pooling started their pilots first. The remaining cases run as slots free up.

**M3 completion handoff, 2026-11-30.** Verified and archived [all sensitivity outcomes](docs/reports/m3-holdout-second-review.md). The excess ranged from +40.75 to +46.77 percentage points, with the largest reduction after excluding the top 1% of authors. The revised workflow took 15 minutes 53 seconds. The next milestone is distinct-item circulation and the [prior-contact coverage audit](docs/reports/repost-intermediaries.md).

## M2 · Repost feasibility and coverage

**Objective.** Measure which observed Lula- and Bolsonaro-context reposts from 16–21 October 2022 have a verified action date, sharing account and historical original author.

**Completion condition.** Archive the reproducible audit, input description, aggregate coverage by day and query, exclusions and a decision to proceed, narrow or stop. The [M2 report](docs/reports/m2-repost-coverage-audit.md) defines the counts and handoff.

**Inventory handoff, 2026-11-26.** Verified explicit repost types, UTC action timestamps, folder-based provenance and historical join fields. File dates differ from São Paulo action dates. The [inventory and aggregate counts](docs/reports/m2-repost-coverage-audit.md#host-inventory-completed-2026-11-26) document the checks. Distinct action counts and author resolution remain open.

**Audit handoff, 2026-11-26.** Reconciled 11,988,989 distinct verified reposts and identified both accounts for 11,960,224 (99.760%). The [advisor report](docs/reports/m2-repost-coverage-audit.md#what-did-we-learn) and [aggregate output](docs/reports/m2-repost-coverage.json) record losses by day, query, target reuse and sharer activity. Proceed with the within-corpus pilot. Freeze discovery-only choices and recompute missing-endpoint bounds for assigned sharers before interpreting holdout outcomes.

## Research design assessment

**Objective.** Assess what the prior article, M1 and the eight reflexive reviews contribute to a Computer Science thesis on political echo chambers, and identify the most consequential gaps.

**Completion condition.** Archive an advisor assessment that distinguishes evidence in hand from proposed tests, identifies a feasible core contribution and explains how the original questions about language, circulation and trust can develop from it.

**Handoff, 2026-11-26.** The researcher adopted the [assessment](docs/reports/research-seed-assessment.md) and opened [M2](docs/reports/m2-repost-coverage-audit.md). The audit comes first. Its results determine whether to test what frozen account groups add beyond familiar sources. The selected language follow-up compares authored and amplified candidate criticism.

## Incremental reflexive review

**Objective.** Revisit the completed M1 design one research review at a time, recording decisions, evidence limits and implications for the relevant protocols.

**Report 1 completion condition.** Consolidate the conversation and Deep Research output into a single advisor report and reconcile the explanation, expert-review and synthesis documents. The [revised design](docs/reports/reflexive-report-1.md) is ready for later testing. Real packets depend on the [proposed public-data pilot](docs/reports/m1-advisor-synthesis.md#proposed-first-pilot).

**Report 2 completion condition.** Consolidate the conversation and Deep Research PDF into one [advisor report](docs/reports/reflexive-report-2.md) and align the Q3 question, [codebook](docs/reports/m1-political-language-taxonomy.md), [evidence notes](docs/reports/m1-q3-evidence.md), expert protocol and ranked synthesis. The design is registered. Language estimates depend on recoverable text and independent validation.

**Report 3 completion condition.** Register the circulation review as one [advisor report](docs/reports/reflexive-report-3.md) and reconcile the Q1 question, feasibility audit, detection protocol and first pilot. The design is registered. The first empirical dependency is a dated, typed event table with measured target coverage. Distinct-post overlap is the first structural extension.

**Report 4 completion condition.** Register the stance review as one [advisor report](docs/reports/reflexive-report-4.md) and align Q2, the graph benchmark, feasibility record and ranked synthesis. The design is registered. A documented hashtag extract and independent reference labels are the first dependencies. Contextual evaluation additionally requires attributable Portuguese text.

**Report 5 completion condition.** Consolidate both reviews into one [statistical validation protocol](docs/reports/reflexive-report-5.md) and reconcile Q1, the eligible population, reference models and pilot decisions. The design is registered. Action provenance, empirical coverage, sampler validity and network power remain to be established.

**Report 6 completion condition.** Register the [graph-discovery benchmark](docs/reports/reflexive-report-6.md) and align the detection, graph-methods and first-pilot protocols with the discovery-only method choice. The design is registered. Verified event fields, the directed implementation check and empirical stability remain open.

**Report 7 completion condition.** Register the [feasibility review](docs/reports/reflexive-report-7.md) and reconcile the first pilot with the pinned schema evidence, historical-author lookup, event-time requirements and missingness decision. The design is registered. True repost classification, historical endpoint recovery, dating and robustness remain empirical questions.

**Report 8 completion condition.** Consolidate the [conceptual-validity review](docs/reports/reflexive-report-8.md) and reconcile the research questions, detection protocol and advisor synthesis with its terminology and falsifiers. The interpretation rules are registered. Feasibility, structural persistence, political coherence and selective uptake remain unmeasured.

## M1 · Research directions and literature review

**Objective.** Use brainstorming and a focused literature review to identify promising directions for extending the prior hashtag-network study and propose a first pilot.

**Completion condition.** The advisor report assesses all five initial avenues against the literature, data feasibility and validation needs, and records a ranked shortlist with a proposed first pilot.

[Advisor synthesis and first pilot](docs/reports/m1-advisor-synthesis.md) · [Eight-step roadmap and supporting reports](docs/reports/m1-research-directions.md)

## M0 · Repository setup

**Completion condition.** A collaborator can find the project scope, recover the methodological starting point, see what work is active, and tell where future research records and local data belong.

| Outcome | Evidence |
| --- | --- |
| Document the research aims and provide an entry point | [Project overview](README.md) |
| Establish working instructions for tracking, archiving, data handling and reproducibility | [Project instructions](AGENTS.md) and [local file exclusions](.gitignore) |
| Record the relevant methods, limitations and source revision of the earlier study | [Prior-study note](docs/prior-study.md) |

## Work log

| Date | Milestone | Progress |
| --- | --- | --- |
| 2026-11-21 | M0 · Repository setup | Opened the tracker in the empty repository. |
| 2026-11-21 | M0 · Repository setup | Completed the setup outcomes above. The research question, dataset slice, graph design and validation criteria remain open for a later milestone. |
| 2026-11-24 | M0 · Repository setup | Added [advisor reporting guidance](AGENTS.md#research-reports-for-the-advisor) for documenting substantive progress, conclusions and their supporting evidence. |
| 2026-11-24 | M1 · Research directions and literature review | Opened M1 and registered the [roadmap](docs/reports/m1-research-directions.md) with deliverables for each step. |
| 2026-11-24 | M1 · Research directions and literature review | Updated the [roadmap](docs/reports/m1-research-directions.md#scope-and-working-record) for autonomous brainstorming, literature review and analysis. The pilot and formal expert validation are planned for later milestones. |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 1. Recorded the [research questions and literature review protocol](docs/reports/m1-review-protocol.md), including a bilingual trial search log and the evidence to extract from each study. |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 2. Published the [ITED-Br feasibility and prior-code inventory](docs/reports/m1-ited-br-feasibility.md), including coverage limits, the public linkage fields and the missing inputs for reproducing the stance baseline. |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 3. Published the [echo-chamber detection and circulation review](docs/reports/m1-echo-chamber-detection.md) with a held-out validation design, missing-data checks, and a [search and evidence log](docs/reports/m1-q1-evidence.md). |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 4. Published the [graph and label propagation comparison](docs/reports/m1-graph-methods.md) and [Q2 evidence notes](docs/reports/m1-q2-evidence.md), including matched configurations, seed-selection checks and measures of coverage, performance and cost. |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 5. Published the [draft political-language taxonomy](docs/reports/m1-political-language-taxonomy.md) with Portuguese coding examples, verification rules and a group-comparison plan, alongside the [Q3 search and evidence notes](docs/reports/m1-q3-evidence.md). |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 6. Published the [LLM explanation format and evaluation rubric](docs/reports/m1-llm-group-explanations.md) with a fictional Portuguese example, a matched structured baseline and the [Q4 evidence notes](docs/reports/m1-q4-evidence.md). |
| 2026-11-24 | M1 · Research directions and literature review | Completed Step 7. Published the [expert validation protocol](docs/reports/m1-expert-validation.md) and [Q5 evidence notes](docs/reports/m1-q5-evidence.md), including a Portuguese review form, matched case selection, time estimates and a disagreement procedure. |
| 2026-11-25 | M1 · Research directions and literature review | Completed Step 8 and closed M1. Published the [advisor synthesis](docs/reports/m1-advisor-synthesis.md) ranking all five directions and proposing a public-data repost pilot with scope and decision criteria. |
| 2026-11-25 | Reflexive review · Report 1 | Integrated both source reviews into the [three-format comparison and expert evaluation](docs/reports/reflexive-report-1.md). Documented feasibility limits, disagreement handling and criteria for a larger thesis role. |
| 2026-11-25 | Reflexive review · Report 2 | Integrated both reviews into the [Q3 measurement design](docs/reports/reflexive-report-2.md). Recorded the text-coverage decision, independent Portuguese annotation and model benchmark, four authorship/circulation estimands, and outcomes that would narrow a group claim. The public-data structural pilot retains priority. |
| 2026-11-25 | Reflexive review · Report 3 | Integrated [held-out author flow and original-post repertoires](docs/reports/reflexive-report-3.md) into the [first pilot](docs/reports/m1-advisor-synthesis.md#proposed-first-pilot). Recorded endpoint bounds, viral-source sensitivity, audience-defined source groups and the data required for event, stance and interaction-layer comparisons. Empirical outcomes remain open. |
| 2026-11-25 | Reflexive review · Report 4 | Integrated the [stance benchmark and falsification criteria](docs/reports/reflexive-report-4.md) into Q2. Recorded the historical reconstruction limits, six controlled graph configurations, two distinct fractional weighting rules, matched text controls and the evidence needed for independent community interpretation. |
| 2026-11-25 | Reflexive review · Report 5 | Registered the [held-out statistical protocol](docs/reports/reflexive-report-5.md) and revised the [first pilot](docs/reports/m1-advisor-synthesis.md#proposed-first-pilot). Adopted global inference, a day- and collection-conditioned original-post reference, a prior-tie benchmark, missingness and concentration checks, and untouched replication. |
| 2026-11-25 | Reflexive review · Report 6 | Integrated the [comparative graph review](docs/reports/reflexive-report-6.md). Recorded the conditional Leiden primary, Louvain fallback, Infomap comparison, hub and date perturbations, and the evidence needed for role, bipartite and temporal extensions. |
| 2026-11-25 | Reflexive review · Report 7 | Integrated the [measurement-feasibility review](docs/reports/reflexive-report-7.md) and revised the [first pilot](docs/reports/m1-advisor-synthesis.md#proposed-first-pilot). Replaced the fixed join threshold and neighboring-day lookup cap with a global historical lookup, stratified bounds and sensitivity of the held-out excess. Public ITED-Br supports an audit now. A substantive result remains conditional. |
| 2026-11-26 | Reflexive review · Report 8 | Integrated the [conceptual review](docs/reports/reflexive-report-8.md) into [Q1](docs/reports/m1-review-protocol.md#research-questions) and the [first-pilot decisions](docs/reports/m1-advisor-synthesis.md#decision-criteria). A positive structural test supports excess internal sharing over the tested dates. Independent political labels and a documented opportunity comparison govern stronger terminology. The feasibility audit remains the next empirical dependency. |
| 2026-11-26 | Research design assessment | [Assessed the thesis seed](docs/reports/research-seed-assessment.md) against the original brief and prior manuscript. Identified the added contribution relative to same-election work, the missing empirical evidence, and a candidate-specific language comparison worth preserving. |
| 2026-11-26 | M2 · Repost feasibility and coverage | Adopted the assessment and opened the [six-day coverage audit](docs/reports/m2-repost-coverage-audit.md). Defined the first output and the Ubuntu host inventory that begins empirical work once access is available. |
| 2026-11-26 | M2 · Repost feasibility and coverage | Completed the [host inventory](docs/reports/m2-repost-coverage-audit.md#host-inventory-completed-2026-11-26) and verified that the audit needs action dates from the records and a wider partition search. |
| 2026-11-26 | M2 · Repost feasibility and coverage | Completed the [full reconciliation and historical-author audit](docs/reports/m2-repost-coverage-audit.md#full-action-and-historical-author-reconciliation). Verified the host manifest, confirmed raw repost row counts independently, and retained both windows and all three query strata for the next pilot. |
| 2026-11-26 | M3 · Within-corpus repost pilot | Registered the [pilot specification](docs/reports/m3-repost-pilot-specification.md) before opening holdout outcomes. |
| 2026-11-26 | Thesis design | Mapped the [prospective computational pipeline](docs/reports/thesis-computational-pipeline.md) from Parquet reconciliation to community discovery, held-out reference testing, author prediction and conditional political interpretation. The M3 specification governs pilot execution. |
| 2026-11-26 | Thesis design | Recorded the researcher's observation of culturally distinct hashtag clusters and mapped [prospective tests of linguistic repertoires](docs/reports/linguistic-repertoire-hypothesis.md) for community characterization, graph construction and held-out author prediction. |
| 2026-11-26 | Thesis design | Integrated the [research direction and study sequence](docs/reports/thesis-direction-synthesis.md). Defined the roles of the repost baseline, distinct-item circulation, independent language validation and matched tests of linguistic information. |
| 2026-11-27 | Thesis design · Circulation | Registered [which public traces can document contact before reposting](docs/reports/repost-intermediaries.md), the denominator and timing controls, and the independent evidence a transmission-parent benchmark would require. |
