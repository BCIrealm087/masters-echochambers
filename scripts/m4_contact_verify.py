"""Verify prior-contact chains against raw Parquet records without group labels."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from time import perf_counter

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from m3_holdout import verify_frozen
from m3_reference_score import atomic_json, digest
from m4_contact_coverage import extract
from m2_repost_coverage import rows

FRAME = {"query_lula", "retweets_query_lula", "query_bolsonaro", "retweets_query_bolsonaro"}
FIELDS = ("id", "type", "author_id", "referenced_tweet_id", "created_at")
SELECTION_SEED = 20261130


def candidates(db):
    # Keep the candidate packet group-blind, including grouping of near misses.
    chains = rows(db, f"""
        WITH joined AS (
            SELECT r.reply_id, q.quote_id, f.repost_id, f.item_id,
                   r.respondent_id AS sharer_id, q.quoter_id, f.author_id,
                   CASE WHEN q.quoter_id = f.author_id THEN 'quoter is original author'
                        WHEN q.reply_sec = f.repost_sec THEN 'tied reply and repost'
                        WHEN q.reply_sec > f.repost_sec THEN 'later reply'
                        WHEN f.repost_sec - q.reply_sec > 21600 THEN 'beyond six hours'
                        ELSE 'six-hour match' END AS kind
            FROM quote_status q
            JOIN direct_replies r USING (reply_id)
            JOIN focal_reposts f ON f.sharer_id = r.respondent_id AND f.item_id = q.item_id
            WHERE q.disposition = 'strict quote contact'
              AND f.sharer_id <> f.author_id
              AND abs(f.repost_sec::BIGINT-q.reply_sec::BIGINT) <= 86400
        )
        SELECT * FROM joined
        QUALIFY kind = 'six-hour match' OR row_number() OVER (
            PARTITION BY kind ORDER BY hash({SELECTION_SEED}, repost_id, reply_id), repost_id, reply_id
        ) <= 25
        ORDER BY kind, repost_id, reply_id
    """)
    misses = rows(db, f"""
        SELECT q.reply_id, r.target_id AS quote_id, q.disposition AS kind
        FROM quote_status q JOIN direct_replies r USING (reply_id)
        WHERE q.disposition IN ('target absent','not a quote','combined target','tied clock')
        QUALIFY row_number() OVER (PARTITION BY q.disposition
               ORDER BY hash({SELECTION_SEED}, q.reply_id), q.reply_id) <= 25
        ORDER BY kind, reply_id
    """)
    return chains + misses


def targeted_source_rows(root, wanted):
    wanted = sorted(set(str(x) for x in wanted))
    values = pa.array(wanted)
    paths = sorted((root / "tweets").glob("*/*.parquet"))

    def inspect(path):
        found = []
        with pq.ParquetFile(path) as source:
            index = source.schema_arrow.names.index("id")
            for group in range(source.num_row_groups):
                stats = source.metadata.row_group(group).column(index).statistics
                if stats and stats.has_min_max and isinstance(stats.min, str):
                    i = bisect_left(wanted, stats.min)
                    if i == len(wanted) or wanted[i] > stats.max:
                        continue
                ids = source.read_row_group(group, columns=["id"], use_threads=False)["id"]
                if pa.types.is_null(ids.type):
                    continue
                if ids.type != values.type:
                    ids = pc.cast(ids, values.type)
                indexes = pc.indices_nonzero(pc.is_in(ids, value_set=values))
                if len(indexes):
                    matches = source.read_row_group(group, columns=list(FIELDS),
                                                    use_threads=False).take(indexes)
                    for row in matches.to_pylist():
                        row["context"] = path.parent.name
                        found.append(row)
        return found

    records = defaultdict(list)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for found in pool.map(inspect, paths):
            for row in found:
                records[int(row["id"])].append(row)
    return records, len(paths)


def canonical(value):
    if isinstance(value, str) and value.isascii() and value.isdigit() and value[0] != '0':
        return int(value)
    return None


def action_second(post):
    return ((post >> 22) + 1288834974657) // 1000


def parse_clock(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def reconciled(records, post, *, frame_only=False):
    copies = [r for r in records.get(post, []) if not frame_only or r["context"] in FRAME]
    if not copies:
        return None
    types = {r["type"] for r in copies if r["type"] is not None}
    fields = [{value for r in copies if (value := canonical(r[key])) is not None}
              for key in ("author_id", "referenced_tweet_id")]
    clocks = {dt for row in copies if (dt := parse_clock(row["created_at"])) is not None}
    expected = datetime.fromtimestamp(action_second(post), timezone.utc)
    return dict(type=next(iter(types)) if len(types) == 1 else None,
                author=next(iter(fields[0])) if len(fields[0]) == 1 else None,
                target=next(iter(fields[1])) if len(fields[1]) == 1 else None,
                verified=len(clocks) == 1 and expected in clocks)


def verify(candidate, records):
    h, q = candidate["reply_id"], candidate["quote_id"]
    H = reconciled(records, h, frame_only=True)
    Q = reconciled(records, q)
    if not H or H["type"] != "replied_to" or H["target"] != q or not H["verified"]:
        return "reply type, target or clock disagrees"
    if "repost_id" not in candidate:
        if Q is None:
            return "target absent"
        if Q["type"] == "quoted, replied_to":
            return "combined target"
        if Q["type"] != "quoted":
            return "not a quote"
        if Q["target"] and (action_second(Q["target"]) == action_second(q)
                            or action_second(q) == action_second(h)):
            return "tied clock"
        return "near miss disposition disagrees"
    r, p = candidate["repost_id"], candidate["item_id"]
    R = reconciled(records, r, frame_only=True)
    P = reconciled(records, p)
    if not R or R["type"] != "retweeted" or R["target"] != p or not R["verified"]:
        return "repost type, target or clock disagrees"
    if not Q or Q["type"] != "quoted" or Q["target"] != p or not Q["verified"]:
        return "quote type, item or clock disagrees"
    if not P or P["author"] != candidate["author_id"]:
        return "original author disagrees"
    if (not H["author"] or H["author"] != R["author"] or
            H["author"] != candidate["sharer_id"] or Q["author"] != candidate["quoter_id"]):
        return "actor role disagrees"
    ps, qs, hs, rs = map(action_second, (p, q, h, r))
    if not ps < qs < hs or H["author"] in (P["author"], Q["author"]):
        return "initial ordering or actor distinctness disagrees"
    if Q["author"] == P["author"]:
        return "quoter is original author"
    if hs == rs:
        return "tied reply and repost"
    if hs > rs:
        return "later reply"
    if rs-hs > 21600:
        return "beyond six hours"
    return "six-hour match"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "discovery", "accounts", "membership", "output"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    verify_frozen(a.discovery, a.accounts, a.membership)
    a.output.mkdir(mode=0o700, parents=True, exist_ok=True)
    started = perf_counter()
    packet_path = a.output/"verification-packet-local.json"
    fingerprint = dict(discovery=digest(a.discovery), verifier=digest(Path(__file__)),
                       extractor=digest(Path(__file__).with_name("m4_contact_coverage.py")))
    if packet_path.exists():
        import json
        saved = json.loads(packet_path.read_text())
        if saved["fingerprint"] != fingerprint:
            raise ValueError("Verification packet belongs to a different extraction")
        packet, extraction_seconds = saved["packet"], saved["extraction_seconds"]
    else:
        with duckdb.connect(config={
            "threads":4, "memory_limit":"8GB", "preserve_insertion_order":False,
            "temp_directory":str(a.output.resolve()),
        }) as db:
            extract(db, a.corpus, a.discovery, np.load(a.accounts), np.load(a.membership),
                    date(2022,10,16), date(2022,10,19))
            packet = candidates(db)
        extraction_seconds = perf_counter()-started
        atomic_json(packet_path, dict(packet=packet, fingerprint=fingerprint,
                                      extraction_seconds=extraction_seconds))
    ids = {value for c in packet for key,value in c.items()
           if key in ("reply_id","quote_id","repost_id","item_id") and value is not None}
    print(f"Validating {len(packet)} candidate chains and near misses, reading IDs only first.",
          flush=True)
    records, files = targeted_source_rows(a.corpus, ids)
    observed = Counter((c["kind"], verify(c, records)) for c in packet)
    original_clock = Counter()
    for c in packet:
        if c["kind"]=="six-hour match":
            item = reconciled(records, c["item_id"])
            original_clock["verified" if item and item["verified"] else "stored clock unresolved"] += 1
    result = dict(extraction_seconds=extraction_seconds, seconds=perf_counter()-started,
                  pyarrow=pa.__version__, files=files, threads=4, packet_rows=len(packet),
                  distinct_targeted_ids=len(ids), seed=SELECTION_SEED,
                  six_hour_match_distinct_reposts=len({c['repost_id'] for c in packet
                                                      if c['kind']=='six-hour match'}),
                  original_clock_check=dict(original_clock),
                  verification=[dict(expected=k, verified=v, cases=count)
                                for (k,v),count in sorted(observed.items())],
                  code_sha256=digest(Path(__file__)))
    atomic_json(a.output/"verification.json", result)
    print(f"Saved aggregate verification to {a.output/'verification.json'}",flush=True)


if __name__ == "__main__":
    main()
