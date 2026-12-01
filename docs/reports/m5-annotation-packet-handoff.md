# Criticism annotation packet preparation

**M5 · Development annotation pilot · 2026-12-01**

The objective is to convert the [pilot sampling design](m5-criticism-annotation-pilot.md) into blinded packets that two readers can annotate independently. The routine draws use the frozen October 16–18 discovery evidence. The [Portuguese codebook](m5-codebook-critica.md) remains at its calibration version.

## Implementation

The [packet builder](../../scripts/m5_prepare_annotation.py) draws writers before posts and draws originals from the nine sharing-by-audience cells. The original frame uses graph-eligible assigned sharers and counts audiences before filtering on body availability. It retains the two focal groups' event weights and inclusion probabilities in the private crosswalk. If an original qualifies in both routine frames, the reader sees one focal item and the crosswalk retains both memberships.

Calibration and challenge selections come from a separate development pool after removing routine focal IDs. Text cues identify candidates for the attributed-criticism and irony challenges. Those cues are triage rules and supply no criticism or stance labels. The first development draw ranked repost copies before deduplicating originals and underfilled calibration. The corrected draw deduplicates before ranking.

An independent PyArrow retrieval verifies each focal body's exact SHA-256 against the coverage evidence and checks any displayed context record's writer, body and timing. Reader files label the focal text and context separately and use opaque random keys. URLs and handles are masked. The two candidate account handles are replaced with candidate names. Other mentions can still be inferable from the text, and masking may remove context needed to identify a referent. Readers can mark such cases indeterminate.

## Reproduction

Run from the repository root with the M3 Python, DuckDB and PyArrow dependencies. Use a new private destination for each build. Selection is deterministic with the registered seed. Packet keys deliberately change on rebuild.

```bash
mkdir -p -m 700 data/local
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 scripts/m5_prepare_annotation.py /data/dados/twitter/corpus \
  /tmp/m5-text-coverage-discovery data/local/m5-criticism-annotation
```

## Verified handoff

The final build contains 120 authored posts from 120 distinct writers, 60 per group, and 90 distinct amplified originals, 10 per sharing-by-audience cell. The two routine draws yielded 210 distinct focal IDs and no exact normalized body repeats. The calibration packet contains 24 items. The challenge packet contributes 36 items, six per prespecified class. The independent packet therefore has 246 rows. A three-word shingle screen flagged 15 candidate near-duplicate pairs across all packets. The private crosswalk retains those flags for review and for assessing dependence in annotation results. The flagged pairs remain in the drawn samples.

Every displayed focal body matched its coverage digest. Checks reconciled the packet keys, separate sampling memberships, recorded inclusion probabilities, blank response fields and file permissions. The final build took 51.6 seconds wall time and peaked at about 3.0 GiB RSS. It reuses the verified coverage evidence and only retrieves candidate packet text and context for the independent check. [Shareable manifest](m5-annotation-packet-manifest.json)

The host folder `data/local/m5-criticism-annotation/` contains `manual.md`, `calibracao.tsv`, `independente.tsv` and `LEIA-ME.txt`. The two readers should start with the manual and calibration file. After calibration, record the revised codebook version and provide each reader a separate copy of the independent packet. Keep `crosswalk.json` with the coordinator. Independent readers, judgments and the reliability decision remain pending.
