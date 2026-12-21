# Readiness for a held-out language prediction study

**M6 · Outcome-blind feasibility · 2026-12-21**

Does an account’s earlier writing add information about which author it later reposts, beyond prior ties, popularity, repost-group membership, topic and stance? The audit checks action provenance, historical author coverage and how often both endpoints have pre-cutoff authored material. The outcome-blind stage uses action outcomes only to count cohort eligibility. It fits no model, computes no comparative scores and inspects no evaluation text. [Thesis direction](thesis-direction-synthesis.md) · [Repertoire prediction design](linguistic-repertoire-hypothesis.md#where-language-enters-prediction)

## Window and prior use

Candidate evaluation covers October 22–24, 2022 in São Paulo time. October 16–18 supported community discovery and language development. October 19–21 supplied the original structural prediction holdout and the authored and amplified comparisons, so its results can inform development. The project record and Git history identify October 22–23 filename partitions in previous timestamp and provenance audits because those files contain some earlier actions. The audit found no documented use of October 22–24 **action-date** prediction scores or language outcomes for design. The reserve remains within the same corpus and election, and this check cannot establish undocumented prior use.

Use the same four ordinary and repost query contexts for Lula and Bolsonaro. The existing reconciliation checks the post ID clock against the timestamp, deduplicates copies across contexts and scans historical records for original authors. The model-development prefix ends before the first evaluation action. Profile coverage counts distinct pre-cutoff authored standalone posts, replies or simple quotes with verified writer and an available body. The prefix contains 4,210,991 qualifying posts from 848,149 writers, including 288,334 with at least three posts. Counts at one and three posts are planning diagnostics. Portuguese coverage after text preprocessing, copied text, and topic or stance validation remain part of development. Qualifying actions have a verified original author, a sharer assigned to the frozen graph, a known query context and a non-self repost.

The prospective source support consists of authors who received an eligible repost in the development prefix. The pilot cohort checks whether the observed author is in that support and whether the sharer and author each have an available past profile. Unseen dyads refer to a new sharer–author pair within the archived development prefix. Audit counts describe a conditional subset of recorded reposts. The eligible candidate set is an analytical construction and does not establish what the sharer saw.

## Coverage and decision

**Proceed to a development-only benchmark and preserve October 22–24 as the candidate evaluation reserve.** The provisional matched cohort is large in both focal groups and contains more than one million actions on dyads absent from the pre-cutoff ledger. These are coverage counts. They establish neither the predictive value of text nor the adequacy of any individual feature or control.

| Coverage stage | Actions | Share of eligible |
| --- | ---: | ---: |
| Reconciled native reposts | 5,201,458 | — |
| Eligible under the structural rules | 4,673,733 | 100.0% |
| Observed author in pre-cutoff support | 4,512,099 | 96.5% |
| In support, both endpoints have at least one qualifying earlier post | 3,245,823 | 69.4% |
| In support, both endpoints have at least three qualifying earlier posts | 2,452,087 | 52.5% |
| Same cohort, dyad absent from the pre-cutoff ledger | 1,092,356 | 23.4% |

At three posts, the cohort retains 1,594,716 of 2,867,837 eligible group 0 actions (55.6%) and 850,012 of 1,780,860 eligible group 3 actions (47.7%). The groups contribute 59,283 and 35,184 distinct retained sharers respectively. An estimate within the common cohort will therefore describe a selective subset of observed actions. Retain the group and day/query coverage in the benchmark report.

The pre-cutoff support has 107,876 authors, including 80,962 with at least three qualifying posts. Direct dense normalization across the three-post cohort and the full author support would imply about 265 billion author–action scores. Benchmark normalization and reuse on development actions before choosing whether to score every eligible action or use a registered action subsample. Preserve full common author support for each scored action and report any sampling weights. The audit itself took 129 seconds at four DuckDB workers and peaked at about 8.0 GiB RSS.

A separate narrow scan of raw timestamped repost copies in the four query folders for filename dates October 21–27 reproduced all three daily raw-copy and distinct-ID totals from the full reconciliation. Both earlier evidence checkpoints matched the fingerprints recorded in the later packet manifest. [Aggregate counts, query breakdowns and fingerprints](m6-language-prediction-coverage.json) · [Evidence manifest](m5-amplified-later-packet-manifest.json)

## Matched development comparison

Use chronological folds within October 16–21 to test implementation and calibration. Each fold may use only activity before its cutoff for profiles, author support, popularity, ties, group features, vocabulary and coefficients. If a development fold predates the frozen partition cutoff, rebuild the group features from that fold’s prefix. Keep October 22–24 closed to model scoring until the protocol is frozen.

1. Use the same action cohort and complete predeclared author support for both models. Keep self-exclusion, smoothing, no-profile handling and the normalization over alternative authors identical. Preserve pre-cutoff popularity, query context, history and group terms from the M3 comparison.
2. Compare a baseline that adds measured topic and stance controls with the same model plus a prespecified pre-cutoff repertoire representation. Evaluate reliability and coverage of any proposed topic or stance features independently. If they are insufficient, narrow the claim to added predictive information beyond the controls actually measured. Keep authored text separate from amplified text and exclude the realized evaluation post from feature construction.
3. Score the paired gain in log probability of the realized source, report uncertainty clustered by sharer and show performance on unseen dyads, along with sensitivity to high-volume authors and repeated originals. Record candidate support, excluded action weight, profile coverage and development runtime before opening the reserve. A benchmark must verify normalization and document how its computational cost scales with the candidate set.

## Reproduction

Restore the two verified 16–21 October evidence checkpoints using the [M5 packet build record](m5-amplified-later-packet.md). Run from the repository root with Python 3.10, DuckDB 1.5.6 and NumPy 1.26.4.

```bash
work=/tmp/m5-amplified-audit
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/m5-amplified-deps \
  python3 scripts/m6_audit_prediction_readiness.py /data/dados/2022/twitter/corpus \
  "$work/discovery/channel-evidence.parquet" "$work/later/channel-evidence.parquet" \
  runs/local/m3-holdout/holdout.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy \
  /tmp/m6-prediction-readiness/coverage.json
```

The output contains aggregate counts, the frozen support input hashes and the audit runtime. The audit does not export evaluation action identifiers or profiles.
