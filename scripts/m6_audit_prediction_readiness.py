"""Audit coverage for a new source-choice window without fitting or scoring models."""
import argparse
from pathlib import Path
from time import perf_counter

import duckdb
import numpy as np

from m2_repost_coverage import reconcile, rows
from m3_reference_score import atomic_json, digest
from m4_item_overlap import verify_inputs
from m5_audit_amplified_sources import verify_rebuild

START, END = "2022-10-22", "2022-10-25"


def audit(corpus, discovery, development, ledger, accounts, labels, output):
    began = perf_counter()
    verify_inputs(ledger, accounts, labels, True)
    verify_rebuild(discovery, "m5-text-coverage-discovery")
    verify_rebuild(development, "m5-later-window")
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with duckdb.connect(config={"threads": 4, "memory_limit": "8GB",
                                "temp_directory": str(output.parent / "spill")}) as db:
        db.register("groups", {"account": np.load(accounts), "group_id": np.load(labels)})
        reconcile(db, corpus, window_start=START, window_end=END)
        db.execute("""
            CREATE TEMP TABLE development AS
            SELECT * FROM read_parquet([?, ?]);
        """, [str(discovery), str(development)])
        db.execute("""
            CREATE TEMP TABLE past_profiles AS
            SELECT writer AS account, count(DISTINCT text_id) AS posts
            FROM development
            WHERE action_type IN ('tweeted','replied_to','quoted')
              AND disposition='available body'
              AND day >= DATE '2022-10-16' AND day < DATE '2022-10-22'
            GROUP BY writer;
            CREATE TEMP TABLE past_ties AS
            SELECT sharer, source_author
            FROM development
            WHERE action_type='confirmed repost' AND group_id IS NOT NULL
              AND resolution='unique author' AND sharer<>source_author
              AND day >= DATE '2022-10-16' AND day < DATE '2022-10-22'
            GROUP BY ALL;
            CREATE TEMP TABLE past_authors AS SELECT DISTINCT source_author FROM past_ties;
            CREATE TEMP TABLE coverage_flags AS
            SELECT c.day,c.membership,g.group_id,c.resolution,c.copies,
                   c.sharer,h.first_author AS author,
                   coalesce(c.resolution='unique author' AND c.sharer<>h.first_author
                            AND g.group_id IS NOT NULL AND c.membership<>'unknown',false) AS eligible,
                   p.account IS NOT NULL AND q.account IS NOT NULL AS profiles,
                   coalesce(p.posts>=3 AND q.posts>=3,false) AS profiles_three,
                   a.source_author IS NOT NULL AS known_author,
                   t.sharer IS NOT NULL AS prior_tie
            FROM coverage c
            LEFT JOIN historical h ON c.target=h.target
            LEFT JOIN groups g ON c.sharer=g.account
            LEFT JOIN past_profiles p ON c.sharer=p.account
            LEFT JOIN past_profiles q ON h.first_author=q.account
            LEFT JOIN past_authors a ON h.first_author=a.source_author
            LEFT JOIN past_ties t ON c.sharer=t.sharer AND h.first_author=t.source_author;
        """)
        totals = rows(db, """
            SELECT day::VARCHAR AS date,membership,count(*) AS reposts,sum(copies) AS copies,
                   count(*) FILTER (WHERE resolution='unique author') AS resolved,
                   count(*) FILTER (WHERE group_id IS NOT NULL) AS assigned_sharer,
                   count(*) FILTER (WHERE eligible) AS eligible,
                   count(*) FILTER (WHERE eligible AND known_author) AS known_author,
                   count(*) FILTER (WHERE eligible AND known_author AND profiles) AS common_one,
                   count(*) FILTER (WHERE eligible AND known_author AND profiles_three) AS common_three,
                   count(*) FILTER (WHERE eligible AND known_author AND profiles_three
                                     AND NOT prior_tie) AS common_three_unseen
            FROM coverage_flags GROUP BY GROUPING SETS ((day,membership),(day),())
            ORDER BY day,membership
        """)
        focal = rows(db, """
            SELECT group_id,count(*) AS eligible,
                   count(*) FILTER (WHERE known_author AND profiles_three) AS common_three,
                   count(DISTINCT sharer) FILTER (WHERE known_author AND profiles_three) AS matched_sharers,
                   count(DISTINCT author) FILTER (WHERE known_author AND profiles_three) AS matched_authors,
                   count(*) FILTER (WHERE known_author AND profiles_three
                                     AND NOT prior_tie) AS common_three_unseen
            FROM coverage_flags WHERE eligible AND group_id IN (0,3) GROUP BY ALL ORDER BY group_id
        """)
        support = rows(db, """
            SELECT count(*) AS known_authors,
                   count(*) FILTER (WHERE posts>=1) AS profile_one,
                   count(*) FILTER (WHERE posts>=3) AS profile_three
            FROM past_authors a LEFT JOIN past_profiles p ON a.source_author=p.account
        """)[0]
    atomic_json(output, dict(window=[START, END], training_profile_window=["2022-10-16", START],
                             duckdb=duckdb.__version__, threads=4, totals=totals,
                             focal=focal, prior_author_support=support,
                             sha256={name: digest(path) for name, path in (
                                 ("discovery_evidence", discovery), ("development_evidence", development),
                                 ("holdout_ledger", ledger), ("accounts", accounts), ("labels", labels))},
                             seconds=perf_counter()-began))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "discovery", "development", "ledger", "accounts", "labels", "output"):
        parser.add_argument(name, type=Path)
    audit(**vars(parser.parse_args()))
