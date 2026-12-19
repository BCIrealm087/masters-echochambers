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

## Verified handoff

The rebuild reproduced the frozen planning aggregates. The private evidence file hashes changed and are recorded alongside the previous hashes. Frame and text measurement took 250.2 and 168.4 seconds in discovery, and 245.8 and 167.2 seconds later. The packet build took 47.3 seconds wall time and peaked at about 6.7 GiB RSS. [Aggregate manifest](m5-amplified-later-packet-manifest.json)

The two archives contain the same **six blinded batches of 100 originals**. The independent check reproduced the 60 certainty selections and 540 probability selections, with the specified quota in each cell. All 600 source texts matched audited digests, and writers and source types matched raw records. Retrieval checked 723 requested IDs and the reader packet displays 132 context records. One exact focal-body digest repeats within the sample. Its original IDs remain separate under the protocol and the private crosswalk preserves the digest for agreement diagnostics. The packet shares zero focal IDs with the earlier reader draws.

The reader ZIP contains the two instruction documents, six batches and a Portuguese README. The coordinator ZIP includes its own README, the baseline, protocol, manifest, restricted crosswalk and workflow utility. ZIP integrity, private permissions and reader-file hashes passed validation. A synthetic pair of complete six-batch submissions verified that the packaged utility can score the full evaluation, certainty and probability frames and produce the discussion sheet. No evaluation labels were opened. The next task is independent double annotation.
