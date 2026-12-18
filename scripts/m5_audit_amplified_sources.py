"""Audit the amplified sampling frames without opening criticism labels."""
import argparse
import csv
import json
import os
from pathlib import Path

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json, digest
from m5_measure_text import TEMPLATE_MACRO

EXPECTED_EVENTS = {"discovery": 6_764_928, "later": 4_770_214}


def packet_index(root, *, include_amplified=False):
    items, contexts = set(), set()
    directories = [root, root/"recheck", root/"authored-main"]
    if include_amplified:
        directories.append(root/"amplified-reliability")
    for directory in directories:
        crosswalk = json.loads((directory/"crosswalk.json").read_text())
        mapping = crosswalk.get("keys") or {
            r["packet_key"]:r["text_id"] for r in crosswalk["items"]
        }
        seen = set()
        for packet in sorted(directory.glob("*.tsv")):
            if packet.name!="calibracao.tsv" and not packet.name.startswith("independente"):
                continue
            with packet.open(newline="",encoding="utf-8") as stream:
                for row in csv.DictReader(stream,delimiter="\t"):
                    ident = mapping[row["item"]]
                    items.add((ident,row["texto_focal"],bool(row["texto_contexto"])))
                    if row["texto_contexto"]:
                        contexts.add(row["texto_contexto"])
                    seen.add(row["item"])
        if seen!=set(mapping):
            raise ValueError("Displayed packet inventory differs from its crosswalk")
    return sorted(items), sorted(contexts)


