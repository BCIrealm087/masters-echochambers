"""Audit discovery-only same-item reply and quote linkage in ITED-Br."""
import argparse
from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

import duckdb
import numpy as np

from m2_repost_coverage import rows
from m3_holdout import verify_frozen
from m3_reference_score import atomic_json, digest

FRAME = "/(retweets_)?query_(lula|bolsonaro)/[^/]+$"
ZONE = ZoneInfo("America/Sao_Paulo")
BASE = Path(__file__).resolve().parent


def midnight(day):
    return int(datetime.combine(day, time(), ZONE).timestamp())


def extract(db, corpus, discovery, accounts, labels, start, end):
    buffer = start - timedelta(days=1)
    low, high = midnight(buffer), midnight(end)
    db.read_parquet(str(corpus / "tweets" / "*" / "*.parquet"), filename=True).create_view("tweets")
    db.register("frozen_groups", {"account_id": accounts, "group_id": labels})
    db.execute("""
        CREATE MACRO usable_id(value) AS
            CASE WHEN regexp_full_match(value, '[1-9][0-9]{0,19}')
                 THEN try_cast(value AS UBIGINT) END;
        CREATE MACRO id_second(value) AS ((value >> 22) + 1288834974657) // 1000;
        CREATE MACRO whole_clock(value) AS
            try_cast(CASE WHEN regexp_full_match(value,
                '[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?')
                THEN value || '+00:00' ELSE value END AS TIMESTAMPTZ);
    """)
    db.execute("""
        CREATE TEMP TABLE focal_reposts AS
        SELECT post_id AS repost_id, sharer AS sharer_id, target AS item_id,
               author AS author_id, original_second AS item_sec, action_second AS repost_sec,
               action_second - ? AS history_seconds, day, membership
        FROM read_parquet(?) WHERE day >= ? AND day < ?;
    """, [low, str(discovery), start, end])
    db.execute("""
        CREATE TEMP TABLE reply_copies AS
        SELECT usable_id(id) AS reply_id, type, usable_id(author_id) AS respondent_id,
               usable_id(referenced_tweet_id) AS target_id, whole_clock(created_at) AS stamp,
               regexp_extract(filename, '/([^/]+)/[^/]+$', 1) AS context
        FROM tweets
        WHERE regexp_matches(filename, ?)
          AND id_second(usable_id(id)) >= ? AND id_second(usable_id(id)) < ?;
    """, [FRAME, low, high])
    db.execute("""
        CREATE TEMP TABLE replies_reconciled AS
        SELECT reply_id, id_second(reply_id) AS reply_sec,
               count(DISTINCT type) AS types, min(type) AS kind,
               count(DISTINCT stamp) AS clocks,
               count(*) FILTER (WHERE stamp = to_timestamp(id_second(reply_id))) AS verified,
               count(DISTINCT respondent_id) AS authors, min(respondent_id) AS respondent_id,
               count(DISTINCT target_id) AS targets, min(target_id) AS target_id,
               bool_or(type = 'quoted, replied_to') AS has_combined,
               bool_or(type = 'replied_to') AS has_direct,
               CASE WHEN bool_or(ends_with(context, '_lula')) AND
                         bool_or(ends_with(context, '_bolsonaro')) THEN 'both'
                    WHEN bool_or(ends_with(context, '_lula')) THEN 'Lula only'
                    ELSE 'Bolsonaro only' END AS membership
        FROM reply_copies GROUP BY reply_id
        HAVING coalesce(bool_or(type IN ('quoted, replied_to','replied_to')), false);
        CREATE TEMP TABLE reply_status AS
        SELECT *, cast(make_timestamp(reply_sec::BIGINT * 1000000)
                       - INTERVAL '3 hours' AS DATE) AS day,
               CASE WHEN types <> 1 THEN 'conflicting type'
                    WHEN kind = 'quoted, replied_to' THEN 'combined reply and quote'
                    WHEN clocks <> 1 OR verified = 0 THEN 'unverified clock'
                    WHEN authors <> 1 THEN 'unresolved respondent'
                    WHEN targets <> 1 THEN 'unresolved direct target'
                    WHEN respondent_id NOT IN (
                         SELECT DISTINCT sharer_id FROM focal_reposts WHERE sharer_id IS NOT NULL
                    ) THEN 'non-focal respondent'
                    ELSE 'strict focal reply' END AS disposition
        FROM replies_reconciled;
        CREATE TEMP TABLE direct_replies AS
        SELECT * FROM reply_status WHERE disposition = 'strict focal reply';
        CREATE TEMP TABLE quote_ids AS SELECT DISTINCT target_id FROM direct_replies;
    """)
    print("Reply copies reconciled. Looking up exact targets across the archive.", flush=True)
    db.execute("""
        CREATE TEMP TABLE quote_copies AS
        SELECT usable_id(id) AS quote_id, type, usable_id(author_id) AS quoter_id,
               usable_id(referenced_tweet_id) AS item_id, whole_clock(created_at) AS stamp,
               regexp_matches(filename, ?) AS in_frame
        FROM tweets WHERE usable_id(id) IN (SELECT target_id FROM quote_ids);
    """, [FRAME])
    db.execute("""
        CREATE TEMP TABLE quotes_reconciled AS
        SELECT quote_id, id_second(quote_id) AS quote_sec,
               count(DISTINCT type) AS types, min(type) AS kind,
               count(DISTINCT stamp) AS clocks,
               count(*) FILTER (WHERE stamp = to_timestamp(id_second(quote_id))) AS verified,
               count(DISTINCT quoter_id) AS authors, min(quoter_id) AS quoter_id,
               count(DISTINCT item_id) AS targets, min(item_id) AS item_id,
               bool_or(type = 'quoted' AND in_frame) AS quote_in_frame
        FROM quote_copies GROUP BY quote_id;
        CREATE TEMP TABLE quote_status AS
        SELECT r.reply_id, r.day, r.membership, r.respondent_id, r.reply_sec,
               q.quote_id, q.quote_sec, q.quoter_id, q.item_id, q.quote_in_frame,
               CASE WHEN q.quote_id IS NULL THEN 'target absent'
                    WHEN q.types <> 1 THEN 'missing or conflicting target type'
                    WHEN q.kind = 'quoted, replied_to' THEN 'combined target'
                    WHEN q.kind <> 'quoted' THEN 'not a quote'
                    WHEN q.clocks <> 1 OR q.verified = 0 THEN 'unverified quote clock'
                    WHEN q.authors <> 1 THEN 'unresolved quoter'
                    WHEN q.targets <> 1 THEN 'unresolved quoted item'
                    WHEN id_second(q.item_id) = q.quote_sec OR q.quote_sec = r.reply_sec
                        THEN 'tied clock'
                    WHEN id_second(q.item_id) > q.quote_sec OR q.quote_sec > r.reply_sec
                        THEN 'out-of-order clock'
                    WHEN r.respondent_id = q.quoter_id THEN 'self reply'
                    ELSE 'strict quote contact' END AS disposition
        FROM direct_replies r LEFT JOIN quotes_reconciled q ON r.target_id = q.quote_id;
        CREATE TEMP TABLE quote_posts AS
        SELECT DISTINCT quote_id, quoter_id, item_id, quote_sec
        FROM quote_status WHERE disposition = 'strict quote contact';
    """)


