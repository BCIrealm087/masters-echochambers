"""Export daily graphs and combine their independently sampled repertoires."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

import duckdb
import numpy as np

from m4_item_overlap import verify_inputs
from m3_reference_score import atomic_json, digest
from m4_review_overlap import review


def export(ledger, accounts, labels, observed, tmp, holdout, by_query):
    freeze = verify_inputs(ledger, accounts, labels, holdout)
    if freeze and (observed["discovery_sha256"] != freeze["holdout_ledger_sha256"]
                   or observed["focal_groups"] != [0, 3]):
        raise ValueError("Observed graph does not match the registered holdout")
    context = "e.membership" if by_query else "'all'"
    a, b = observed["focal_groups"]
    groups = np.load(labels)
    with duckdb.connect(config={"threads": 4, "memory_limit": "6GB",
                                "temp_directory": str(tmp)}) as db:
        db.register("membership", {"account": np.load(accounts),
                    "side": np.where(groups == a, 1, np.where(groups == b, 2, 0))})
        db.execute(f"""
            CREATE TEMP TABLE edges AS
            SELECT DISTINCT day, {context} AS context, sharer, target, side
            FROM read_parquet(?) e JOIN membership m ON e.sharer = m.account
            WHERE e.author <> e.sharer AND e.target IS NOT NULL AND e.membership <> 'unknown'
        """, [str(ledger)])
        db.execute("""
            CREATE TEMP TABLE originals AS
            SELECT target, (row_number() OVER (ORDER BY target)-1)::UINTEGER AS dst, audience
            FROM (SELECT target, count(DISTINCT sharer) AS audience FROM edges GROUP BY target);
        """)
        if db.execute("SELECT sum(audience) FROM originals").fetchone()[0] != observed["binary_edges"]:
            raise ValueError("Pooled link count does not reconcile")
        audience = db.execute("SELECT audience FROM originals ORDER BY dst").fetchnumpy()["audience"]
        days = []
        strata = db.execute("SELECT DISTINCT day, context FROM edges ORDER BY day, context").fetchall()
        if freeze:
            expected = {(row["day"], row["context"] if by_query else "all")
                        for row in freeze["primary_margins"]}
            if {(str(day), query) for day, query in strata} != expected:
                raise ValueError("Reference strata disagree with the freeze")
        for index, (day, query) in enumerate(strata):
            cols = db.execute("""
                SELECT (dense_rank() OVER (ORDER BY sharer)-1)::UINTEGER AS src,
                       dst, side::UINTEGER AS side
                FROM edges JOIN originals USING (target) WHERE day = ? AND context = ?
                ORDER BY sharer, dst
            """, [day, query]).fetchnumpy()
            path = tmp / f"{index}.bin"
            with path.open("wb") as stream:
                np.asarray([len(cols["src"]), int(cols["src"][-1])+1, len(audience)],
                           dtype="<u8").tofile(stream)
                for col in ("src", "dst", "side"):
                    cols[col].astype("<u4", copy=False).tofile(stream)
            stratum = dict(day=str(day), links=len(cols["src"]), graph_sha256=digest(path))
            if holdout:
                counts = db.execute("""
                    SELECT count(*) FILTER (WHERE a), count(*) FILTER (WHERE b),
                           count(*) FILTER (WHERE a AND b)
                    FROM (SELECT bool_or(side=1) AS a, bool_or(side=2) AS b
                          FROM edges WHERE day = ? AND context = ? GROUP BY target)
                """, [day, query]).fetchone()
                stratum.update(context=query, observed_counts=list(counts))
            days.append(stratum)
    bands = np.searchsorted([2, 10, 100], audience, side="right")
    return days, bands


def run(args):
    observed = json.loads(args.observed.read_text())
    began = perf_counter()
    with TemporaryDirectory(prefix="m4-overlap-day-", dir="/tmp") as directory:
        tmp = Path(directory)
        days, bands = export(args.ledger, args.accounts, args.labels, observed, tmp,
                             args.holdout, args.by_query)
        export_seconds = perf_counter() - began
        identity = dict(graph_sha256=observed["graph_sha256"], binary_sha256=digest(args.binary),
                        strata=days, sweeps=args.sweeps)

        seed_base = 2026120400 if args.by_query else 2026120300 if args.holdout else 2026120200

        def chain(index):
            start = "observed" if index % 2 == 0 else "greedy"
            seeds = [seed_base + 10 * index + j for j in range(len(days))]
            settings = dict(**identity, start=start, seeds=seeds)
            checkpoint = args.output.parent / f"{args.output.stem}-chain-{index}.json"
            if checkpoint.exists():
                saved = json.loads(checkpoint.read_text())
                if saved["settings"] == settings:
                    return saved
            clock = perf_counter()
            masks = np.zeros((args.sweeps+1, len(bands)), dtype=np.uint8)
            accepted = np.zeros(args.sweeps+1, dtype=np.int64)
            daily = []
            for stratum_index, (day, seed) in enumerate(zip(days, seeds)):
                mask_file = tmp / f"masks-{index}.bin"
                with (tmp / f"{stratum_index}.bin").open("rb") as graph:
                    proc = subprocess.run([str(args.binary.resolve()), str(args.sweeps),
                                           str(seed), start, "masks", str(mask_file)],
                                          stdin=graph, capture_output=True, text=True, check=True)
                trace = np.asarray([list(map(int, line.split())) for line in proc.stdout.splitlines()])
                layer = np.fromfile(mask_file, dtype=np.uint8).reshape(masks.shape)
                counts = np.column_stack(((layer & 1).sum(axis=1), (layer >> 1).sum(axis=1),
                                          (layer == 3).sum(axis=1)))
                if (np.any(layer > 3) or not np.array_equal(trace[:, 2:], counts)
                        or not np.array_equal(trace[:, 0], np.arange(args.sweeps+1))):
                    raise ValueError("Daily mask scores disagree with kernel")
                if args.holdout and start == "observed" and counts[0].tolist() != day["observed_counts"]:
                    raise ValueError("Observed stratum score disagrees with independent aggregation")
                masks |= layer
                accepted += trace[:, 1]
                daily.append(dict(day=day["day"], accepted=int(trace[-1, 1]),
                                  observed_start_counts=counts[0].tolist() if start == "observed" else None))
            rows = []
            for sweep, mask in enumerate(masks):
                both = mask == 3
                shared_bands = np.bincount(bands[both], minlength=4).tolist()
                rows.append([sweep, int(accepted[sweep]), int((mask & 1).sum()),
                             int((mask >> 1).sum()), int(both.sum()), *shared_bands])
            expected = [*observed["repertoire_sizes"], observed["overlap"],
                        *(band["shared"] for band in observed["audience_bands"])]
            if start == "observed" and rows[0][2:] != expected:
                raise ValueError("Observed union does not reconcile")
            result = dict(settings=settings, trace=rows, daily=daily,
                          elapsed_seconds=perf_counter()-clock)
            atomic_json(checkpoint, result)
            print(f"Verified {start} chain {index}", flush=True)
            return result

        with ThreadPoolExecutor(max_workers=min(4, args.chains)) as workers:
            chains = list(workers.map(chain, range(args.chains)))
        result = dict(**identity, chains=chains, export_seconds=export_seconds,
                      elapsed_seconds_this_invocation=perf_counter()-began,
                      columns=["sweep", "accepted_cumulative", "repertoire_a", "repertoire_b",
                               "shared", "shared_1", "shared_2_9", "shared_10_99", "shared_100_plus"])
        if args.sweeps == 64 and args.chains == 4:
            result["review"] = review(result)
        atomic_json(args.output, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("ledger", "accounts", "labels", "observed", "binary", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--sweeps", type=int, default=64)
    parser.add_argument("--chains", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--holdout", action="store_true")
    parser.add_argument("--by-query", action="store_true")
    args = parser.parse_args()
    if args.by_query and not args.holdout:
        parser.error("--by-query requires --holdout")
    run(args)
