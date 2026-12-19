# Later-window amplified criticism evaluation packets

**M5 · Evaluation packet · 2026-12-19**

Build the 600-original blinded evaluation for the breadth and volume comparisons registered for October 19–21. The packet contains the 60 certainty originals and the 540 probability selections from the nine frozen cells. [Frozen protocol](m5-amplified-later-protocol.md)

## Reproduction and rebuild

The previous evidence checkpoints and temporary dependencies had been cleared. Restore DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1 in private scratch. Rebuild the two evidence windows with the [source audit commands](m5-amplified-source-audit.md#reproduction). Use the relocated corpus `/data/dados/2022/twitter/corpus`. Run the two four-worker builds concurrently with per-process DuckDB limits of 8 GiB. The comparable source-audit rebuild took about eight minutes.

The packet builder verifies the holdout and discovery frame summaries and reproduces the archived planning data, including the refreshed prior-use inventory, source counts, weights, certainty totals and probability-cell sizes. Rebuilt physical hashes are recorded separately from the original hashes. The planning comparison allows rounding tolerance for floating-point sums. Select each certainty and probability ID under the frozen rules and reproduce both draws in a separate implementation. Retrieve and verify the source bodies, writers and displayed contexts before publishing private packets.

From the repository root, use the rebuilt private evidence and the preserved previous reader packets.

```bash
work=/tmp/m5-amplified-audit
packet=data/local/m5-criticism-annotation
python3 scripts/m5_prepare_amplified_later.py /data/dados/2022/twitter/corpus \
  "$work/discovery/channel-evidence.parquet" "$work/later/channel-evidence.parquet" \
  "$packet" "$packet/amplified-later"
```

The frozen draw is deterministic. Opaque keys and batch order are randomly assigned at the first build and preserved in the private crosswalk. Both readers use copies of that verified packet. The coordinator ZIP also contains the validated baseline, private crosswalk, manifest, protocol and standard-library validation and discussion utilities.
