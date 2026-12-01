"""Extract the binary sharer–original graph and report frozen-group overlap."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import duckdb
import numpy as np

from m3_holdout import REPORTS, verify_frozen
from m3_reference_score import atomic_json, digest


def verify_inputs(ledger, accounts, labels, holdout):
    if not holdout:
        verify_frozen(ledger, accounts, labels)
        return None
    discovery = REPORTS / "m3-discovery-freeze.json"
    freeze = json.loads((REPORTS / "m3-evaluation-freeze.json").read_text())
    primary = json.loads(discovery.read_text())["grids"]["leiden-weighted"]
    for path, expected in (
        (ledger, freeze["holdout_ledger_sha256"]),
        (discovery, freeze["discovery_freeze_sha256"]),
        (accounts, primary["accounts_sha256"]),
        (labels, primary["partition_sha256"]),
    ):
        if digest(path) != expected:
            raise ValueError(f"Frozen input fingerprint mismatch: {path}")
    return freeze


def export(ledger, accounts_path, labels_path, output, holdout=False):
    freeze = verify_inputs(ledger, accounts_path, labels_path, holdout)
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    began = perf_counter()
    accounts, labels = np.load(accounts_path), np.load(labels_path)
    # Use the two largest frozen groups by account count, then canonical label.
    sizes = np.bincount(labels)
    ranked = np.lexsort((np.arange(len(sizes)), -sizes))
    focal_a, focal_b = map(int, ranked[:2])
    ids_hash = digest(accounts_path)
    membership_hash = digest(labels_path)
    with duckdb.connect(config={"threads":4, "memory_limit":"6GB",
                                "temp_directory":str(output.resolve())}) as db:
        db.register("membership", {"account": accounts,
                    "side": np.where(labels == focal_a, 1, np.where(labels == focal_b, 2, 0))})
        db.execute("""
            CREATE TEMP TABLE eligible AS
            SELECT e.day, e.membership, e.sharer, e.target, m.side
            FROM read_parquet(?) e JOIN membership m ON e.sharer = m.account
            WHERE e.author <> e.sharer AND e.target IS NOT NULL AND e.membership <> 'unknown'
        """, [str(ledger)])
        margins = []
        if freeze:
            margins = db.execute("""
                SELECT day::VARCHAR, membership, count(*) FROM eligible GROUP BY 1, 2 ORDER BY 1, 2
            """).fetchall()
            expected = [(row["day"], row["context"], row["eligible"])
                        for row in freeze["primary_margins"]]
            if margins != sorted(expected) or (focal_a, focal_b) != (0, 3):
                raise ValueError("Holdout coverage or focal groups disagree with the freeze")
        db.execute("""
            CREATE TEMP TABLE binary_edges AS
            SELECT sharer, target, side, count(*) AS actions
            FROM eligible GROUP BY sharer, target, side;
            CREATE TEMP TABLE items AS
            SELECT target, bool_or(side=1) AS a, bool_or(side=2) AS b, count(*) AS audience,
                   sum(actions)::BIGINT AS actions
            FROM binary_edges GROUP BY target;
        """)
        n, n_a, n_b, both, shared_audience = db.execute("""
            SELECT count(*), count(*) FILTER (WHERE a), count(*) FILTER (WHERE b),
                count(*) FILTER (WHERE a AND b), sum(audience) FILTER (WHERE a AND b)
            FROM items
        """).fetchone()
        action_counts = dict(db.execute(
            "SELECT side, count(*) FROM eligible GROUP BY side ORDER BY side").fetchall())
        edge_counts = dict(db.execute(
            "SELECT side, count(*) FROM binary_edges GROUP BY side ORDER BY side").fetchall())
        rooms = db.execute("""
            SELECT CASE WHEN audience=1 THEN '1' WHEN audience<10 THEN '2–9'
                        WHEN audience<100 THEN '10–99' ELSE '100+' END AS audience_band,
                   count(*), count(*) FILTER (WHERE a), count(*) FILTER (WHERE b),
                   count(*) FILTER (WHERE a AND b)
            FROM items GROUP BY 1 ORDER BY min(audience)
        """).fetchall()
        encoded = db.execute("""
            WITH sharers AS (
              SELECT sharer, (row_number() OVER (ORDER BY sharer) - 1)::UINTEGER AS src
              FROM (SELECT DISTINCT sharer FROM binary_edges)
            ), ids AS (
              SELECT target, (row_number() OVER (ORDER BY target) - 1)::UINTEGER AS dst
              FROM items
            )
            SELECT s.src, i.dst, e.side::UINTEGER AS side
            FROM binary_edges e JOIN sharers s USING (sharer) JOIN ids i USING (target)
            ORDER BY s.src, i.dst
        """).fetchnumpy()
    union = n_a+n_b-both
    path = output/"binary-graph.bin"
    temp = path.with_suffix(".tmp")
    src, dst, side = (encoded[key] for key in ("src","dst","side"))
    with temp.open("wb") as stream:
        np.asarray([len(src), int(src.max())+1, n], dtype="<u8").tofile(stream)
        for col in (src, dst, side):
            np.asarray(col, dtype="<u4").tofile(stream)
    temp.replace(path)
    summary = dict(focal_groups=[focal_a,focal_b], focal_accounts=[int(sizes[focal_a]),
                   int(sizes[focal_b])], eligible_actions=sum(action_counts.values()),
                   binary_edges=len(src), sharers=int(src.max())+1, originals=n,
                   actions_by_side=action_counts, edges_by_side=edge_counts,
                   repertoire_sizes=[n_a,n_b], overlap=both, union=union,
                   jaccard=both/union, fractions_shared=[both/n_a,both/n_b],
                   binary_edges_to_shared_items=shared_audience,
                   audience_bands=[dict(audience_band=band, originals=total,
                   in_a=a, in_b=b, shared=overlap) for band,total,a,b,overlap in rooms],
                   seconds=perf_counter()-began, duckdb=duckdb.__version__, threads=4,
                   discovery_sha256=digest(ledger), accounts_sha256=ids_hash,
                   membership_sha256=membership_hash, graph_sha256=digest(path),
                   extractor_sha256=digest(Path(__file__)))
    if freeze:
        summary["eligible_by_day_query"] = margins
    atomic_json(output/"observed.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("ledger", "accounts", "labels", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--holdout", action="store_true")
    args = parser.parse_args()
    result = export(args.ledger, args.accounts, args.labels, args.output, args.holdout)
    print(json.dumps(result,indent=2,allow_nan=False))
