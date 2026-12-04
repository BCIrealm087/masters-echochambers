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

## Verified packet handoff

The rebuilt action frame and all archived text coverage, attrition, diagnostics and audience tables matched. Frame reconciliation took 222.4 seconds and peaked at 7.9 GiB RSS. Text measurement took 158.0 seconds and peaked at 8.4 GiB RSS. Packet preparation took 29.7 seconds and peaked at 1.1 GiB RSS. The stages ran sequentially. The cause of the difference from the earlier run times was not measured.

The new packet contains **210 focal items**, 120 authored posts and 90 amplified originals. It fills all planned allocations. The draw excluded all 270 prior focal IDs. The normalized displayed bodies had no exact match to the original reader packets. One candidate near-duplicate pair within the new packet is flagged privately for the agreement analysis. The focal-body and context checks ran through the packet builder. The [aggregate manifest](m5-annotation-recheck-manifest.json) records the inputs, fixed instructions and realized sample counts.

The private reader ZIP contains the manual, the addendum, instructions and the worksheet. Each reader receives a separate copy to complete independently. The crosswalk and original worksheets stay in private coordinator storage. Independent responses are required before any new reliability estimate.

## Returned submissions and provisional results

Both original attachments were stored privately. A's export matched all 210 items and gave 420 recognized labels. B's export contained all 210 item keys, with extra fields on 171 rows and a changed focal text on one amplified item. The independent comparison excludes that item for both candidates. For each of the remaining 209 rows, every admissible alignment that removed only empty fields and restored valid target and rating positions yielded a single candidate-label pair. The provisional calculation uses those pairs and leaves the free-text annotation fields unverified. B's original TSV and A's submission were preserved byte for byte. [Label recovery and scoring script](../../scripts/m5_score_malformed_recheck.py)

| Frame | Candidate | Items | Criticism by either reader | Four-way exact | Alpha | Positive agreement (95% interval) | Negative agreement |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored | Lula | 120 | 40 | 85.0% | 0.785 | 90.1% (80.8–96.6%) | 95.4% |
| Authored | Bolsonaro | 120 | 43 | 85.0% | 0.783 | 90.4% (82.5–97.0%) | 95.3% |
| Amplified | Lula | 89 | 23 | 85.4% | 0.786 | 83.3% (66.7–94.7%) | 95.2% |
| Amplified | Bolsonaro | 89 | 29 | 88.8% | 0.832 | 87.0% (75.0–95.7%) | 95.2% |

All four comparisons provisionally pass the point criteria. The amplified positive-agreement intervals extend below 80% for both candidates. The fresh packet differs from the first pilot, so the comparison provides a new check of agreement under the clarified rules. The effect of the clarification itself remains unestimated. Require a corrected export from B with the original focal text and the judgment independently confirmed for that item. Review the verified evidence fields before closing the recheck and deciding the main-study scope. [Provisional aggregate results](m5-annotation-recheck-provisional.json)

## Final recheck after corrected export

B's corrected TSV matched the original packet exactly on the header, all 210 item keys and every focal and context field. Both readers supplied two recognized labels per item. All own-criticism labels had an evidence entry, and all indeterminate labels had an uncertainty entry. These checks establish field completion. They leave the quality of the corresponding passages to substantive review. B's corrected ratings matched the recovered ratings on all 209 previously usable items. The remaining amplified item is included as submitted in the corrected export. Both versions of B's file and A's original remain private. Neither reader supplied measured times.

| Frame | Candidate | Items | Criticism by either reader | Four-way exact | Alpha | Positive agreement (95% interval) | Negative agreement |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored | Lula | 120 | 40 | 85.0% | 0.785 | 90.1% (80.8–96.6%) | 95.4% |
| Authored | Bolsonaro | 120 | 43 | 85.0% | 0.783 | 90.4% (82.5–97.0%) | 95.3% |
| Amplified | Lula | 90 | 24 | 85.6% | 0.789 | 84.2% (70.6–95.2%) | 95.2% |
| Amplified | Bolsonaro | 90 | 29 | 88.9% | 0.834 | 87.0% (74.4–96.2%) | 95.3% |

All four comparisons pass the prespecified point gates. The authored positive-agreement intervals also stay above 0.80. The amplified estimates have wider intervals that extend below the threshold. Advance authored criticism for both candidates to primary main-study design. Carry amplified criticism as a secondary measurement candidate with a larger reliability sample and explicit source-weight and missingness checks before strong circulation claims. Individual authored subtypes remain sparse, especially simple quotes, so report subtype uncertainty. These results assess reliability within the discovery frame. The next design must specify the analysis population, sampling and an outcome-blind evaluation window.

The [final aggregate results](m5-annotation-recheck-final.json) supersede the provisional estimates. Reproduce them with [the strict scoring script](../../scripts/m5_score_annotation.py), passing the private recheck packet directory, A's original TSV, B's corrected TSV and an aggregate JSON destination in that order.
