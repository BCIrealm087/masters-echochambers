# October 16 Portuguese text coverage pilot

**M5 · Coverage and attribution · 2026-12-01**

The pilot measures whether original posts, replies, quote comments and native repost sources have recoverable text, attributable writers and usable hashtag records. Use the October 16 São Paulo discovery day and preserve the distinction between what people wrote and what they shared. [Runbook](m5-text-coverage-pilot-runbook.md)

## Implementation and checks

The [frame builder](../../scripts/m5_text_coverage.py) reuses M2 for action-date, copy, query and historical-author reconciliation. It compares the complete October 16 repost slice row for row with the frozen discovery ledger, including unresolved and self-repost cases. The first run compared the graph-eligible subset with the complete ledger and stopped. The corrected comparison verifies both populations separately. The [measurement script](../../scripts/m5_measure_text.py) uses historical exact-ID joins, counts divergent bodies and reports separate text, writer, hashtag and context states. For simple replies and quotes it looks up context separately from the action body. For combined records it retains the action writer and leaves the reference roles unresolved. A text ending in an ellipsis is flagged as possible truncation. Its meaning remains a separate judgment.

An aggregate entity profile in the October 17 Lula folder partition found single values with count one, comma-separated values at counts two through 26, and null values with count zero. This informed the provisional parser, which records malformed or inconsistent copies separately. The [verification script](../../scripts/m5_verify_text.py) draws a private deterministic packet and independently retrieves raw rows with PyArrow. The SQL text path passed a synthetic single-source check before the empirical run.

## Reproduction

Use four DuckDB workers, an 8 GiB memory limit and private scratch on the host. The frozen M3 inputs and original corpus are read in place. The first frame attempt took 116 seconds and peaked at about 5.2 GiB RSS. The launch reused M2 benchmarks and limits, with text and independent lookup timed separately. The work directory is `/tmp/m5-text-coverage-oct16` and the tmux socket and session are `m5-text-coverage` and `oct16-pilot`.

```bash
corpus=/data/dados/twitter/corpus
work=/tmp/m5-text-coverage-oct16
mkdir -p -m 700 "$work"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 scripts/m5_text_coverage.py "$corpus" \
  runs/local/m3-discovery/discovery.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy "$work"
python3 scripts/m5_measure_text.py "$corpus" "$work"
python3 scripts/m5_verify_text.py "$corpus" "$work"
```
