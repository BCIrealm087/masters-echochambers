# Source coverage audit for amplified criticism

**M5 · Outcome-blind frame audit · 2026-12-15**

Check whether the frozen repost frames support a fresh source-level reliability sample and a later comparison of criticism across originals and repost events. The audit counts source recoverability, prior packet overlap and event concentration. It opens no criticism labels. [Study design](m5-amplified-criticism-design.md)

## Frame and execution

Use the October 16–18 and October 19–21 São Paulo action windows. Apply the frozen M3 native repost eligibility rules, then form the union of original IDs with at least one eligible event from group 0 or 3. Compute each original's shared or exclusive status from the two focal groups and its audience band from all assigned sharers before screening text. Count eligible repost events, preserving each group's contribution. An original qualifies for source coding if it has an attributable available body on at least one eligible focal event. Event coverage uses the verified disposition of each individual event.

Temporary evidence from the earlier coverage runs had been cleared. The first rebuild stopped because the former corpus path was absent. The host's 2022 corpus is now under `/data/dados/2022/twitter/corpus`. Rebuild both windows from that path with the pinned M3 inputs and compare their frames and coverage tables against the prior audits before use. The rebuild uses DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1. Run the two four-worker windows concurrently on the 16-CPU host, with an 8 GiB DuckDB memory limit per process and 36 GiB of scratch free at launch. Prior rebuild timings establish a scale of minutes. Concurrent scans of the same storage may take longer.

The prior-use screen inventories the calibration, first independent, recheck and authored main-study reader packets. It joins the opaque packet keys to their private source IDs and checks exact focal IDs, linked displayed context IDs, raw focal-body hashes and normalized displayed focal or context bodies. Normalization folds case and whitespace and masks URLs and handles. It flags exact matches under that rule. Paraphrases and semantic similarity remain outside this screen. The fresh frame excludes available sources with any flag. This restriction is deliberately conservative and its impact is recorded in both original and event units.

Measure event weight at the largest original, top five, top 25 and top 1%, plus the equivalent number of equally weighted originals, `(sum of weights)^2 / sum of squared weights`. Report those quantities for the full, available, fresh and unavailable frames. They are properties of the frame's weights. The actual sample precision also depends on sampling probabilities, coding reliability and the outcome.
