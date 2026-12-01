# Portuguese text coverage across the discovery window

**M5 · Discovery coverage extension · 2026-12-01**

The three-day audit asks whether the attributable text and hashtag coverage observed on October 16 extends to October 17–18. It also measures whether the focal groups differ in recovery and whether reply and quote context is available for a later candidate-directed criticism study. The comparison retains separate denominators for authored posts, writers, amplified originals and repost events. [Pilot results](m5-text-coverage-pilot.md) · [Attribution runbook](m5-text-coverage-pilot-runbook.md)

## Design and execution

Use the same reconciled action and historical source rules as the pilot. Process the complete October 16–18 São Paulo discovery window in one batch. This provides an October 16 regression check and allows one historical source lookup for the window. It also allows direct deduplication of pooled writers and originals across dates. Report daily coverage by candidate query and group. The pooled comparative audience strata use distinct observed sharers and mark originals shared by both focal groups. No October 19–21 actions enter the audit frame.

The pilot measured 147.7 seconds for action reconciliation, 145.2 seconds for text lookup and grouping, and 45.7 seconds for independent verification. The largest measured peak was about 5.6 GiB RSS. The extension still scans the same archive and has more matched IDs to reconcile and group. Use four DuckDB workers and an 8 GiB memory limit with roughly 34 GiB free in private scratch at launch. All stages run sequentially in detached tmux. The frame and evidence checkpoints let the independent verifier and aggregate summaries rerun from saved work. The sample now selects routine and diagnostic cases per date with the pilot's seed and caps.

## Reproduction

Use the M3 Python, DuckDB and PyArrow dependencies. From the repository root on the research host:

```bash
corpus=/data/dados/twitter/corpus
work=/tmp/m5-text-coverage-discovery
mkdir -p -m 700 "$work"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 scripts/m5_text_coverage.py "$corpus" \
  runs/local/m3-discovery/discovery.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy "$work" --end 2022-10-19
python3 scripts/m5_measure_text.py "$corpus" "$work"
python3 scripts/m5_verify_text.py "$corpus" "$work"
```

The tmux socket is `m5-text-coverage` and the session is `discovery`. Each stage writes its log and exit marker under the private work directory. The existing pilot behavior remains the default end date for the frame builder.
