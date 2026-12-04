# Private packet handoff for the authored criticism main study

**M5 · Evaluation packet · 2026-12-04**

Build the blinded, independently double-coded packet under the [frozen authored-criticism protocol](m5-authored-criticism-main-protocol.md). The build verifies the pinned inputs, reproduces the writer and post selection with a second hash implementation, and checks the raw bodies and displayed contexts before releasing a packet for readers. The exact-digest and normalized-template checks define the duplicate restriction before the draw. The context and duplicate restriction counts and per-writer eligible post counts stay attached to the private crosswalk for the prespecified sensitivity analyses.

## Reproduction

Use DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1 with the verified private coverage checkpoints. From the repository root:

```bash
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
packet=data/local/m5-criticism-annotation
python3 scripts/m5_prepare_authored_main.py /data/dados/twitter/corpus \
  /tmp/m5-later-coverage/channel-evidence.parquet \
  /tmp/m5-recheck-evidence/channel-evidence.parquet "$packet" "$packet/authored-main"
```

A fresh destination is required. The frozen sample is deterministic. Reader keys and the resulting batch ordering are random at first construction and recorded in the private crosswalk. Use the existing verified packet for distribution so both readers receive the same keys and batch order.

## Verified handoff

The packet contains **600 distinct posts from 600 distinct writers**, 300 writers per group, in six batches of 100. The draw includes 163 standalone posts, 360 replies and 77 simple quote comments. Raw retrieval checked 1,003 focal or requested context IDs. All 600 focal bodies matched their audited digests, and the independently recovered writers, post types and displayed contexts passed the packet checks. A second implementation reproduced both stages of selection. The final build took 48.5 seconds wall time and peaked at about 1.0 GiB RSS. [Aggregate, hash and allocation manifest](m5-authored-main-packet-manifest.json)

The context sensitivity retains 283 and 291 drawn posts in the two groups. The duplicate sensitivity retains 294 and 299. Six exact body-digest clusters recur within the draw. The packet preserves the chosen posts and flags those clusters in the private crosswalk. The reader files have blank response columns and omit group assignments, query information and sampling weights.

The private reader ZIP under `data/local/m5-criticism-annotation/authored-main/` contains the six batches, manual 0.2, the addendum and Portuguese instructions. Each volunteer should receive a separate copy of the same six batches and work independently. The private crosswalk stays with the coordinator. The design, build and handoff archive contain no evaluation outcomes. Return the two sets of independently completed batches for validation before opening the agreement and adjudication stages.
