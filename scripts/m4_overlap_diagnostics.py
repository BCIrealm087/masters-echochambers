"""Run and resume four independent discovery overlap reference chains."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import subprocess
from time import perf_counter

from m3_reference_score import atomic_json, digest


def run(work, sweeps):
    graph = work / "binary-graph.bin"
    observed = json.loads((work / "observed.json").read_text())
    binary = work / "bipartite-switch-bands"
    graph_hash = digest(graph)
    if graph_hash != observed["graph_sha256"]:
        raise ValueError("Input graph fingerprint mismatch")
    identity = dict(graph_sha256=graph_hash, binary_sha256=digest(binary), sweeps=sweeps)
    observed_counts = [*observed["repertoire_sizes"], observed["overlap"],
                       *(band["shared"] for band in observed["audience_bands"])]

    def chain(case):
        start, seed = case
        began = perf_counter()
        result = work / f"diagnostic-{seed}.json"
        settings = dict(**identity, start=start, seed=seed)
        if result.exists():
            saved = json.loads(result.read_text())
            if saved["settings"] == settings:
                return saved
        trace = work / f"diagnostic-{seed}.trace"
        with graph.open("rb") as data, trace.open("w") as stream:
            subprocess.run([str(binary.resolve()), str(sweeps), str(seed), start, "bands"],
                           stdin=data, stdout=stream, check=True)
        rows = [list(map(int, row.split())) for row in trace.read_text().splitlines()]
        if (len(rows) != sweeps + 1 or
                any(len(row) != 9 or row[0] != index or sum(row[5:]) != row[4]
                    for index, row in enumerate(rows))):
            raise ValueError(f"Invalid trace for seed {seed}")
        if start == "observed" and rows[0][2:] != observed_counts:
            raise ValueError("Observed graph counters disagree with extraction")
        output = dict(settings=settings, elapsed_seconds=perf_counter() - began, trace=rows)
        atomic_json(result, output)
        print(f"Verified {start} chain {seed}", flush=True)
        return output

    began = perf_counter()
    cases = [("observed", 2026120111), ("greedy", 2026120112),
             ("observed", 2026120113), ("greedy", 2026120114)]
    with ThreadPoolExecutor(max_workers=len(cases)) as pool:
        chains = list(pool.map(chain, cases))
    atomic_json(work / "reference-diagnostics.json", dict(
        **identity, elapsed_seconds_this_invocation=perf_counter() - began,
        columns=["sweep", "accepted_cumulative", "repertoire_a", "repertoire_b",
                 "shared", "shared_1", "shared_2_9", "shared_10_99", "shared_100_plus"],
        chains=chains))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--sweeps", type=int, default=64)
    args = parser.parse_args()
    if args.sweeps < 1:
        parser.error("Sweeps must be positive")
    run(args.work, args.sweeps)