def audit(db, inputs, packets, *, include_amplified=False):
    for name, path in inputs.items():
        db.read_parquet(str(path)).create_view(name)
    items, contexts = packet_index(packets, include_amplified=include_amplified)
    db.execute(TEMPLATE_MACRO)
    db.execute("CREATE TEMP TABLE prior(id UBIGINT, body VARCHAR, displayed_context BOOLEAN)")
    db.executemany("INSERT INTO prior VALUES (?,?,?)", items)
    db.execute("CREATE TEMP TABLE context_templates(body VARCHAR)")
    db.executemany("INSERT INTO context_templates VALUES (?)", [(c,) for c in contexts])
    db.execute("""
        CREATE TEMP VIEW evidence AS SELECT * FROM discovery UNION ALL SELECT * FROM later;
        CREATE TEMP TABLE displayed_context_ids AS
        SELECT DISTINCT e.context_id AS id
        FROM evidence e JOIN prior p ON e.text_id=p.id
        WHERE p.displayed_context AND e.context_state='context with writer and body'
          AND e.context_id IS NOT NULL;
        CREATE TEMP TABLE prior_digests AS
        SELECT DISTINCT e.body_digest FROM evidence e SEMI JOIN prior p ON e.text_id=p.id
        WHERE e.body_digest IS NOT NULL;
        CREATE TEMP TABLE prior_templates AS
        SELECT sha256(template_text(body)) AS template_digest FROM prior
        UNION SELECT sha256(template_text(body)) FROM context_templates;
    """)
    output = {}
    for name in inputs:
        expected = EXPECTED_EVENTS[name]
        db.execute(f"""
            CREATE OR REPLACE TEMP TABLE eligible AS
            SELECT * FROM {name}
            WHERE action_type='confirmed repost' AND group_id IS NOT NULL
              AND resolution='unique author' AND sharer<>source_author AND text_id IS NOT NULL;
        """)
        actual = db.execute("SELECT count(*) FROM eligible").fetchone()[0]
        if actual!=expected:
            raise ValueError(f"{name} eligible action total differs from the freeze")
        db.execute("""
            CREATE OR REPLACE TEMP TABLE sources AS
            WITH counted AS (
                SELECT text_id, count(DISTINCT sharer) AS audience,
                       count(*) FILTER (WHERE group_id=0) AS e0,
                       count(*) FILTER (WHERE group_id=3) AS e3,
                       count(*) FILTER (WHERE group_id=0 AND disposition='available body') AS a0,
                       count(*) FILTER (WHERE group_id=3 AND disposition='available body') AS a3,
                       min(text_kind) AS kind, min(body_digest) AS body_digest,
                       min(template_digest) AS template_digest
                FROM eligible GROUP BY text_id HAVING bool_or(group_id IN (0,3))
            ), flagged AS (
                SELECT c.*, CASE WHEN e0>0 AND e3>0 THEN 'shared'
                                 WHEN e0>0 THEN '0 only' ELSE '3 only' END AS sharing,
                       CASE WHEN audience<10 THEN '1–9' WHEN audience<100 THEN '10–99'
                            ELSE '100+' END AS band,
                       EXISTS (SELECT 1 FROM prior WHERE id=c.text_id) AS prior_focal,
                       EXISTS (SELECT 1 FROM displayed_context_ids WHERE id=c.text_id) AS prior_context,
                       EXISTS (SELECT 1 FROM prior_digests d WHERE d.body_digest=c.body_digest) AS prior_exact,
                       EXISTS (SELECT 1 FROM prior_templates t WHERE t.template_digest=c.template_digest) AS prior_template
                FROM counted c
            )
            SELECT *, a0+a3>0 AS available,
                   a0+a3>0 AND NOT (prior_focal OR prior_context OR prior_exact OR prior_template) AS fresh
            FROM flagged;
        """)
        cells = rows(db, """
            SELECT sharing,band,count(*) AS originals,count(*) FILTER (WHERE available) AS available,
                   count(*) FILTER (WHERE fresh) AS fresh,
                   count(*) FILTER (WHERE available AND prior_focal) AS prior_focal_available,
                   count(*) FILTER (WHERE available AND prior_context) AS prior_context_available,
                   count(*) FILTER (WHERE available AND prior_exact) AS prior_exact_available,
                   count(*) FILTER (WHERE available AND prior_template) AS prior_template_available,
                   sum(e0) AS events_0,sum(e3) AS events_3,
                   sum(a0) AS available_events_0,sum(a3) AS available_events_3,
                   coalesce(sum(a0) FILTER (WHERE fresh),0) AS fresh_events_0,
                   coalesce(sum(a3) FILTER (WHERE fresh),0) AS fresh_events_3
            FROM sources GROUP BY ALL ORDER BY ALL
        """)
        concentration = {}
        for group in (0,3):
            concentration[str(group)] = rows(db,f"""
                WITH restricted AS (
                    SELECT text_id,'full' AS frame,e{group} AS events FROM sources WHERE e{group}>0
                    UNION ALL
                    SELECT text_id,'available',a{group} FROM sources WHERE a{group}>0
                    UNION ALL
                    SELECT text_id,'fresh',a{group} FROM sources WHERE a{group}>0 AND fresh
                    UNION ALL
                    SELECT text_id,'unavailable',e{group}-a{group}
                    FROM sources WHERE e{group}>a{group}
                ), ranked AS (
                    SELECT *,row_number() OVER (PARTITION BY frame ORDER BY events DESC,text_id) AS rank,
                           count(*) OVER (PARTITION BY frame) AS n
                    FROM restricted
                )
                SELECT frame,count(*) AS originals,sum(events) AS events,
                       max(events) AS largest_original_events,
                       sum(events) FILTER (WHERE rank<=5) AS top_five_events,
                       sum(events) FILTER (WHERE rank<=25) AS top_25_events,
                       sum(events) FILTER (WHERE rank<=ceil(n*.01)) AS top_one_percent_events,
                       sum(events)::DOUBLE^2/sum(events::DOUBLE^2) AS event_weight_equivalent_originals
                FROM ranked GROUP BY frame ORDER BY frame
            """)
        channels = rows(db, """
            SELECT actor_group,coalesce(text_kind,'unresolved') AS source_type,context_state,disposition,
                   count(*) AS events,count(DISTINCT text_id) AS originals
            FROM eligible WHERE group_id IN (0,3)
            GROUP BY ALL ORDER BY ALL
        """)
        output[name] = dict(eligible_assigned_events=actual,cells=cells,
                            concentration=concentration,source_diagnostics=channels)
    inventory = rows(db, """
        SELECT (SELECT count(DISTINCT id) FROM prior) AS focal_ids,
               (SELECT count(*) FROM displayed_context_ids) AS linked_displayed_context_ids,
               (SELECT count(*) FROM prior_digests) AS raw_focal_digests,
               (SELECT count(*) FROM context_templates) AS distinct_displayed_context_bodies
    """)[0]
    return dict(prior_inventory=inventory,windows=output,
                evidence_sha256={name:digest(path) for name,path in inputs.items()})


def verify_rebuild(path, report_prefix):
    reports = Path(__file__).resolve().parents[1] / "docs" / "reports"
    comparisons = (
        ("frame-summary.json", f"{report_prefix}-frame.json",
         ("window","frozen_actions","m3_graph_eligible","frame","input_flow","inputs")),
        ("text-summary.json", f"{report_prefix}-aggregates.json",
         ("coverage","attrition","diagnostics","audience")),
    )
    for local, archive, fields in comparisons:
        current = json.loads((path.parent/local).read_text())
        reference = reports/archive
        if not reference.exists() and local=="text-summary.json":
            continue
        frozen = json.loads(reference.read_text())
        if any(current[field]!=frozen[field] for field in fields):
            raise ValueError(f"Rebuild differs from the archive for {local}")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("discovery","later","packets","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    verify_rebuild(args.discovery, "m5-text-coverage-discovery")
    verify_rebuild(args.later, "m5-later-window")
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB"}) as db:
        result = audit(db, {"discovery":args.discovery,"later":args.later},args.packets)
    atomic_json(args.output,result)
