# Development benchmark for language and repost prediction

**M6 · Development study · 2026-12-21**

Can earlier writing help predict whose work a person reposts after accounting for their prior relationships, group membership and what they discuss? We benchmarked a matched comparison within October 16–21, 2022. The study used one fixed training prefix, a separate coefficient-selection period and a later development test. October 22–24 remains reserved for evaluation. [Readiness audit](m6-language-prediction-readiness.md)

## Chronology and comparison

Use October 16–18 in São Paulo time for community memberships, author popularity, historical ties, text and vocabularies. Select coefficients on October 19–20 and assess them on October 21. The two models score identical actions with full common support. Candidate authors must have received an eligible repost in the training prefix. Remove the sharer from the candidate set for their own actions. The development cohort also requires at least three recovered qualifying earlier posts for the sharer and observed author. Alternatives without profiles remain in the normalizer and receive zero for the missing language terms.

Recover each earlier body by matching the action-frame post ID, writer and audited body digest in the two ordinary candidate-query folders. Profiles use standalone posts, replies and simple quotes written by the account. Using the fixed October 19 cutoff keeps October 19–21 text outside feature learning. Rank eligible actions by a seeded hash of the action ID and take an equal-sized uniform-style probability subsample within coefficient selection and test. Group a test action’s contribution by sharer for uncertainty. Keep previously seen dyads, unseen dyads, new originals and the exclusion of the top 1% of authors by training popularity as distinct diagnostic summaries.

The network model uses the verified M3 smoothing, recency and group term. The control model also uses similarity in pre-cutoff query provenance and six prespecified keyword categories, plus indicators for explicit anti-candidate hashtags. The repertoire model adds cosine similarity between authors’ binary vectors for one of two training vocabularies. One consists of up to 256 normalized templates ranked by distinct authors. The other consists of up to 256 recurring bigrams ranked by distinct candidate authors, with URLs and handles stripped and candidate names excluded. These are observable patterns of language reuse. Genre, coordination and topic can also produce them. Each model renormalizes over the same alternatives. The benchmark selects topic and stance weights by calibration log score and keeps those weights fixed when adding repertoire similarity, whose grid includes zero.

Verify the network normalizer against the scalar M3 implementation with and without the sharer in the support. The benchmark additionally checks the sum to one on the first and last sampled actions. The complete candidate normalizer makes the comparison about probabilities over the same author population.

## Measurement validity

Digest-matched retrieval recovered 2,312,681 of 2,315,121 qualifying prefix posts from 594,305 writers. The six keyword categories appear in the earlier writing of 41.4% of candidate authors. These categories and the query mix capture some recurring subjects. Their independent topic-label validity remains unmeasured. Only 1.32% of candidate authors had one of the explicit stance markers.

As a separate diagnostic, we compared the explicit anti-candidate markers with both independent sets of M5 authored criticism judgments on October 19–21. Among each reader’s determinate posts, the markers identified one of 104 Lula criticisms for reader A and one of 114 for B. For Bolsonaro they identified zero of 71 for A and two of 105 for B. Reader A also had two Bolsonaro marker hits outside the own-criticism category. The diagnostic concerns negative evaluation of the named candidate, which is narrower than political stance. The very low coverage precludes treating the hashtag proxy as a comprehensive control. The benchmark tests incremental scores over these measured control features.

## Development results

The models normalized over 77,817 previously reposted authors before self-exclusion. Of 4,770,214 eligible development reposts, 4,594,670 had a previously known author, and 1,809,971 (37.9%) additionally had the required writing at both endpoints. The coefficient-selection and test samples each include 4,096 actions. Bigrams were available for 84.3% of candidate authors and recurrent templates for 13.2%.

Coefficient selection set both topic and stance weights to zero in these models. It also selected zero weight for the template feature. Assigning template similarity a fixed coefficient of one would have changed the test mean by −0.00056 nats per repost. Calibration selected a coefficient of one for bigram similarity, which improved the October 21 test log score by 0.0107 nats per repost overall. The gain concentrated in familiar ties and popular destinations.

| October 21 test subset | Actions | Bigram gain, nats per repost | Sharer-clustered 95% interval |
| --- | ---: | ---: | ---: |
| All | 4,096 | +0.0107 | +0.0079 to +0.0134 |
| Previously seen dyads | 2,034 | +0.0220 | +0.0184 to +0.0256 |
| Previously unseen dyads | 2,062 | -0.0005 | -0.0046 to +0.0036 |
| Outside the top 1% of training authors | 965 | -0.0182 | -0.0250 to -0.0114 |
| Originals absent from the training ledger | 4,067 | +0.0108 | +0.0080 to +0.0136 |

These are development estimates conditional on the sampling and calibration choices. The author sensitivity drops test actions with highly popular destinations while preserving each action’s candidate probabilities. The observed improvement on unseen original posts can coexist with familiar author–sharer relationships. The evidence so far supports a modest association with source choice beyond the network model as fitted. The test provides little evidence of improved prediction for unseen pairs.

The 64-action-per-split pilots took 8.4 seconds for templates and 19.1 seconds for bigrams on the same host. With 4,096 per split and four DuckDB and BLAS threads per process, the concurrent runs took 73.4 and 84.5 seconds wall time and peaked at 3.4 and 3.8 GiB RSS respectively. The scoring phase took about 62–63 seconds per representation. Per-action scoring scales directly with the size of the author support at fixed vocabulary and grid sizes. A rough linear extrapolation gives about seven hours to score 2.45 million actions with 108,000 authors over one full grid at the measured throughput, before changes in hardware use or evaluation settings. A registered action subsample makes exact author normalization feasible for an evaluation, with sample size driven by precision for unseen dyads and source-concentration comparisons. [Aggregate results and diagnostics](m6-development-benchmark.json)

## Decision before opening the reserve

The matched scoring workflow is feasible. Hold the October 22–24 reserve for a comparison with independently evaluated Portuguese topic and candidate-position measures, or a protocol explicitly scoped to the network baseline. The current topic keywords and low-coverage stance proxy do not establish predictive improvement beyond topic and stance. Use earlier material to validate the controls, document coverage and missingness, and verify paired log score on unseen ties and less popular sources before freezing the evaluation. Use the existing M5 criticism judgments for the narrower negative-evaluation construct and preserve the distinction between that construct and a full stance measure.

## Reproduction

On the research host, restore the verified M5 discovery checkpoint described in the [packet build record](m5-amplified-later-packet.md) and the frozen M3 ledgers and partition. Example command for the bigram representation is below. Use `--representation template` and a different output path for the template run. The optional authored-annotation argument runs the marker check and publishes only aggregate counts.

```bash
base=runs/local/m3-discovery
mkdir -p /tmp/m6-benchmark
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/m5-amplified-deps OPENBLAS_NUM_THREADS=4 \
  python3 scripts/m6_benchmark.py /data/dados/2022/twitter/corpus \
  /tmp/m5-amplified-audit/discovery/channel-evidence.parquet \
  "$base/discovery.parquet" runs/local/m3-holdout/holdout.parquet \
  "$base/leiden-weighted/accounts.npy" "$base/leiden-weighted/0.5-3.npy" \
  /tmp/m6-benchmark/bigram.json --size 4096 --representation bigram \
  --authored-annotations data/local/m5-criticism-annotation/authored-main
```
