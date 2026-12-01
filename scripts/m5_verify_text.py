"""Independently check a private sample of M5 action and source records."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from time import perf_counter
from unicodedata import category

import duckdb
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from m2_repost_coverage import rows
from m3_reference_score import atomic_json


CONTEXTS = {"query_lula", "query_bolsonaro", "retweets_query_lula", "retweets_query_bolsonaro"}
FIELDS = ["id", "type", "author_id", "created_at", "text", "hashtags",
          "hashtags_count", "lang", "referenced_tweet_id"]


def packet(db, work):
    db.read_parquet(str(work / "channel-evidence.parquet")).create_view("channels")
    return rows(db, """
        WITH candidates AS (
            SELECT *, sha256('20261201:' || post_id::VARCHAR || ':' || actor_group) AS shuffle,
                   CASE WHEN action_type='confirmed repost' THEN coalesce(text_id,post_id)
                        ELSE post_id END AS unit_id
            FROM channels
        ), distinct_units AS (
            SELECT * FROM candidates QUALIFY row_number() OVER
              (PARTITION BY day,actor_group,action_type,unit_id ORDER BY shuffle)=1
        ), ranked AS (
            SELECT *, row_number() OVER
              (PARTITION BY day,actor_group,action_type,membership ORDER BY shuffle) AS query_rank
            FROM distinct_units
        ), routine AS (
            SELECT post_id, 'routine' AS sample FROM ranked
            WHERE actor_group IN ('0','3') QUALIFY row_number() OVER
              (PARTITION BY day,actor_group,action_type ORDER BY (query_rank=1) DESC, shuffle)<=10
        ), outside AS (
            SELECT post_id, 'outside focal groups' AS sample FROM ranked WHERE actor_group NOT IN ('0','3')
            QUALIFY row_number() OVER (PARTITION BY day,action_type ORDER BY shuffle)=1
        ), issues AS (
            SELECT post_id, issue AS sample FROM candidates CROSS JOIN LATERAL (VALUES
              (CASE WHEN copies>1 THEN 'duplicate copies' END),
              (CASE WHEN attribution IN ('source absent','source ID unavailable') THEN attribution END),
              (CASE WHEN context_state IN ('context record absent','combined roles unresolved')
                     THEN context_state END),
              (CASE WHEN text_state IN ('possible truncation','conflicting body') THEN text_state END),
              (CASE WHEN tag_state IN ('inconsistent or unparsed','conflicting tags') THEN tag_state END),
              (CASE WHEN resolution='conflicting authors' THEN resolution END)
            ) AS issue_list(issue) WHERE issue IS NOT NULL
            QUALIFY row_number() OVER (PARTITION BY day,issue ORDER BY shuffle)<=5
        ), chosen AS (
            SELECT * FROM routine UNION ALL SELECT * FROM outside UNION ALL SELECT * FROM issues
        )
        SELECT c.day::VARCHAR AS date, c.post_id, c.text_id, c.context_id, c.sharer, c.writer, c.action_type, c.membership,
               c.text_state, c.body_digest, c.attribution, c.languages, c.lang,
               c.tag_state, c.context_state, c.actor_group, chosen.sample
        FROM chosen JOIN candidates c USING(post_id) ORDER BY chosen.sample,c.post_id
    """)


def retrieve(corpus, ids):
    wanted = pa.array(sorted(map(str, ids)), type=pa.string())
    observed = defaultdict(list)
    for path in sorted((corpus / "tweets").glob("*/*.parquet")):
        file = pq.ParquetFile(path)
        if not file.metadata.num_rows:
            continue
        for group in range(file.num_row_groups):
            values = file.read_row_group(group, columns=["id"], use_threads=False)["id"]
            present = pc.is_in(values, value_set=wanted)
            if not pc.any(present).as_py():
                continue
            for record in file.read_row_group(group, columns=FIELDS, use_threads=False).filter(present).to_pylist():
                observed[int(record["id"])].append((path.parent.name, record))
    return observed


def body_state(records):
    if not records:
        return None
    bodies = {r["text"] for r in records if r["text"] and r["text"].strip()}
    if len(bodies) > 1:
        return "conflicting body"
    if not bodies:
        return "null body" if all(r["text"] is None for r in records) else "blank body"
    body = next(iter(bodies))
    if re.fullmatch(r"(https?://[^\s]+\s*)+", body.strip()):
        return "URL-only body"
    return "possible truncation" if body.rstrip().endswith(("…", "...")) else "available body"


def tags_state(records):
    if not records:
        return None
    values = set()
    invalid = False
    for record in records:
        tags, count = record["hashtags"], record["hashtags_count"]
        if tags is None and count is None:
            continue
        if count == 0 and not (tags or "").strip():
            values.add("")
            continue
        parts = [part.strip().removeprefix("#") for part in (tags or "").split(",")]
        if count != len(parts) or any(not part or any(
                char != "_" and category(char)[0] not in "LMN" for char in part) for part in parts):
            invalid = True
        else:
            values.add(tags)
    if len(values) > 1:
        return "conflicting tags"
    if invalid:
        return "inconsistent or unparsed"
    if not values:
        return "missing tags"
    return "verified zero" if "" in values else "parsed tags"


def seconds(text):
    normalized = re.sub(r"([+-]\d{2})$", r"\1:00", text.replace("Z", "+00:00"))
    try:
        stamp = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.timestamp()


def clock(post_id):
    return ((post_id >> 22) + 1288834974657) // 1000


def verify(work, corpus):
    began = perf_counter()
    with duckdb.connect(config={"threads": 2}) as db:
        sample = packet(db, work)
    if not sample:
        raise ValueError("Verification packet is empty")
    ids = {row[key] for row in sample for key in ("post_id","text_id","context_id")
           if row[key] is not None}
    raw = retrieve(corpus, ids)
    issues = Counter()
    dates = Counter()
    differences = []
    checked = set()
    for row in sample:
        post_id = row["post_id"]
        issues[row["sample"]] += 1
        if post_id in checked:
            continue
        checked.add(post_id)
        dates[row["date"]] += 1
        action = [(folder, r) for folder, r in raw[post_id] if folder in CONTEXTS]
        source = [r for _, r in raw[row["text_id"]]]
        contexts = {folder.rsplit("_", 1)[-1] for folder, _ in action}
        expected_query = {"lula","bolsonaro"} if row["membership"]=="both" else {
            row["membership"].split()[0].lower()}
        authors = {int(r["author_id"]) for _,r in action if r["author_id"] and r["author_id"].isdigit()}
        kind = "retweeted" if row["action_type"]=="confirmed repost" else row["action_type"]
        types = {r["type"] for _,r in action if r["type"]}
        start = int(datetime.fromisoformat(row["date"] + "T03:00:00+00:00").timestamp())
        stamps = set()
        for _, record in action:
            if record["created_at"]:
                stamp = seconds(record["created_at"])
                if stamp is not None:
                    stamps.add(stamp)
        checks = {
            "provenance": contexts==expected_query, "type": types=={kind},
            "action author": authors==({row["sharer"]} if row["sharer"] else set()),
            "date": start <= clock(post_id) < start+86400 and stamps=={clock(post_id)},
            "body": body_state(source)==row["text_state"],
            "hashtags": tags_state(source)==row["tag_state"],
            "language": len({r["lang"] for r in source if r["lang"] is not None})==(row["languages"] or 0),
        }
        bodies = {r["text"] for r in source if r["text"] and r["text"].strip()}
        body_digest = sha256(next(iter(bodies)).encode()).hexdigest() if len(bodies)==1 else None
        checks["exact body"] = body_digest==row["body_digest"]
        if row["attribution"]=="attributed":
            writers = {int(r["author_id"]) for r in source if r["author_id"] and r["author_id"].isdigit()}
            checks["writer"] = writers=={row["writer"]}
        source_types = {r["type"] for r in source if r["type"] is not None}
        if len(source_types)==1 and source_types <= {"quoted", "replied_to"}:
            refs = {r["referenced_tweet_id"] for r in source if r["referenced_tweet_id"] is not None}
            if len(refs)==1:
                ref = next(iter(refs))
                if ref.isascii() and ref.isdecimal():
                    checks["context ID"] = row["context_id"]==int(ref)
                    checks["context found"] = bool(raw[int(ref)]) == (
                        row["context_state"] != "context record absent")
        if kind=="retweeted":
            references = {r["referenced_tweet_id"] for _,r in action if r["referenced_tweet_id"]}
            if row["text_id"] is not None:
                checks["repost source"] = references=={str(row["text_id"])}
        for check, passed in checks.items():
            if not passed:
                differences.append({"post_id":post_id, "check":check})
    atomic_json(work/"verification-private.json", differences)
    output = dict(packet_rows=len(sample), distinct_actions=len(checked), requested_ids=len(ids),
                  classes=dict(issues), distinct_by_date=dict(dates), discrepancies=dict(Counter(d["check"] for d in differences)),
                  seconds=perf_counter()-began, pyarrow=pa.__version__)
    atomic_json(work/"verification.json", output)
    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    verify(args.work, args.corpus)
