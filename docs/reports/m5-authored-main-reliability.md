# Independent agreement in the authored criticism main study

**M5 · Main-study annotation intake · 2026-12-15**

The independent ratings for October 19–21 pass the registered numerical reliability criteria for Lula. For Bolsonaro, positive agreement fell below 80%. Under the frozen protocol, Bolsonaro group estimates should be reported by reader with that limitation. The main Lula contrast awaits adjudication. [Frozen protocol](m5-authored-criticism-main-protocol.md)

## Intake and measurement

All 12 submitted TSVs were archived byte for byte in private storage. Each reader supplied six batches of 100, with 600 distinct items and 1,200 recognized candidate labels. Every item key, focal body and context field matched the frozen packet. The enum fields passed validation. Each own-criticism label had an evidence entry and each indeterminate label had an uncertainty entry. These checks establish field completion. Neither reader supplied measured times.

Calculate exact four-way agreement and nominal Krippendorff alpha from the independent labels. Binary agreement uses pairs where both readers gave determinate labels. Positive support includes any post either reader called criticism. The 95% positive-agreement intervals use 2,000 bootstrap resamples clustered by exact body digest, reusing the pilot scorer. [Aggregate scores](m5-authored-main-agreement.json)

| Candidate | Items | Four-way exact | Alpha | Positive support | Definite pairs | Positive agreement (95% interval) | Negative agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lula | 600 | 91.8% | 0.872 | 125 | 574 | 89.4% (84.4–93.6%) | 97.7% |
| Bolsonaro | 600 | 89.0% | 0.824 | 112 | 576 | 75.7% (67.6–83.2%) | 95.8% |

For Bolsonaro, 34 cases moved from present target without own criticism in A's ratings to own criticism in B's ratings. Seven went in the opposite direction. Positive agreement was 65.1% in standalone posts, 82.8% in replies and 66.7% in simple quote comments. These channel results are descriptive and cannot establish why the readers disagreed. The pooled Bolsonaro point estimate remains below the registered criterion.

## Adjudication handoff

The private worksheet contains 115 disagreements, 49 for Lula and 66 for Bolsonaro, with both original labels and their supplied evidence. Record any agreed decision and its rationale under the frozen rules, and document confirmation by both readers. Leave unconfirmed cases unknown in the primary comparison. The independent agreement estimates remain the reliability record. Group differences have yet to be estimated.

The [batch scorer](../../scripts/m5_score_authored_batches.py) takes the private packet directory and a fresh private worksheet destination. Its standard output is the aggregate JSON.
