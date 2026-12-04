# Fresh reliability check after the focused annotation review

**M5 · Recheck design · 2026-12-04**

Test whether the two readers can apply targeted clarifications consistently on fresh discovery items. The focused review identified target identification, negative evaluation, and voice or attribution as sources of disagreement. Its coordinator decisions motivate the clarification but provide no reference labels for this recheck. [Focused review](m5-focused-disagreement-review.md) · [Portuguese addendum](m5-codebook-recheck-addendum.md)

Use manual 0.2 plus the fixed Portuguese addendum. Repeat the original two routine sampling frames with the seed `20261204-recheck`. Draw 60 distinct writers per focal group and one qualified authored post per writer. Draw ten qualifying originals per sharing-by-audience cell across nine cells. Exclude all focal IDs from the original calibration, routine and challenge packets and archive copies with the same exact focal-body digest. Compute amplified sharing status and audience before excluding sources. Preserve the inclusion probabilities and verify the two frames through the packet crosswalk. The sample stays within October 16–18 and evaluates fresh items from the same study population. The same writers or related templates may recur across packets.

Use only routine items in the recheck. Both readers use separate copies and annotate both candidates independently. Hide group, engagement and earlier labels. Apply the same four-way agreement and binary positive and negative agreement calculations as the first pilot, with the existing rule of at least 20 positive-support items and positive and negative agreement of at least 0.80 per candidate and frame. Review uncertainty and disagreements before advancing. An amended within-discovery sample gives a fresh measurement check. It provides no independent estimate of the causal effect of changing the instructions and no campaign-wide prevalence estimate.

The original evidence checkpoint had been cleared from temporary storage. Rebuild it with the existing coverage scripts from the frozen discovery ledger and read-only corpus. Compare the rebuilt coverage summaries to the archived tables before drawing the new packet. Keep the workbook, source text and crosswalk private.

## Reproduction

The rebuild uses Python, DuckDB 1.5.6, NumPy 1.26.4 and PyArrow 25.0.1. Use the commands in the [discovery coverage report](m5-text-coverage-discovery.md#reproduction) with a new private scratch directory, stopping after the measurement stage. Compare the rebuilt frame, coverage, attrition, diagnostics and audience tables to the archived results. Then run the packet builder from the repository root.

```bash
packet=data/local/m5-criticism-annotation
python3 scripts/m5_prepare_annotation.py /data/dados/twitter/corpus \
  /tmp/m5-recheck-evidence "$packet/recheck" --prior-packet "$packet"
```

The launch uses four DuckDB threads and an 8 GiB memory limit. The comparable full discovery run took 166 seconds for action reconciliation and 105 seconds for text coverage. The original packet build took 52 seconds. The rebuild and packet checks run in detached tmux on socket `m5-recheck`. Logs and exit markers are in `/tmp/m5-recheck-evidence`.
