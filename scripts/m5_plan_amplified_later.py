"""Measure later-window sampling precision without opening any ratings."""
import argparse
import json
from math import sqrt
from pathlib import Path
from statistics import NormalDist

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json, digest
from m5_audit_amplified_sources import audit, verify_rebuild

REPORTS = Path(__file__).resolve().parents[1] / "docs" / "reports"


def plan(db, discovery, later, packet, *, rebuilt=False):
    # Work from the same two evidence snapshots as the source audit.
    archived = json.loads((REPORTS/"m5-amplified-source-audit.json").read_text())
    inputs = {"discovery":discovery,"later":later}
    if {k:digest(v) for k,v in inputs.items()}!=archived["evidence_sha256"]:
        if not rebuilt:
            raise ValueError("Evidence hashes differ from audited inputs")
        verify_rebuild(discovery, "m5-text-coverage-discovery")
        verify_rebuild(later, "m5-later-window")
    refreshed = audit(db,inputs,packet,include_amplified=True)
    db.execute("""
        CREATE TEMP TABLE certainty AS
        WITH eligible_fresh AS (SELECT * FROM sources WHERE fresh)
        SELECT text_id FROM (
            (SELECT text_id FROM eligible_fresh WHERE a0>0 ORDER BY a0 DESC,text_id LIMIT 30)
            UNION
            (SELECT text_id FROM eligible_fresh WHERE a3>0 ORDER BY a3 DESC,text_id LIMIT 30)
        );
    """)
    certainty = rows(db,"""
        SELECT count(*) AS originals,sum(a0) AS events_0,sum(a3) AS events_3,
               count(*) FILTER (WHERE a0>0) AS originals_0,
               count(*) FILTER (WHERE a3>0) AS originals_3
        FROM sources SEMI JOIN certainty USING(text_id)
    """)[0]
    denominators = rows(db,"""
        SELECT count(*) FILTER (WHERE e0>0) AS originals_0,
               count(*) FILTER (WHERE e3>0) AS originals_3,
               sum(e0) AS events_0,sum(e3) AS events_3,
               count(*) FILTER (WHERE fresh AND a0>0) AS fresh_originals_0,
               count(*) FILTER (WHERE fresh AND a3>0) AS fresh_originals_3,
               sum(a0) FILTER (WHERE fresh) AS fresh_events_0,
               sum(a3) FILTER (WHERE fresh) AS fresh_events_3
        FROM sources
    """)[0]
    d = denominators
    db.execute("""
        CREATE TEMP TABLE denominators AS
        SELECT ? AS o0, ? AS o3, ? AS w0, ? AS w3
    """, [d["fresh_originals_0"], d["fresh_originals_3"], d["fresh_events_0"], d["fresh_events_3"]])
    cells = rows(db,"""
        SELECT sharing,band,count(*) AS n,
               sum((a0>0)::INT/o0-(a3>0)::INT/o3) AS breadth_sum,
               sum(pow((a0>0)::INT/o0-(a3>0)::INT/o3,2)) AS breadth_sq,
               sum(a0/w0-a3/w3) AS volume_sum,
               sum(pow(a0/w0-a3/w3,2)) AS volume_sq
        FROM sources ANTI JOIN certainty USING(text_id)
        CROSS JOIN denominators
        WHERE fresh GROUP BY ALL ORDER BY ALL
    """)
    z = NormalDist().inv_cdf(1-.05/(2*4))

    def option(draws, name):
        bounds = {}
        scenarios = {str(rate): {} for rate in (.2,.5)}
        for metric in ("breadth","volume"):
            variance = sum(r["n"]**2*(1-k/r["n"])*r[metric+"_sq"]/(k*(r["n"]-1))
                           for r,k in zip(cells,draws) if r["n"]>1)
            bounds[metric] = z*sqrt(variance)
            for rate in (.2,.5):
                expected_variance = 0.0
                for r,k in zip(cells,draws):
                    n = r["n"]
                    if n<=1:
                        continue
                    sq = r[metric+"_sq"]
                    centered = max(0.0,sq-r[metric+"_sum"]**2/n)
                    expected_s2 = rate*(1-rate)*sq/n + rate**2*centered/(n-1)
                    expected_variance += n**2*(1-k/n)*expected_s2/k
                scenarios[str(rate)][metric] = z*sqrt(expected_variance)
        return dict(name=name,total=certainty["originals"]+sum(draws),
                    allocation=[dict(sharing=r["sharing"],band=r["band"],population=r["n"],draw=k)
                                for r,k in zip(cells,draws)],
                    conservative_halfwidth=bounds,working_halfwidth=scenarios)

    options = [option([90 if r["band"]=="100+" else 45 for r in cells],"audience quotas")]
    for budget in (420,600,780):
        draws = [min(r["n"],20) for r in cells]
        while sum(draws)<budget-certainty["originals"]:
            index = max((i for i,r in enumerate(cells) if draws[i]<r["n"]),
                key=lambda i: cells[i]["n"]**2*(cells[i]["breadth_sq"]+cells[i]["volume_sq"])
                              /((cells[i]["n"]-1)*draws[i]*(draws[i]+1)))
            draws[index] += 1
        options.append(option(draws,f"variance allocation {budget}"))
    return dict(refreshed_audit=refreshed,certainty=certainty,denominators=denominators,options=options)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("discovery","later","packet","output"):
        parser.add_argument(field,type=Path)
    args = parser.parse_args()
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB"}) as db:
        atomic_json(args.output,plan(db,args.discovery,args.later,args.packet))
