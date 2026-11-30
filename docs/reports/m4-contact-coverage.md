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

## Three-day linkage flow

The full discovery scan included **6,800,676** focal reposts. Its 6,764,928 resolved non-self actions reconcile to the M3 graph population. Of these, 6,679,479 were within a frozen group and 85,449 were between groups. Another 22,464 had an unresolved endpoint, and 13,284 were verified self-reposts. Administrative lookback was available for all known internal actions in the three configured windows because the search began one day before the focal period.

| Linkage step | Count |
| --- | ---: |
| Strict direct replies from focal sharers in the search frame | 847,234 |
| Exact reply target absent from the scanned archive | 56,134 |
| Exact reply target resolves to another action type | 758,017 |
| Verified reply to a quote with a recoverable item ID and valid ordering | 28,528 |
| Of the verified quote contacts, recovered only outside the four focal folders | 156 |

The last row measures the extra historical quote lookup after the reply is already observed. It does not estimate how many additional replies a broader search frame would recover. The query also found 23,196 combined quote-and-reply actions in the reply search window. The strict matcher excludes those multi-target records.

| Window | Internal focal reposts D | Any qualifying contact | Classifiable contact K | Outside contact X |
| --- | ---: | ---: | ---: | ---: |
| 1 hour | 6,679,479 | 73 | 62 | 10 |
| 6 hours | 6,679,479 | 99 | 85 | 14 |
| 24 hours | 6,679,479 | 117 | 103 | 17 |

The six-hour X/D is about **2.10 detected traces per million internal reposts**. Among the 85 events with classifiable contact, 14 (16.5%) included an outside quoter. The second denominator selects an unusually observable subset. Within D, 6,679,380 had no observed strict contact, 14 had only unassigned contacts, 71 had a known inside contact and no known outside contact, and 14 had a known outside contact and no known inside contact. One event with classifiable contact also had an unassigned contact. For the 85,449 between-group focal reposts, seven had any six-hour contact, six had classifiable contact, and three had contact outside the sharer's group. These sparse counts support a descriptive comparison only.

## Independent verification and decision

The group-blind candidate packet contained all **111 six-hour matched chains** spanning **106 distinct reposts**, plus **172 near misses**. The near misses cover absent or non-quote targets, combined actions, tied clocks, replies after reposting, lags beyond six hours and quotes by the original author. The [independent verifier](../../scripts/m4_contact_verify.py) re-read 827 exact IDs from 4,050 tweet Parquet files via PyArrow, verified exact links and actor roles, and matched the expected disposition for all 283 packet rows. All 111 positive chains also had a verified stored clock for the original post. This checks the positive joins and selected rejection cases. It gives no recall estimate for missing platform activity or for unexamined types of archive errors.

Reattaching the frozen group assignments after verification recovered exactly **14 qualifying internal reposts with an outside quoter**, spanning **14 sharers, eight originals and nine quoters**. They occurred on all three discovery days. This establishes that internal reposting and documented same-item contact across the boundary sometimes coexist. It gives no basis for treating the quoter as the source of the repost or for treating sparse traces as evidence of isolation.

The footer fingerprint matched the archived corpus across 13,710 Parquet files. Full DuckDB extraction and matching took **49.5 seconds**. Building the verification packet took **44.5 seconds**, and independent ID and record retrieval brought total verification time to **49.3 seconds**. PyArrow examined ID columns first and used row-group statistics where available, then read the required fields only in matching row groups. The first verification attempt encountered null-type ID columns. The retry handled those files and checkpointed the selected packet in private scratch. Only aggregate evidence is archived. [Full coverage, verification and runtime record](m4-contact-coverage-results.json)

**Disposition.** Close the coverage audit with a narrow descriptive finding. The verified trace is too sparse to support fine-grained group contrasts or a retrieval benchmark in this discovery slice. A broader reply frame, prior-versus-later controls and independent political coding would require separately scoped work if this question becomes a priority. The next task is the distinct-original overlap comparison. It can use the frozen discovery ledger and does not depend on observing replies or quote chains.
