"""Measure text availability on the reconciled M5 action frame."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json, digest


TEMPLATE_MACRO = r"""
CREATE MACRO template_text(value) AS trim(regexp_replace(
    regexp_replace(regexp_replace(
        regexp_replace(regexp_replace(lower(value), 'https?://\S+', '[link]', 'g'),
                       '@lulaoficial\b', '[lula]', 'g'),
        '@jairbolsonaro\b', '[jair bolsonaro]', 'g'),
        '@[a-z0-9_]+', '[perfil]', 'g'),
    '[[:space:]]+', ' ', 'g'))
"""


def measure(db, corpus, frame):
    db.read_parquet(str(frame)).create_view("frame")
    db.read_parquet(str(corpus / "tweets" / "*" / "*.parquet"), filename=True).create_view("corpus")
    db.execute(TEMPLATE_MACRO)
    db.execute("""
        CREATE TEMP TABLE requests AS
        SELECT post_id AS id FROM frame WHERE action_date='in window'
            AND action_type IN ('tweeted','replied_to','quoted','quoted, replied_to')
        UNION
        SELECT target FROM frame WHERE action_date='in window' AND target IS NOT NULL;
        CREATE TEMP TABLE context_ids AS
        SELECT DISTINCT try_cast(referenced_tweet_id AS UBIGINT) AS id
        FROM corpus
        WHERE try_cast(id AS UBIGINT) IN (SELECT id FROM requests)
          AND type IN ('quoted','replied_to')
          AND regexp_full_match(referenced_tweet_id,'[1-9][0-9]{0,19}');
        CREATE TEMP TABLE post_evidence AS
        WITH source AS (
            SELECT try_cast(id AS UBIGINT) AS id, type, try_cast(author_id AS UBIGINT) AS writer,
                   nullif(CASE WHEN regexp_matches(text, '\\S') THEN text END, '') AS body,
                   text IS NULL AS null_text, hashtags, hashtags_count, lang, media_keys,
                   referenced_tweet_id, urls,
                   epoch(try_cast(created_at AS TIMESTAMPTZ)) AS stamp
            FROM corpus WHERE try_cast(id AS UBIGINT) IN (SELECT id FROM requests UNION SELECT id FROM context_ids)
              AND regexp_full_match(id,'[1-9][0-9]{0,19}')
        ), grouped AS (
            SELECT id, count(*) AS copies, count(DISTINCT body) AS body_versions, min(body) AS body,
                   count(body) AS body_copies, count(*) FILTER (WHERE null_text) AS null_copies,
                   count(DISTINCT writer) AS writers, min(writer) AS writer,
                   count(DISTINCT type) AS types, min(type) AS kind,
                   bool_or(type='retweeted') AS any_repost,
                   count(DISTINCT lang) AS languages, min(lang) AS lang,
                   bool_or(media_keys IS NOT NULL) AS media, bool_or(urls IS NOT NULL) AS links,
                   count(DISTINCT CASE WHEN hashtags_count=0 AND coalesce(trim(hashtags),'')=''
                                THEN ''
                                WHEN hashtags_count>0 AND hashtags IS NOT NULL
                                AND len(string_split(hashtags, ','))=hashtags_count
                                AND list_bool_and(list_transform(string_split(hashtags, ','),
                                    x -> regexp_full_match(trim(x),'[#]?[\\p{L}\\p{M}\\p{N}_]+')))
                                THEN hashtags END) AS tag_versions,
                   count(*) FILTER (WHERE hashtags_count IS NOT NULL OR hashtags IS NOT NULL) AS tag_records,
                   count(*) FILTER (WHERE hashtags_count=0 AND coalesce(trim(hashtags),'')='') AS tag_zero,
                   count(*) FILTER (WHERE (hashtags IS NOT NULL OR hashtags_count IS NOT NULL) AND NOT
                      coalesce((hashtags_count=0 AND coalesce(trim(hashtags),'')='') OR
                              (hashtags_count>0 AND len(string_split(hashtags, ','))=hashtags_count
                               AND list_bool_and(list_transform(string_split(hashtags, ','),
                                  x -> regexp_full_match(trim(x),'[#]?[\\p{L}\\p{M}\\p{N}_]+')))), false)) AS tag_bad,
                   count(DISTINCT referenced_tweet_id) AS reference_versions,
                   try_cast(min(referenced_tweet_id) AS UBIGINT) AS parent,
                   count(DISTINCT stamp) AS clocks,
                   bool_or(stamp=((id >> 22)+1288834974657)//1000) AS time_verified
            FROM source GROUP BY id
        )
        SELECT * EXCLUDE (body), CASE WHEN body_versions=1 THEN sha256(body) END AS body_digest,
            CASE WHEN body_versions=1 THEN sha256(template_text(body)) END AS template_digest,
            CASE
            WHEN body_versions>1 THEN 'conflicting body'
            WHEN null_copies=copies THEN 'null body'
            WHEN body_versions=0 THEN 'blank body'
            WHEN regexp_full_match(trim(body),'(https?://[^[:space:]]+[[:space:]]*)+')
                THEN 'URL-only body'
            WHEN regexp_matches(rtrim(body), '(…|[.][.][.])$') THEN 'possible truncation'
            ELSE 'available body' END AS text_state,
            CASE WHEN tag_versions>1 THEN 'conflicting tags'
                WHEN tag_bad>0 THEN 'inconsistent or unparsed'
                WHEN tag_records=0 THEN 'missing tags'
                WHEN tag_zero>0 THEN 'verified zero'
                ELSE 'parsed tags' END AS tag_state
        FROM grouped;
        CREATE TEMP TABLE channels AS
        WITH units AS (
            SELECT f.*, CASE WHEN action_type='confirmed repost' THEN target ELSE post_id END AS text_id,
                   CASE WHEN group_id IN (0,3) THEN group_id::VARCHAR
                        WHEN group_id IS NULL THEN 'unassigned'
                        ELSE 'other assigned' END AS actor_group,
                   CASE WHEN action_type='confirmed repost' THEN source_author ELSE sharer END AS expected_writer
            FROM frame f WHERE action_date='in window'
              AND action_type IN ('confirmed repost','tweeted','replied_to','quoted','quoted, replied_to')
        ), status AS (
            SELECT u.*, p.writer, p.kind AS text_kind, p.text_state, p.tag_state, p.lang, p.languages,
                   p.body_copies<p.copies AND p.body_versions=1 AS recovered_from_copy,
                   p.media, p.links, p.body_digest, p.template_digest, p.parent AS context_id,
                   CASE WHEN text_id IS NULL THEN 'source ID unavailable'
                        WHEN p.id IS NULL THEN 'source absent'
                        WHEN p.writers<>1 OR expected_writer IS NULL THEN 'writer unresolved'
                        WHEN p.writer<>expected_writer THEN 'writer mismatch'
                        WHEN p.types<>1 OR p.any_repost THEN 'source type unresolved'
                        WHEN p.clocks<>1 OR NOT coalesce(p.time_verified,false) THEN 'source time unresolved'
                        WHEN ((p.id >> 22)+1288834974657)//1000 >
                             ((post_id >> 22)+1288834974657)//1000 THEN 'source after action'
                        ELSE 'attributed' END AS attribution,
                   CASE WHEN p.kind='tweeted' THEN 'standalone'
                        WHEN p.kind='quoted, replied_to' THEN 'combined roles unresolved'
                        WHEN p.kind IN ('quoted','replied_to') AND p.reference_versions<>1
                            THEN 'context reference unresolved'
                        WHEN p.kind IN ('quoted','replied_to') AND context.id IS NULL
                            THEN 'context record absent'
                        WHEN p.kind IN ('quoted','replied_to') AND context.writers=1
                             AND context.body_versions=1 AND context.clocks=1 AND context.time_verified
                             AND context.id<p.id THEN 'context with writer and body'
                        WHEN p.kind IN ('quoted','replied_to') THEN 'context incomplete'
                        ELSE 'context undetermined' END AS context_state
            FROM units u LEFT JOIN post_evidence p ON u.text_id=p.id
            LEFT JOIN post_evidence context ON p.parent=context.id
        )
        SELECT *, CASE WHEN attribution <> 'attributed' THEN attribution ELSE text_state END AS disposition
        FROM status;
    """)
    return summarize(db)


def summarize(db):
    coverage = rows(db, """
        SELECT actor_group, day::VARCHAR AS date, membership, action_type,
               grouping(membership)=1 AS pooled_query, grouping(actor_group)=1 AS pooled_group,
               count(*) AS actions, count(DISTINCT sharer) AS actors,
               count(DISTINCT text_id) AS distinct_text_ids,
               count(DISTINCT writer) FILTER (WHERE attribution='attributed') AS attributed_writers,
               count(*) FILTER (WHERE attribution='attributed') AS attributed_actions,
               count(*) FILTER (WHERE disposition='available body') AS attributable_available_body,
               count(DISTINCT text_id) FILTER (WHERE disposition='available body') AS available_text_ids
        FROM channels GROUP BY GROUPING SETS
          ((actor_group,day,membership,action_type),(actor_group,day,action_type),(day,action_type),
           (actor_group,membership,action_type),(actor_group,action_type),(action_type))
        ORDER BY ALL
    """)
    details = rows(db, """
        SELECT actor_group, day::VARCHAR AS date, membership, action_type, disposition, attribution, count(*) AS actions,
               count(DISTINCT text_id) AS distinct_text_ids
        FROM channels GROUP BY ALL ORDER BY ALL
    """)
    diagnostics = rows(db, """
        SELECT day::VARCHAR AS date, action_type, actor_group, membership, field, state, count(*) AS actions
        FROM channels CROSS JOIN LATERAL (VALUES
            ('hashtags',coalesce(tag_state,'no source')),
            ('context',context_state), ('language', CASE WHEN languages>1 THEN 'conflict'
              ELSE coalesce(lang,'missing') END), ('media',media::VARCHAR), ('links',links::VARCHAR),
            ('copy recovery',recovered_from_copy::VARCHAR),
            ('source group',CASE WHEN source_group IN (0,3) THEN source_group::VARCHAR
                WHEN source_author IS NULL THEN 'unresolved'
                WHEN source_group IS NULL THEN 'outside partition' ELSE 'other assigned' END)
        ) AS labels(field,state) GROUP BY ALL ORDER BY ALL
    """)
    audience = rows(db, """
        WITH item_audiences AS (
            SELECT text_id, count(DISTINCT sharer) AS audience,
                   coalesce(bool_or(group_id=0),false) AND coalesce(bool_or(group_id=3),false) AS shared
            FROM channels WHERE action_type='confirmed repost' AND text_id IS NOT NULL
            GROUP BY text_id
        )
        SELECT actor_group, shared, CASE WHEN audience=1 THEN '1' WHEN audience<10 THEN '2–9'
          WHEN audience<100 THEN '10–99' ELSE '100+' END AS audience_band,
          count(*) AS reposts, count(DISTINCT text_id) AS originals,
          count(*) FILTER (WHERE disposition='available body') AS available_reposts,
          count(DISTINCT text_id) FILTER (WHERE disposition='available body') AS available_originals
        FROM channels JOIN item_audiences USING(text_id) WHERE action_type='confirmed repost'
        GROUP BY ALL ORDER BY ALL
    """)
    return dict(coverage=coverage, attrition=details, diagnostics=diagnostics, audience=audience)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("--summarize-only", action="store_true",
                        help="Regenerate aggregate tables from the saved private channel evidence")
    args = parser.parse_args()
    os.umask(0o077)
    if args.work.stat().st_mode & 0o077:
        raise ValueError("Work directory must be private")
    began = perf_counter()
    frame = args.work / "frame.parquet"
    with duckdb.connect(config={"threads": 4, "memory_limit": "8GB",
                                "temp_directory": str(args.work / "spill")}) as db:
        db.execute("SET TimeZone='UTC'")
        evidence = args.work / "channel-evidence.parquet"
        if args.summarize_only:
            db.read_parquet(str(evidence)).create_view("saved_evidence")
            db.execute("""
                CREATE VIEW channels AS SELECT * REPLACE
                    (CASE WHEN group_id IN (0,3) THEN group_id::VARCHAR
                          WHEN group_id IS NULL THEN 'unassigned'
                          ELSE 'other assigned' END AS actor_group)
                FROM saved_evidence
            """)
            result = summarize(db)
        else:
            result = measure(db, args.corpus, frame)
            temp = args.work / "channel-evidence.tmp"
            db.execute("COPY channels TO ? (FORMAT PARQUET)", [str(temp)])
            temp.replace(evidence)
    result.update(seconds=perf_counter()-began, threads=4, duckdb=duckdb.__version__,
                  frame_sha256=digest(frame))
    atomic_json(args.work / "text-summary.json", result)
    print(json.dumps({"seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
