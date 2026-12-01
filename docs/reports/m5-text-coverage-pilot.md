# October 16 Portuguese text coverage pilot

**M5 · Coverage and attribution · 2026-12-01**

The pilot measures whether original posts, replies, quote comments and native repost sources have recoverable text, attributable writers and usable hashtag records. Use the October 16 São Paulo discovery day and preserve the distinction between what people wrote and what they shared. [Runbook](m5-text-coverage-pilot-runbook.md)

## Implementation and checks

The [frame builder](../../scripts/m5_text_coverage.py) reuses M2 for action-date, copy, query and historical-author reconciliation. It compares the complete October 16 repost slice row for row with the frozen discovery ledger, including unresolved and self-repost cases. The first run compared the graph-eligible subset with the complete ledger and stopped. The corrected comparison verifies both populations separately. The [measurement script](../../scripts/m5_measure_text.py) uses historical exact-ID joins, counts divergent bodies and reports separate text, writer, hashtag and context states. For simple replies and quotes it looks up context separately from the action body. For combined records it retains the action writer and leaves the reference roles unresolved. A text ending in an ellipsis is flagged as possible truncation. Its meaning remains a separate judgment.

An aggregate entity profile in the October 17 Lula folder partition found single values with count one, comma-separated values at counts two through 26, and null values with count zero. This informed the provisional parser, which records malformed or inconsistent copies separately. The [verification script](../../scripts/m5_verify_text.py) draws a private deterministic packet and independently retrieves raw rows with PyArrow. The SQL text path passed a synthetic single-source check before the empirical run.

## Reproduction

Use four DuckDB workers, an 8 GiB memory limit and private scratch on the host. The frozen M3 inputs and original corpus are read in place. The first frame attempt took 116 seconds and peaked at about 5.2 GiB RSS. The launch reused M2 benchmarks and limits, with text and independent lookup timed separately. The work directory is `/tmp/m5-text-coverage-oct16` and the tmux socket and session are `m5-text-coverage` and `oct16-pilot`.

```bash
corpus=/data/dados/twitter/corpus
work=/tmp/m5-text-coverage-oct16
mkdir -p -m 700 "$work"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 scripts/m5_text_coverage.py "$corpus" \
  runs/local/m3-discovery/discovery.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy "$work"
python3 scripts/m5_measure_text.py "$corpus" "$work"
python3 scripts/m5_verify_text.py "$corpus" "$work"
```

## Reconciled action frame

The footer inventory fingerprint matched M2 (`b3a1f9cb48fcd5b590089da0a95897cf717367a4a935066494fcc3f287df745c`). The four-context scan counted 224,097,425 stored copies and 5,189,581 copies that seeded in-window IDs. The archive stored all seed copies under partition dates other than October 16. The valid-date frame contained 3,212,220 native reposts, 573,467 replies, 467,794 standalone posts, 84,587 quotes, 7,891 combined quote/replies and 12 actions with conflicting types. The complete repost slice matched the frozen ledger row for row. The separate assigned-sharer graph-eligible count was 3,194,173. The corrected frame stage finished in 147.7 seconds wall time with about 5.6 GiB maximum RSS. [Aggregate frame counts and input hashes](m5-text-coverage-frame.json)

## Text and attribution results

The table counts actions with an attributable writer and mechanically available body. The available category excludes conflicting bodies, URL-only text and strings ending in an ellipsis that were conservatively flagged as possible truncation. For reposts the body and writer belong to the original.

| Channel | Pooled available / actions | Group 0 | Group 3 |
| --- | ---: | ---: | ---: |
| Standalone | 460,482 / 467,794 (98.44%) | 98.67% | 97.76% |
| Reply | 559,330 / 573,467 (97.53%) | 97.83% | 97.43% |
| Quote | 84,334 / 84,587 (99.70%) | 99.87% | 99.41% |
| Combined quote/reply | 7,625 / 7,891 (96.63%) | 99.17% | 92.19% |
| Native repost original | 3,153,390 / 3,212,220 (98.17%) | 99.26% | 96.43% |

The repost events referenced 117,676 distinct original IDs. Of these, 114,701 had a qualifying writer and body. The event-level losses included 28,975 possible truncations, 16,126 conflicting source bodies and 12,572 absent originals. Those mechanisms and the 2.83 percentage-point gap in focal-group recovery warrant separate missingness and source-concentration checks. Source bodies with a trailing ellipsis include genuine punctuation as well as potentially abbreviated copies. Thresholds for semantic completeness require a Portuguese reading exercise.

The lookup found a context record with a writer and body for 532,546 replies and 83,403 quotes. That condition records archive recovery. A later coding study must determine whether the retrieved material is sufficient to interpret candidate target or stance. All combined quote/reply actions retained an unresolved context-role flag. The table separately tracks writer and body on those actions. Of the 3,212,220 reposts, 630,448 pointed to an original with parsed positive hashtag records and 2,569,154 to verified zero-tag records. Parsed entities describe archived tags and remain distinct from literal body tokens or stance. [Coverage, attrition, hashtag and audience tables](m5-text-coverage-pilot-aggregates.json)

## Independent checks and runtime

The deterministic packet comprised 140 selections, 126 unique actions and 205 requested record IDs. One hundred selections were routine focal-group checks. The other selections covered outside-group actions and issue classes, including conflicts and absent contexts or sources. The PyArrow verifier found zero discrepancies on the fields checked, including action date, provenance, writer on attributed rows, exact body digest, hashtag state and applicable reference checks. These checks establish agreement on the packet and leave corpus-wide error rates and semantic usability unmeasured. The packet used a diagnostics sample with overlapping selections. [Verification aggregates](m5-text-coverage-pilot-verification.json)

The historical lookup and coverage stage finished in 145.2 seconds wall time and peaked at about 5.3 GiB RSS. It processed 4,345,959 verified actions across the five channels, about 29,930 actions per second including lookups, grouping and evidence output. This is action throughput. Bytes read per projected scan were not instrumented. PyArrow verification took 45.7 seconds wall time and peaked at about 4.1 GiB RSS. The private frame and channel checkpoints occupied about 290 MiB. A 3.0-second aggregate-only rerun consolidated smaller assigned groups without re-scanning source text. The archived tables report groups 0 and 3, other assigned accounts and unassigned accounts. The `--summarize-only` option reproduces those tables from private channel evidence.

## Decision

Extend the coverage audit across the remaining discovery days for standalone posts, reply and quote comments, and native repost originals. In the extension, track unresolved context separately and check body coverage across the candidate queries and audience bands. Keep combined quote/reply bodies in coverage totals and narrow contextual coding to cases where the reference roles can be independently supported. The first-day evidence supports wider coverage measurement. The prevalence of criticism, achievable common support and independent coding reliability remain open.
