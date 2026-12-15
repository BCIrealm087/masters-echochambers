# Source coverage audit for amplified criticism

**M5 · Outcome-blind frame audit · 2026-12-15**

Check whether the frozen repost frames support a fresh source-level reliability sample and a later comparison of criticism across originals and repost events. The audit counts source recoverability, prior packet overlap and event concentration. It opens no criticism labels. [Study design](m5-amplified-criticism-design.md)

## Frame and execution

Use the October 16–18 and October 19–21 São Paulo action windows. Apply the frozen M3 native repost eligibility rules, then form the union of original IDs with at least one eligible event from group 0 or 3. Compute each original's shared or exclusive status from the two focal groups and its audience band from all assigned sharers before screening text. Count eligible repost events, preserving each group's contribution. An original qualifies for source coding if it has an attributable available body on at least one eligible focal event. Event coverage uses the verified disposition of each individual event.

Temporary evidence from the earlier coverage runs had been cleared. The first rebuild stopped because the former corpus path was absent. The host's 2022 corpus is now under `/data/dados/2022/twitter/corpus`. Rebuild both windows from that path with the pinned M3 inputs and compare their frames and coverage tables against the prior audits before use. The rebuild uses DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1. Run the two four-worker windows concurrently on the 16-CPU host, with an 8 GiB DuckDB memory limit per process and 36 GiB of scratch free at launch. Prior rebuild timings establish a scale of minutes. Concurrent scans of the same storage may take longer.

The prior-use screen inventories the calibration, first independent, recheck and authored main-study reader packets. It joins the opaque packet keys to their private source IDs and checks exact focal IDs, linked displayed context IDs, raw focal-body hashes and normalized displayed focal or context bodies. Normalization folds case and whitespace and masks URLs and handles. It flags exact matches under that rule. Paraphrases and semantic similarity remain outside this screen. The fresh frame excludes available sources with any flag. This restriction is deliberately conservative and its impact is recorded in both original and event units.

Measure event weight at the largest original, top five, top 25 and top 1%, plus the equivalent number of equally weighted originals, `(sum of weights)^2 / sum of squared weights`. Report those quantities for the full, available, fresh and unavailable frames. They are properties of the frame's weights. The actual sample precision also depends on sampling probabilities, coding reliability and the outcome.

## Reproduction

Use the [discovery](m5-text-coverage-discovery.md#reproduction) and [later-window](m5-later-window-coverage.md#verification-and-runtime) frame and measurement commands with the relocated corpus path. Place the private outputs in separate `discovery` and `later` subdirectories. The aggregate builder reconciles both archived frame summaries and the discovery text coverage. The later writer and overlap summaries are reproduced separately with `m5_audit_later_writers.py` and compared with the archived audit. Then run:

```bash
work=/tmp/m5-amplified-audit
python3 scripts/m5_audit_amplified_sources.py \
  "$work/discovery/channel-evidence.parquet" "$work/later/channel-evidence.parquet" \
  data/local/m5-criticism-annotation "$work/source-summary.json"
```

The evidence rebuild and aggregation logs are in the private scratch directory. The aggregate output contains no source text or individual labels.

## Findings and decision

All **nine discovery reliability cells** can supply the proposed 30 fresh originals per cell. The smallest contains 1,725 qualifying, previously unshown originals after the overlap screen. The later frame also has support in every cell, with at least 1,283 per cell. It supports a probability sample, with separate accounting for the coverage losses induced by the freshness screen.

| Window and group | Focal originals | Available originals | Fresh originals | Repost events with qualifying source | Repost events retained in fresh frame |
| --- | ---: | ---: | ---: | ---: | ---: |
| Discovery, group 0 | 144,274 | 142,874 | 141,704 | 99.55% | 94.66% |
| Discovery, group 3 | 66,831 | 65,861 | 65,503 | 97.66% | 91.40% |
| Later, group 0 | 104,200 | 103,436 | 93,263 | 98.85% | 90.73% |
| Later, group 3 | 59,285 | 58,538 | 57,730 | 98.74% | 92.34% |

**Prior-use exclusions matter unevenly.** The inventory covered 1,080 focal IDs and linked 568 displayed context IDs. In the later window, 10,820 available originals matched a displayed template after whitespace, case, URL and handle normalization. The screen excluded about 9.8% of group 0's available originals versus about 1.4% of group 3's. Matches under the normalization can include recurring short texts. They do not by themselves identify the same source or prove that exposure influenced a judgment. Report the fresh frame as a restricted population, retaining the weights of excluded sources for full-frame bounds.

**Most repost events point to a small share of originals.** In the later window, the top 1% of originals drew 64.0% of group 0 events and 65.2% of group 3 events. The unequal event weights correspond to about 1,117 and 808 equally weighted originals in the two groups' full source frames. The five largest contributors to unavailable event weight account for 65.0% and 58.9% of unavailable events, respectively. The source audit therefore supports a separate, predeclared high-weight stratum for the later event-weighted comparison and explicit missing-weight bounds. The balanced discovery reliability sample serves a different purpose and can proceed with its nine cells intact. [Aggregate coverage, overlap and concentration](m5-amplified-source-audit.json)

## Verification and cost

The relocated corpus footer fingerprint matched the M2 archive. The rebuilt complete native repost frames matched 6,800,676 discovery and 5,188,313 later records, with 6,764,928 and 4,770,214 graph-eligible actions, respectively. The rebuilt discovery coverage tables and later writer-audit JSON matched their archived aggregates. Source totals also matched M4's focal unions and intersections, with 204,832 distinct originals and 6,273 shared in discovery and 158,018 distinct and 5,467 shared later.

Frame reconciliation took 279.7 seconds in discovery and 275.5 seconds later. Text measurement took 192.8 and 191.7 seconds, respectively. Peak RSS per text process was about 8.6 and 7.8 GiB. The two runs shared storage, and the cause of the difference from earlier timings was not isolated. The aggregate source audit took 8.4 seconds and peaked at about 6.5 GiB RSS. The results are coverage and provenance checks. Fresh items were not drawn and no criticism labels were opened.
