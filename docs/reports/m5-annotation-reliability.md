# Reliability of the independent criticism annotation pilot

**M5 · Independent annotation · 2026-12-03**

Can the two readers consistently identify criticism of Lula and Bolsonaro using codebook 0.2? The 120 authored posts cleared the prespecified numerical gate for both candidates. The 90 reposted originals fell below the positive-agreement threshold for both. The authored channel is the priority for disagreement review and a larger design. The amplified channel needs diagnosis and fresh testing before advancing. [Codebook](m5-codebook-critica.md) · [Registered pilot](m5-criticism-annotation-pilot.md)

## Intake and analysis

Reader B’s corrected export restored all 246 item keys and passed the column, source-text and label checks. Reader A’s original and both versions of B’s submission remain in private storage. The analysis uses A’s original and B’s corrected export. Matching the keys and focal and contextual text verifies the export structure. The earlier malformed file limits verification of which judgments, if any, changed during correction. Neither scored file supplied measured times.

The unit is the focal item by candidate. Analyze 120 authored posts, 90 distinct amplified originals and 36 challenge cases separately. Report exact agreement and nominal Krippendorff alpha on all four labels. Binary positive and negative agreement use pairs where both readers gave determinate labels. The positive-support count includes any routine item either reader called criticism. Approximate percentile intervals use 2,000 resamples of focal items clustered by the packet’s near-duplicate flags. These intervals describe the pilot’s precision. The routine sample and challenge cases provide no between-group prevalence estimates.

| Frame | Candidate | Four-way exact | Alpha | Criticism by either reader | Definite pairs | Positive agreement (95% interval) | Negative agreement |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored (120) | Lula | 80.0% | 0.717 | 43 | 107 | 0.866 (0.769–0.944) | 0.939 |
| Authored (120) | Bolsonaro | 87.5% | 0.814 | 35 | 115 | 0.847 (0.738–0.933) | 0.947 |
| Amplified (90) | Lula | 85.6% | 0.780 | 21 | 85 | 0.733 (0.519–0.889) | 0.943 |
| Amplified (90) | Bolsonaro | 84.4% | 0.764 | 30 | 86 | 0.776 (0.625–0.889) | 0.911 |

Full confusion matrices, intervals and indeterminate counts are archived with the aggregate results. Among the 36 challenge cases, exact agreement was 100.0% for Lula and 83.3% for Bolsonaro. That set was deliberately selected for diagnosis. [Aggregate results](m5-annotation-agreement.json)

## Disagreement review and decision

- **Authored posts.** Both candidates passed the point thresholds of 20 positive cases and 0.80 positive and negative agreement. The positive-agreement intervals still include values below 0.80. Lula replies had 75.4% exact agreement and 0.644 alpha, compared with 87.2% and 0.818 in standalone posts. The two candidates had only four and three positive cases among simple quotes. Review replies, simple quotes and disputed criticism spans before confirming a main-study protocol.
- **Amplified originals.** Positive agreement fell short despite high agreement on negatives. For Bolsonaro, 10 disagreements had A report a present target without own criticism and B report own criticism, with zero in the reverse direction. For Lula, eight determinate cases received criticism from B and either absent or present without criticism from A, with none in the reverse direction. These asymmetries locate the review. The aggregate labels alone cannot identify why readers disagreed or whose interpretation is better.
- **Next action.** Review the original evidence spans on disagreement cases with the two readers and document whether the differences arise from target identification, evaluation, attribution or insufficient context. Preserve the independent labels when adjudicating. Use fresh items if the instructions change. Keep claims about prevalence and automated labeling outside this reliability decision.

Reproduce with the [scoring script](../../scripts/m5_score_annotation.py) using the private packet directory, A’s original TSV, B’s corrected TSV and an aggregate JSON output path, in that order.
