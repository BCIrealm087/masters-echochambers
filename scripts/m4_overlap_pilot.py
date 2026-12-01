"""Run two short overlap reference chains and preserve timing diagnostics."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from time import perf_counter

from m3_reference_score import atomic_json, digest


def run(work, sweeps):
    graph = work / "binary-graph.bin"
    observed = json.loads((work / "observed.json").read_text())
    if digest(graph) != observed["graph_sha256"]:
        raise ValueError("Input graph fingerprint mismatch")
    binary = work / "bipartite-switch"
    compiler = subprocess.check_output(["g++", "--version"], text=True).splitlines()[0]

    def one(case):
        start, seed = case
        began = perf_counter()
        trace = work / f"{start}.trace"
        with graph.open("rb") as data, trace.open("w") as stream:
            subprocess.run([str(binary.resolve()), str(sweeps), str(seed), start],
                           stdin=data, stdout=stream, check=True, timeout=300)
        rows = [list(map(int, row.split())) for row in trace.read_text().splitlines()]
        if len(rows) != sweeps+1:
            raise ValueError("Incomplete trace")
        if start == "observed" and rows[0][2:] != observed["repertoire_sizes"]+[observed["overlap"]]:
            raise ValueError("Observed graph counters disagree with extraction")
        return dict(start=start, seed=seed, elapsed_seconds=perf_counter()-began,
                    trace=[dict(sweep=i, accepted=accepted, repertoire_a=a, repertoire_b=b,
                                shared=c, jaccard=c/(a+b-c)) for i,accepted,a,b,c in rows])

    began = perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        chains = list(pool.map(one, [("observed", 2026120101), ("greedy", 2026120102)]))
    atomic_json(work/"reference-pilot.json", dict(sweeps=sweeps, chains=chains,
                elapsed_seconds=perf_counter()-began, graph_sha256=observed["graph_sha256"],
                binary_sha256=digest(binary), compiler=compiler,
                compile_flags=["-O3","-march=native","-std=c++17","-Wall","-Wextra"],
                kernel_sha256=digest(Path(__file__).with_name("m4_bipartite_switch.cpp"))))
    print("Saved bounded two-start reference pilot", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--sweeps", type=int, default=16)
    args = parser.parse_args()
    if args.sweeps < 1:
        parser.error("Sweeps must be positive")
    run(args.work, args.sweeps)
