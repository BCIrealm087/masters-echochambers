"""Audit the discovery draw and compare its reader-specific estimates with evaluation."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import NormalDist

import duckdb

from m3_reference_score import digest
from m5_audit_amplified_sources import verify_rebuild
from m5_check_amplified_adjudication import check, load_export, verify_reader_exports
from m5_estimate_amplified_later import CANDIDATES, GROUPS, compare, require
from m5_prepare_amplified_reliability import draw, REPORTS, AUDIT


def audit_samples(discovery, later, root):
    verify_rebuild(discovery, "m5-text-coverage-discovery")
    verify_rebuild(later, "m5-later-window")
    packet = root / "amplified-reliability"
    manifest = json.loads((packet / "manifest.json").read_text())
    rows = json.loads((packet / "crosswalk.json").read_text())["items"]
    with duckdb.connect(config={"threads": 4, "memory_limit": "8GB"}) as db:
        rebuilt, _ = draw(db, discovery, later, root, rebuilt=True)
        counts = dict(db.execute("SELECT text_id, [a0, a3] FROM sources WHERE fresh").fetchall())
        top = db.execute("""
            SELECT count(*), sum(a0), sum(a3)
            FROM sources
            WHERE text_id IN (
                (SELECT text_id FROM sources WHERE fresh AND a0>0 ORDER BY a0 DESC,text_id LIMIT 30)
                UNION
                (SELECT text_id FROM sources WHERE fresh AND a3>0 ORDER BY a3 DESC,text_id LIMIT 30)
            )
        """).fetchone()
        totals = {}
        for g in GROUPS:
            totals[g] = db.execute(f"""
                SELECT count(*) FILTER (WHERE e{g}>0),
                       count(*) FILTER (WHERE fresh AND a{g}>0),
                       sum(e{g}), sum(a{g}) FILTER (WHERE fresh)
                FROM sources
            """).fetchone()
    reconstructed = {r["text_id"]: r for r in rebuilt}
    require(len(rows) == len(reconstructed) == 270
            and {r["text_id"] for r in rows} == reconstructed.keys(), "Discovery draw mismatch")
    allocation = {(r["sharing"], r["band"]): (r["fresh"], r["sample"])
                  for r in manifest["allocation"]}
    require(Counter((r["sharing"], r["band"]) for r in rows)
            == {k: n for k, (_, n) in allocation.items()}, "Discovery allocation mismatch")
    for r in rows:
        original = reconstructed[r["text_id"]]
        require(all(r[k] == v for k, v in original.items()), "Discovery source record changed")
        population, sample = allocation[r["sharing"], r["band"]]
        require(population == r["fresh_cell"] and sample / population == r["inclusion_probability"],
                "Discovery inclusion probability changed")
        r["a0"], r["a3"] = counts[r["text_id"]]
        r["certainty"] = False
    for name, sha in manifest["reader_file_sha256"].items():
        require(digest(packet / name) == sha, "Frozen reader file changed")
    exports = packet / "submissions/m19"
    review = check(packet, exports)
    verification = verify_reader_exports(packet, exports, packet / "respostas")
    require(all(not v["label_mismatches"] and not v["source_mismatches"]
                for v in verification.values()), "Discovery reader files differ from frozen records")
    decisions = load_export(exports / "decisions.tsv")
    return rows, allocation, totals, top, review, decisions


def analyze(discovery, later, root, later_results):
    rows, allocation, totals, top, review, decisions = audit_samples(discovery, later, root)
    evaluation = json.loads(later_results.read_text())
    estimates = {}
    # Within each reader, cover eight window-by-contrast intervals jointly.
    z = NormalDist().inv_cdf(1 - .05 / 16)
    for candidate in CANDIDATES:
        estimates[candidate] = {}
        for who in ("A", "B"):
            labels = {k: row[f"original_{who}"] for (k, c), row in decisions.items()
                      if c == candidate}
            estimates[candidate][who] = {}
            for index, measure in enumerate(("originals", "events")):
                earlier = compare(rows, labels, allocation,
                                  {g: totals[g][2*index:2*index+2] for g in GROUPS}, measure, False)
                first = earlier["contrasts"]["determinate"]
                second = evaluation["estimates"][candidate][who][measure]["all"]["contrasts"]["determinate"]
                change = second["estimate"] - first["estimate"]
                # Subtract the opposite window interval endpoints without assuming independence.
                radius = z * (first["se"] + second["se"])
                estimates[candidate][who][measure] = dict(
                    discovery=earlier,
                    later_determinate=second,
                    change_determinate=dict(estimate=change, interval=[change-radius, change+radius]))
    return dict(estimates=estimates, discovery_balanced_agreement=review["scores"]["balanced"],
                discovery_dispositions=review["dispositions"],
                discovery_top_union=dict(originals=top[0], events_0=top[1], events_3=top[2]),
                input_sha256=dict(discovery_evidence=digest(discovery), later_evidence=digest(later),
                                  later_results=digest(later_results), source_audit=digest(REPORTS / AUDIT)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("discovery", "later", "root", "later_results", "output"):
        parser.add_argument(name, type=Path)
    cfg = parser.parse_args()
    cfg.output.write_text(json.dumps(analyze(cfg.discovery, cfg.later, cfg.root, cfg.later_results),
                                     indent=2) + "\n")
