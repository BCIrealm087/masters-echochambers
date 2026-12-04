"""Reconcile the pilot or full discovery action frame for source text coverage."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import duckdb
import numpy as np

from m2_repost_coverage import reconcile, rows
from m4_item_overlap import verify_inputs
from m3_reference_score import atomic_json, digest


FRAME_SQL = """
CREATE TEMP TABLE frame AS
SELECT l.*, h.first_author AS source_author, c.resolution, f.group_id,
       s.group_id AS source_group
FROM ledger l LEFT JOIN coverage c USING (post_id)
LEFT JOIN historical h ON c.target=h.target
LEFT JOIN groups f ON l.sharer=f.account
LEFT JOIN groups s ON h.first_author=s.account;
"""

REPOST_LEDGER_SQL = """
SELECT post_id, sharer, target,
       CASE WHEN resolution='unique author' THEN source_author END AS author,
       day, membership, resolution
FROM frame WHERE action_date='in window' AND action_type='confirmed repost'
"""


def reconcile_frame(db, corpus, discovery, window_end, *, holdout=False):
    began = perf_counter()
    window_start = "2022-10-19" if holdout else "2022-10-16"
    reconcile(db, corpus, window_end=window_end, window_start=window_start)
    db.execute(FRAME_SQL)
    db.execute("""
        CREATE TEMP TABLE frozen AS
        SELECT post_id, sharer, target, author, day, membership, resolution
        FROM read_parquet(?) WHERE day>=?::DATE AND day<?::DATE
    """, [str(discovery), window_start, window_end])
    mismatch = db.execute(f"""
        WITH actual AS ({REPOST_LEDGER_SQL}), differences AS (
            (SELECT * FROM actual EXCEPT ALL SELECT * FROM frozen)
            UNION ALL
            (SELECT * FROM frozen EXCEPT ALL SELECT * FROM actual)
        )
        SELECT count(*) FROM differences
    """).fetchone()[0]
    frozen = db.execute("SELECT count(*) FROM frozen").fetchone()[0]
    expected = {"2022-10-17": 3_212_220, "2022-10-19": 6_800_676,
                "2022-10-22": 5_188_313}[window_end]
    if mismatch or frozen != expected:
        raise ValueError(f"Frozen slice mismatch: {frozen} expected rows, {mismatch} differences")
    eligible = db.execute("""
        SELECT count(*) FROM frame WHERE resolution='unique author'
          AND sharer<>source_author AND group_id IS NOT NULL
    """).fetchone()[0]
    counts = rows(db, """
        SELECT day::VARCHAR AS date, action_date, action_type, membership, count(*) AS actions, sum(copies) AS copies,
               count(*) FILTER (WHERE sharer IS NULL) AS unresolved_author,
               count(*) FILTER (WHERE conflicting_times) AS conflicting_times,
               count(*) FILTER (WHERE conflicting_sharers) AS conflicting_sharers,
               count(*) FILTER (WHERE conflicting_targets) AS conflicting_targets
        FROM frame GROUP BY ALL ORDER BY ALL
    """)
    input_flow = rows(db, """
        SELECT count(*) AS stored_copies, count(*) FILTER (WHERE post_id IS NULL) AS invalid_ids,
            count(*) FILTER (WHERE action_day IS NULL AND id_day IS NULL) AS no_usable_clock,
            count(*) FILTER (WHERE in_window(action_day) OR in_window(id_day)) AS seed_copies,
            count(*) FILTER (WHERE (in_window(action_day) OR in_window(id_day))
                AND partition <> strftime(coalesce(action_day, id_day), '%Y_%m_%d')) AS seed_copies_outside_partition
        FROM candidate_copies
    """)[0]
    return dict(window=[window_start, window_end], frozen_actions=frozen, m3_graph_eligible=eligible, frame=counts, input_flow=input_flow,
                seconds=perf_counter() - began)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "discovery", "accounts", "labels", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--end", choices=["2022-10-17", "2022-10-19", "2022-10-22"], default="2022-10-17")
    args = parser.parse_args()
    os.umask(0o077)
    args.work.mkdir(mode=0o700, parents=True, exist_ok=True)
    if args.work.stat().st_mode & 0o077:
        raise ValueError("Work directory must be private")
    holdout = args.end == "2022-10-22"
    freeze = verify_inputs(args.discovery, args.accounts, args.labels, holdout)
    with duckdb.connect(config={"threads": args.threads, "memory_limit": "8GB",
                                "temp_directory": str(args.work / "spill")}) as db:
        db.register("groups", {"account": np.load(args.accounts), "group_id": np.load(args.labels)})
        result = reconcile_frame(db, args.corpus, args.discovery, args.end, holdout=holdout)
        if freeze and result["m3_graph_eligible"] != sum(
                row["eligible"] for row in freeze["primary_margins"]):
            raise ValueError("Eligible action count differs from M3 holdout freeze")
        result.update(duckdb=duckdb.__version__, threads=args.threads,
                      inputs={name: digest(getattr(args, name))
                              for name in ("discovery", "accounts", "labels")})
        atomic_json(args.work / "frame-summary.json", result)
        temporary = args.work / "frame.tmp"
        db.execute("COPY frame TO ? (FORMAT PARQUET)", [str(temporary)])
        temporary.replace(args.work / "frame.parquet")
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
