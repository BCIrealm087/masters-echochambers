# Validating language controls for repost prediction

**M6 · Development study · 2026-12-21**

Can accessible measures of political language support a comparison that separates recurring phrases from topic and candidate position? We evaluated a candidate-criticism classifier against existing human ratings and compared the repost models after adding the same single-word similarity control to both. All work uses October 16–21 development material. [First benchmark](m6-development-benchmark.md)

## What the available labels measure

The archive contains independent judgments of whether a writer expressed or adopted criticism of Lula or Bolsonaro. The same records distinguish criticism from a target mention, and flag indeterminate cases. They do not resolve broader stance categories such as support, opposition without criticism, mixed position or neutrality. The underlying batches also lack independent topic judgments. The current source record lists external stance evidence for comparison, with no verified post-level topic or stance crosswalk for the ITED-Br development cohort. [Authored coding manual](m5-codebook-critica.md) · [Stance measurement protocol](reflexive-report-4.md)

Train two classifiers on the 240 authored posts in the October 16–18 routine and recheck packets. For each candidate, use only determinate cases where both readers agree on the four-way judgment. Remove training focal texts that repeat after folding case and stripping URLs and handles. Use character 3–5 gram TF–IDF and a class-weighted logistic model with fixed regularization and a 0.5 diagnostic threshold. Fit on focal text. Verify the later authors’ original reader files and use each reader separately as a reference. Remove evaluation writers who appear in training and remove exact normalized focal or context matches against either field in training. The audit retains 593 of the 600 October 19–21 authored posts and excludes each reader’s indeterminate labels from their test.

| Candidate | Training posts (positive) | Average precision across readers | ROC AUC with target present | Recall at 0.5 |
| --- | ---: | ---: | ---: | ---: |
| Lula | 193 (61) | 0.512–0.546 | 0.669–0.697 | 54.5–57.8% |
| Bolsonaro | 206 (58) | 0.307–0.437 | 0.606–0.669 | 40.8–45.7% |

Overall ROC AUC was 0.779–0.797 for Lula and 0.770–0.817 for Bolsonaro. The drop when restricting to posts each reader judged to mention the target is consistent with a model partly learning who the post is about. At 0.5, precision ranged from 41.8% to 43.4% for Lula and 27.1% to 42.9% for Bolsonaro across readers. This is a substantial improvement in recall over the explicit hashtags, with substantial errors still present and weaker discrimination where the candidate is already a known target. Class weighting changes the interpretation of the raw scores. This screen supplies evidence for a candidate-criticism ranking in the sampled frames. Applying it to author profiles as a general political stance control would require further validation.

## Matched single-word sensitivity

Use the exact same seeded sample of 4,096 actions for October 19–20 coefficient selection and 4,096 for October 21 scoring. The model retains the prior network weights and complete common candidate support from the first benchmark. Both arms add a unit-weight cosine similarity between binary profiles of 256 recurring single words learned from earlier authored texts. Positive weight is fixed for this sensitivity. The study evaluates what the bigrams add beyond that measure of shared vocabulary. This is a lexical control with no independent topic labels and can capture several other forms of similarity. Preserve the same self-exclusion, normalization, coefficient-selection grid and diagnostics. [Model and sampling details](m6-development-benchmark.md#chronology-and-comparison)

With the single-word feature held in both models, calibration selected zero additional weight for bigrams. Its selected topic-keyword and stance-marker weights were also zero. The selected models therefore assigned identical scores on October 21. As a sensitivity, we kept the bigram coefficient at one, its value in the earlier model without the single-word control.

| October 21 test subset | Actions | Gain with fixed bigram weight, nats per repost | Sharer-clustered 95% interval |
| --- | ---: | ---: | ---: |
| All | 4,096 | +0.0078 | +0.0050 to +0.0105 |
| Seen dyads | 2,034 | +0.0189 | +0.0153 to +0.0225 |
| Unseen dyads | 2,062 | -0.0032 | -0.0073 to +0.0009 |
| Outside the top 1% of authors by training popularity | 965 | -0.0214 | -0.0283 to -0.0146 |

The fixed-weight gain is smaller than the first benchmark’s overall gain of 0.0107 nats per repost. The point estimate for unseen pairs is slightly negative and its interval includes zero. The gain turns negative when the test excludes destinations in the top 1% by training popularity. Both runs took about 78 seconds using four DuckDB and four BLAS threads and peaked at about 3.8 GiB RSS. The overlapping estimates reproduced to within 1e-12. [Aggregate results](m6-development-controls.json)

## Decision before evaluation

The criticism classifier is a plausible starting point for measuring expressed criticism. The archived evidence cannot validate a general stance or topic control. The lexical sensitivity addresses the narrower question of whether two-word expressions improve prediction when both models already compare single-word profiles. An evaluation claiming predictive value beyond topic and stance would need independent development references for those constructs. On the same records, the topic reference would distinguish main subject from passing keyword mentions, allow multiple subjects or none, and preserve context. The stance reference would label each candidate independently, including support, opposition, mixed stance and insufficient evidence. Keep both independent judgments for reliability checks and report where model and human measures lose coverage.

If an evaluation proceeds with the available evidence, the estimand should be incremental prediction beyond the frozen network and the stated lexical baseline. Repeat the existing unseen-dyad and high-volume-author checks with a registered threshold for a practically useful gain. Keep October 22–24 closed until the scope and comparison are frozen.

## Reproduction

Use the frozen M3 and M5 data paths from the [benchmark command](m6-development-benchmark.md#reproduction). Add `--unigram-control` to the bigram command and choose a new output path. The first benchmark results reproduce with the original flags.

Run the criticism check with scikit-learn 1.6.1, NumPy 1.26.4 and the existing M5 annotation dependencies available to Python.

```bash
python3 scripts/m6_validate_controls.py \
  data/local/m5-criticism-annotation /tmp/m6-benchmark/criticism-control.json
```
