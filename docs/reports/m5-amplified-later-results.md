# Criticism in the originals amplified by groups 0 and 3

**M5 · Later-window evaluation · 2026-12-20**

Across recorded native reposts on October 19–21, 2022 (São Paulo time), both readers found that criticism of Lula appeared in a larger share of group 3’s reposted originals and events. Both found the reverse for criticism of Bolsonaro. The direction survives removal of the 60 highest-volume sampled sources. The size of the Bolsonaro event contrast is more sensitive to whose labels are used. These comparisons describe the criticism expressed or adopted by the original writers whose posts each group amplified. [Frozen protocol](m5-amplified-later-protocol.md) · [Aggregate estimates and diagnostics](m5-amplified-later-results.json)

## Intake and reliability

The emails carried the opposite attachments from their subject lines. Intake used the file contents to identify the two independent returns and three coordinator exports. Both consolidated reader files have all 600 frozen keys and matching focal and context fields, and all 2,400 reader labels match the original columns in the coordinator file. The independent exports omit annotation times. Both readers supplied a criticism-evidence field for every positive label and an uncertainty field for every indeterminate label.

| Candidate | Four-way agreement | Nominal alpha | Positive support¹ | Positive agreement (95% sensitivity interval) | Negative agreement | Confirmed / unresolved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lula | 90.17% | 0.848 | 131 | 81.98% (76.33%–87.23%) | 95.78% | 37 / 22 |
| Bolsonaro | 85.67% | 0.782 | 161 | 80.74% (75.21%–85.42%) | 94.26% | 54 / 32 |

¹ Originals marked positive by either reader among determinate pairs. Lula has 585 determinate pairs and Bolsonaro 588. The positive-agreement sensitivity uses 2,000 bootstrap draws over 599 exact-body clusters. The point estimates meet the registered gate for both candidates, with both positive-agreement intervals extending below 0.80. Among the 60 certainty originals, positive agreement was 77.8% for Lula and 84.8% for Bolsonaro.

The case index accounts for all 145 disagreements and the outstanding file matches its 54 unresolved rows. The 91 resolved rows have both recorded confirmations. The first coordinator exports omitted the written rationales. A subsequent sheet supplied them and raised a question about the source of the recorded confirmations. Inverse-probability estimates put about 18.4% of group 3’s fresh repost volume in items with any Lula label disagreement. For Bolsonaro the corresponding figures are 12.2% in group 0 and 15.1% in group 3. These include differences among nonpositive categories. The estimates below use each reader's original labels.

## Group comparisons

Estimates use inverse inclusion probabilities and give one unit per group original for breadth or one unit per qualifying repost for volume. Group percentages are among determinate labels. All contrasts and bounds in the last three columns are group 0 minus group 3, in percentage points. The 98.75% intervals cover sampling uncertainty for each reader’s four registered contrasts. The full-frame bounds assign unknown labels and out-of-frame material to both extremes. The linked aggregate output gives fresh-frame bounds, endpoint intervals, effective sample sizes and the separate results outside the certainty stratum.

| Candidate | Reader | Measure | Group 0 | Group 3 | Contrast (98.75% interval) | Fresh-frame bounds | Full-frame bounds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lula | A | Breadth | 1.7% | 40.7% | -39.0 (-49.7 to -28.4) | -40.5 to -37.9 | -42.3 to -26.4 |
| Lula | A | Volume | 0.5% | 31.6% | -31.2 (-42.5 to -19.8) | -32.6 to -30.4 | -38.0 to -18.7 |
| Lula | B | Breadth | 1.3% | 42.4% | -41.1 (-51.7 to -30.6) | -41.9 to -40.6 | -43.6 to -29.0 |
| Lula | B | Volume | 2.3% | 31.2% | -28.9 (-39.8 to -17.9) | -29.0 to -28.8 | -34.6 to -17.2 |
| Bolsonaro | A | Breadth | 44.0% | 4.8% | 39.2 (27.8 to 50.6) | 36.5 to 39.7 | 29.4 to 45.7 |
| Bolsonaro | A | Volume | 37.9% | 0.6% | 37.3 (26.7 to 47.8) | 35.1 to 38.0 | 23.9 to 43.8 |
| Bolsonaro | B | Breadth | 46.2% | 8.0% | 38.2 (26.3 to 50.1) | 38.1 to 38.2 | 30.7 to 44.1 |
| Bolsonaro | B | Volume | 34.1% | 8.4% | 25.8 (13.2 to 38.4) | 25.4 to 25.8 | 15.0 to 32.6 |

Every determinate contrast interval and each full-frame bound endpoint interval supports the same direction. Among the noncertainty originals, the event contrast ranges from −31.0 to −28.4 points for Lula and +23.8 to +36.3 for Bolsonaro across readers. Reader B assigned more group 3 event weight to criticism of Bolsonaro than reader A, contributing to the wider reader spread for this contrast. The independent estimates and their sampling intervals refer to reader-coded outcomes, with the bounds treating each reader’s indeterminate labels as unknown. The full-frame bounds do not account for label error among determinate judgments.

The evidence is specific to these two groups and three days. A native repost establishes recorded amplification. Endorsement, audience exposure and individual beliefs require separate evidence.

## Reproduction and remaining input

Run the following from the repository root. The private intake folders retain the email subject roles, so the directories are passed according to the TSV contents. The aggregate JSON records input digests, the sample allocation and all denominators. The estimator uses the Python standard library and calculates group covariance through a single linearized contribution per original.

```bash
packet=data/local/m5-criticism-annotation/amplified-later
PYTHONDONTWRITEBYTECODE=1 python3 scripts/m5_estimate_amplified_later.py \
  "$packet" "$packet/submissions/adjudication" "$packet/submissions/independent" \
  docs/reports/m5-amplified-later-results.json \
  --coordinator-sheet "$packet/submissions/coordinator/machine-reviewed.tsv"
```

## Coordinator sheet verification

The later email supplied `machine-reviewed.tsv`. Every case matches the previous case index on candidate, proposal version, status, final label and decision version. All 145 cases include a written rationale. The embedded review labels and confirmation flags also match the previous index for both review columns. This includes 91 rows with both flags set and 54 unresolved rows.

The embedded confirmations are stored as `model_A` and `model_B`. Their agreement with the earlier flags verifies consistency across the exports. The protocol requires personal confirmation by both human readers. The origin of the flags remains unverified, so the primary findings continue to use the independent reader files. The 54 unresolved cases remain open in the coordinator record.
