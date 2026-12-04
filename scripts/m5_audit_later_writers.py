"""Summarize writer coverage and development overlap without reading outcome labels."""
import argparse
from datetime import datetime, timezone
import csv
import json
import os
from pathlib import Path

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json
from m5_measure_text import TEMPLATE_MACRO
from m5_verify_text import clock


def prior_packet_items(root):
    items = {}
    for packet in (root, root / "recheck"):
        keys = json.loads((packet / "crosswalk.json").read_text())["keys"]
        for filename in ("independente.tsv", "calibracao.tsv"):
            file = packet / filename
            if not file.exists():
                continue
            with file.open(encoding="utf-8", newline="") as stream:
                for row in csv.DictReader(stream, delimiter="\t"):
                    ident = keys[row["item"]]
                    value = row["texto_focal"], bool(row["texto_contexto"])
                    if ident in items and items[ident] != value:
                        raise ValueError("Prior item with inconsistent display text")
                    items[ident] = value
    if not items:
        raise ValueError("Empty prior packet inventory")
    return items


def audit(db, later, discovery, packets):
    db.read_parquet(str(later)).create_view("later")
    db.read_parquet(str(discovery)).create_view("development")
    items = prior_packet_items(packets)
    db.execute(TEMPLATE_MACRO)
    db.execute("CREATE TEMP TABLE prior(id UBIGINT, display_text VARCHAR, had_context BOOLEAN)")
    db.executemany("INSERT INTO prior VALUES (?, ?, ?)",
                   [(ident, *value) for ident, value in items.items()])
    contexts = rows(db, """
        SELECT DISTINCT context_id AS id FROM development JOIN prior ON text_id=prior.id
        WHERE had_context AND context_state='context with writer and body' AND context_id IS NOT NULL
    """)
    n_context_items = db.execute("""
        SELECT count(DISTINCT prior.id) FROM development JOIN prior ON text_id=prior.id
        WHERE had_context AND context_state='context with writer and body' AND context_id IS NOT NULL
    """).fetchone()[0]
    if n_context_items != sum(context for _, context in items.values()):
        raise ValueError("Prior context inventory does not reconcile to the display packets")
    start = int(datetime(2022, 10, 19, 3, tzinfo=timezone.utc).timestamp())
    end = start + 3*86400
    prior_use = dict(focal_ids=len(items), displayed_context_ids=len(contexts),
                     later_focal_publications=sum(start <= clock(i) < end for i in items),
                     later_context_publications=sum(start <= clock(r["id"]) < end for r in contexts))
    if prior_use["later_focal_publications"] or prior_use["later_context_publications"]:
        raise ValueError("Later-dated posts appear in earlier development packets")

    db.execute("""
        CREATE TEMP TABLE authored AS
        SELECT *, disposition='available body' AS qualified,
               (action_type='tweeted' OR context_state='context with writer and body') AS context_ok
        FROM later WHERE action_type IN ('tweeted','replied_to','quoted');
        CREATE TEMP TABLE by_writer AS
        SELECT actor_group, day, action_type, membership, sharer, count(*) AS posts,
               count(*) FILTER (WHERE qualified) AS qualifying,
               count(*) FILTER (WHERE qualified AND context_ok) AS context_qualifying
        FROM authored WHERE sharer IS NOT NULL
        GROUP BY GROUPING SETS (
            (actor_group,sharer), (actor_group,day,sharer), (actor_group,action_type,sharer),
            (actor_group,membership,sharer), (actor_group,day,action_type,membership,sharer)
        );
    """)
    coverage = rows(db, """
        SELECT actor_group,day::VARCHAR AS date,action_type,membership,
               count(*) AS observed_writers, sum(posts) AS observed_posts,
               sum(qualifying) AS qualifying_posts, sum(context_qualifying) AS context_posts,
               count(*) FILTER (WHERE qualifying=0) AS zero_qualifying,
               count(*) FILTER (WHERE qualifying=1) AS one_qualifying,
               count(*) FILTER (WHERE qualifying>=2) AS multiple_qualifying,
               count(*) FILTER (WHERE context_qualifying=0) AS zero_context_qualifying,
               count(*) FILTER (WHERE context_qualifying=1) AS one_context_qualifying,
               count(*) FILTER (WHERE context_qualifying>=2) AS multiple_context_qualifying,
               quantile_disc(qualifying,[0.25,0.5,0.75,0.9])
                    FILTER (WHERE qualifying>0) AS qualifying_posts_per_writer_quartiles_and_p90
        FROM by_writer GROUP BY ALL ORDER BY ALL
    """)
    overlap = rows(db, """
        WITH dev_bodies AS (
            SELECT DISTINCT body_digest FROM development WHERE attribution='attributed'
                AND body_digest IS NOT NULL
        ), dev_ids AS (
            SELECT text_id AS id FROM development WHERE text_id IS NOT NULL
            UNION SELECT context_id FROM development WHERE context_id IS NOT NULL
        ), templates AS (
            SELECT DISTINCT sha256(template_text(display_text)) AS template_digest FROM prior
        ), checked AS (
            SELECT a.actor_group, a.action_type, a.sharer, a.qualified,
                   d.body_digest IS NOT NULL AS same_body, i.id IS NOT NULL AS same_id,
                   t.template_digest IS NOT NULL AS packet_template
            FROM authored a LEFT JOIN dev_bodies d USING (body_digest)
            LEFT JOIN dev_ids i ON a.post_id=i.id
            LEFT JOIN templates t USING (template_digest)
        )
        SELECT actor_group,action_type,count(*) AS qualifying_posts,
               count(*) FILTER (WHERE same_id) AS development_id_match,
               count(*) FILTER (WHERE same_body) AS development_body_match,
               count(*) FILTER (WHERE packet_template) AS prior_packet_template_match,
               count(DISTINCT sharer) FILTER (WHERE same_body OR packet_template) AS matching_writers
        FROM checked WHERE qualified
        GROUP BY GROUPING SETS ((actor_group, action_type),(actor_group)) ORDER BY ALL
    """)
    return dict(prior_packet_inventory=prior_use, writer_coverage=coverage, overlap=overlap)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("later", "discovery", "packets", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    with duckdb.connect(config={"threads":4, "memory_limit":"8GB"}) as db:
        atomic_json(args.output, audit(db, args.later, args.discovery, args.packets))
