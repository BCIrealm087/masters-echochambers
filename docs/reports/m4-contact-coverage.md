# Can ITED-Br link prior replies to quotes of the same original?

**M4 · Distinct-item circulation and prior contact · 2026-11-30**

Can we observe a sharer replying to an account outside their frozen group about the same item before an internal repost? The first task is to measure the coverage and reliability of the exact links. The discovery-only audit has started with one focal day. Its end-to-end extraction and matching passed a synthetic Parquet check before launch. Empirical coverage is pending. [Registered protocol](repost-intermediaries.md)

## Pilot design

The focal population is the frozen M3 ledger for 16 October 2022 by São Paulo action date. The script checks its membership and input hashes against the discovery freeze. The four Lula and Bolsonaro query folders supply replies. The reply search starts at midnight on 15 October to provide up to 24 hours of administrative lookback. Each of the four folders contains daily partitions for 15–17 October. File dates and action dates can differ, so the archive scan selects reply candidates by action-ID clock and verifies agreement with the reconciled stored UTC timestamp. A complete scan covers the specified query frame, which has unknown coverage of all platform activity.

The extractor reconciles action copies, admits unambiguous single-target replies, and searches the archive for historical facts about the exact target. It records quote targets recovered inside and outside the four-folder frame. The strict contact requires an exact quote of the reposted item, three distinct accounts, and strictly ordered publication, quote, reply and repost seconds. The registered SQL joins by focal sharer and exact item before attaching frozen groups. The 1-, 6- and 24-hour summaries retain zero-contact reposts and distinguish unresolved, unassigned, self, within-group and between-group endpoints. Combined reply and quote records receive their own disposition.

A bounded run reads only required columns and puts DuckDB spill in private scratch. The host has 16 logical CPUs and 62 GiB of RAM. The run uses four DuckDB workers and an 8 GiB memory limit. The project filesystem has about 1.3 GiB free and scratch had 34 GiB free at launch. The pilot measures the two archive scans and matching before a wider run. No tweet text, account identifiers or matched sequences are exported.

## Verification and completion condition

A synthetic Parquet fixture verified that one reply to an exact quote produces a cross-group match in all three windows and that a combined action is counted separately. The existing ten-repost fixture also passed the lookback and group-blind matching checks.

The detached session is `discovery-contact-audit` on tmux socket `m4-contact`. The log and exit marker are `runs/local/m4-contact-pilot/pilot.log` and `runs/local/m4-contact-pilot/exit-code`. Successful completion writes `coverage.json` atomically. This task will close after the full discovery window is reconciled, coverage and performance are recorded, and eligible matches and near misses have been independently checked on the host without group labels. Then decide whether to replicate, narrow to an observable subset, or report a feasibility limit. The distinct-item overlap comparison is the companion study.

## One-day pilot result and full scan

The bounded host run completed in **43.3 seconds**. It reconciled to 3,212,220 focal reposts in each window. Among 394,916 strict replies by focal sharers, 13,030 linked to a verified earlier quote with an unambiguous original item and a distinct quoter. The exact target was absent for 25,737 replies, while the most frequent resolved disposition was a target of another type. These are reply-level flow counts before matching to a focal repost.

Among 3,156,947 eligible internal focal reposts, the six-hour query flagged 47 with any qualifying contact, 44 with a classifiable quoter, and nine with a quoter outside the sharer's group. All focal and contact-classification totals reconcile. This preliminary count comes from dates used for discovery and is pending independent source validation. A small count describes the observable trace in the collection frame, which can miss interactions and exposures. [Pilot aggregates](m4-contact-pilot.json)

The same extractor launched on the full 16–18 October discovery window in detached session `contact-coverage-full` on socket `m4-contact-full`. Check `runs/local/m4-contact-full/run.log` and `exit-code` for progress. The full run still excludes 19–21 October outcomes. It supplies the first three-day linkage flows. The independent check, common-support controls and any wider reply-frame comparison are still pending.