def compare_windows(db):
    windows = {}
    query = (BASE / "repost_prior_contact.sql").read_text().rstrip().removesuffix(";")
    for hours in (1, 6, 24):
        db.execute("CREATE OR REPLACE TEMP TABLE contact_window AS SELECT ? AS seconds", [3600*hours])
        db.execute(f"CREATE OR REPLACE TEMP TABLE contacts AS {query}")
        buckets = rows(db, """
            SELECT cast(f.day AS VARCHAR) AS day, f.membership, c.endpoint_relation,
                   c.full_lookback, count(*) AS reposts,
                   count(*) FILTER (WHERE c.contacts > 0) AS any_contact,
                   count(*) FILTER (WHERE c.inside_contacts+c.outside_contacts > 0) AS classifiable,
                   count(*) FILTER (WHERE c.outside_contacts > 0) AS outside,
                   count(*) FILTER (WHERE c.contacts = 0) AS no_contact,
                   count(*) FILTER (WHERE c.contacts > 0 AND c.unclassified_contacts = c.contacts)
                       AS unassigned_only,
                   count(*) FILTER (WHERE c.inside_contacts > 0 AND c.outside_contacts = 0)
                       AS inside_only,
                   count(*) FILTER (WHERE c.outside_contacts > 0 AND c.inside_contacts = 0)
                       AS outside_only,
                   count(*) FILTER (WHERE c.outside_contacts > 0 AND c.inside_contacts > 0)
                       AS inside_and_outside,
                   count(*) FILTER (WHERE c.unclassified_contacts > 0) AS any_unclassified,
                   count(DISTINCT f.sharer_id) FILTER (WHERE c.outside_contacts > 0)
                       AS outside_sharers,
                   count(DISTINCT f.item_id) FILTER (WHERE c.outside_contacts > 0) AS outside_items
            FROM focal_reposts f JOIN contacts c USING (repost_id)
            GROUP BY ALL ORDER BY 1, 2, 3, 4
        """)
        windows[str(hours)] = buckets
    return windows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "discovery", "accounts", "membership", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2022,10,16))
    parser.add_argument("--end", type=date.fromisoformat, default=date(2022,10,17))
    args = parser.parse_args()
    if not date(2022,10,16) <= args.start < args.end <= date(2022,10,19):
        parser.error("The focal window must stay within the three discovery days")
    verify_frozen(args.discovery, args.accounts, args.membership)
    work = args.output
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    started = perf_counter()
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB","preserve_insertion_order":False,
                                "temp_directory":str(work.resolve())}) as db:
        extract(db, args.corpus, args.discovery, np.load(args.accounts),
                np.load(args.membership), args.start, args.end)
        reply = rows(db, """
            SELECT cast(day AS VARCHAR) AS day, membership, disposition, count(*) AS actions
            FROM reply_status GROUP BY ALL ORDER BY 1, 2, 3
        """)
        links = rows(db, """
            SELECT cast(day AS VARCHAR) AS day, membership, disposition, quote_in_frame,
                   count(*) AS replies, count(DISTINCT quote_id) AS distinct_recovered_targets
            FROM quote_status GROUP BY ALL ORDER BY 1, 2, 3, 4
        """)
        counts = compare_windows(db)
    result = dict(start=str(args.start), end_exclusive=str(args.end), timezone=str(ZONE),
                  lookback_start=str(args.start-timedelta(days=1)), duckdb=duckdb.__version__,
                  threads=4, memory_limit="8GB", discovery_sha256=digest(args.discovery),
                  accounts_sha256=digest(args.accounts), membership_sha256=digest(args.membership),
                  code_sha256=digest(Path(__file__)), seconds=perf_counter()-started,
                  reply_flow=reply, quote_flow=links, focal_windows_hours=counts)
    atomic_json(work/"coverage.json", result)
    print(f"Saved aggregate coverage to {work/'coverage.json'}",flush=True)


if __name__ == "__main__":
    main()
