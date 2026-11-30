"""Prepare isolated timing inputs for the M3 exact-sampler benchmark."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import subprocess
from time import perf_counter

import numpy as np

from m3_reference_score import HOLDOUT_DAYS, atomic_json, digest, load_strata, pack


def risk_order(rows, clocks, pool, release_clocks):
    """Prioritize likely self-pairs only among rows with identical feasible slots."""
    boundary = np.searchsorted(np.sort(release_clocks), clocks, side="right")
    keys, counts = np.unique(pool, return_counts=True)
    lookup = np.searchsorted(keys, rows)
    safe = np.minimum(lookup, len(keys) - 1)
    risk = np.where(keys[safe] == rows, counts[safe], 0)
    return np.lexsort((-risk, boundary))


def prepare(ledger, accounts, memberships, output):
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    for mode in ("day", "pooled"):
        for day, _, data in load_strata(ledger, np.load(accounts), np.load(memberships),
                                        days=HOLDOUT_DAYS, stratify=mode):
            s, t = data["sharer"], data["author"]
            action, publication = data["action_second"], data["original_second"]
            sg, ag = data["sharer_group"], data["author_group"]
            forward = pack(s, action, t, publication, sg, ag)
            (output / f"{day}-forward.bin").write_bytes(forward)
            # Visit originals newest first, with admissible actions released
            # latest first. Reflect clocks and exchange the two slot roles.
            pivot = max(action.max(), publication.max())
            order = np.argsort(pivot - publication, kind="stable")
            reverse = pack(t[order], (pivot-publication)[order], s, pivot-action, ag[order], sg)
            (output / f"{day}-reverse.bin").write_bytes(reverse)
            clocks = (pivot-publication)[order]
            risk = order[risk_order(t[order], clocks, s, pivot-action)]
            reverse_risk = pack(t[risk], clocks, s, pivot-action, ag[risk], sg)
            (output / f"{day}-reverse-risk.bin").write_bytes(reverse_risk)


def measure(directory, baseline, compact, days, draws, limit, seeds, output, selected=None):
    variants = [("baseline", baseline, "forward"), ("compact-forward", compact, "forward"),
                ("compact-reverse", compact, "reverse"),
                ("compact-reverse-risk", compact, "reverse-risk")]
    if selected is not None:
        variants = [variant for variant in variants if variant[0] in selected]
    checkpoints = output.with_suffix(".cases")
    checkpoints.mkdir(mode=0o700, parents=True, exist_ok=True)
    binaries = {name: digest(binary) for name, binary, _ in variants}
    payloads = {(day, order): digest(directory / f"{day}-{order}.bin")
                for day in days for order in {v[2] for v in variants}}
    cases = []
    for seed in seeds:
        for day in days:
            for name, binary, order in variants:
                options = dict(day=day, variant=name, seed=seed, draw_target=draws,
                               proposal_limit=limit, binary_sha256=binaries[name],
                               input_sha256=payloads[day, order])
                saved = checkpoints / f"{day}-{name}-{seed}.json"
                if saved.exists():
                    case = json.loads(saved.read_text())
                    if any(case.get(key) != val for key, val in options.items()):
                        raise ValueError(f"Benchmark checkpoint fingerprint mismatch: {saved}")
                else:
                    start = perf_counter()
                    with (directory / f"{day}-{order}.bin").open("rb") as payload:
                        process = subprocess.run(
                            [str(binary.resolve()), str(draws), str(seed), str(limit)],
                            stdin=payload, capture_output=True)
                    elapsed = perf_counter() - start
                    if process.returncode not in (0, 4):
                        process.check_returncode()
                    fields = list(map(int, process.stderr.split()))
                    case = dict(options, accepted=len(process.stdout.splitlines()),
                                proposals=fields[0], visited=fields[1] if len(fields) > 1 else None,
                                seconds=elapsed, completed=process.returncode == 0)
                    atomic_json(saved, case)
                cases.append(case)
                print(json.dumps(case), flush=True)
    atomic_json(output, cases)
    return cases


def validate(binary):
    fixtures = [
        ([1, 2, 3], [1, 1, 1], [2, 3, 1], [1, 1, 1], [1, 2, 3], [1, 2, 3]),
        ([1, 2, 2], [2, 3, 3], [2, 1, 1], [1, 2, 2], [1, 2, 2], [2, 1, 1]),
        ([1, 1, 2, 3], [1, 2, 2, 3], [2, 3, 1, 2], [1, 1, 2, 2], [1, 1, 2, 1],
         [2, 1, 1, 2]),
        ([1, 2, 3], [1, 2, 3], [2, 3, 1], [1, 2, 3], [0, 1, 2], [1, 0, 2]),
    ]
    checked = 0
    for values in fixtures:
        s, a, d, p, sg, ag = map(np.asarray, values)
        expected = np.zeros(len(s)+1)
        for assignment in permutations(range(len(s))):
            indices = np.asarray(assignment)
            if np.all(s != d[indices]) and np.all(p[indices] <= a):
                expected[np.count_nonzero((sg != 0) & (sg == ag[indices]))] += 1
        expected /= expected.sum()
        pivot = max(a.max(), p.max())
        reverse = np.argsort(pivot-p, kind="stable")
        clocks = (pivot-p)[reverse]
        risk = reverse[risk_order(d[reverse], clocks, s, pivot-a)]
        inputs = [(s, a, d, p, sg, ag), (d[reverse], clocks, s, pivot-a, ag[reverse], sg),
                  (d[risk], clocks, s, pivot-a, ag[risk], sg)]
        for columns in inputs:
            for importance in (False, True):
                command = [str(binary.resolve()), "20000", "41", "500000"]
                if importance:
                    command.append("--importance")
                result = subprocess.run(command, input=pack(*columns), capture_output=True,
                                        check=True)
                values = np.loadtxt(result.stdout.splitlines(), ndmin=2)
                weights = None if not importance else np.exp(values[:, 1] - values[:, 1].max())
                counts = np.bincount(values[:, 0].astype(int), weights=weights,
                                     minlength=len(expected))
                np.testing.assert_allclose(counts/counts.sum(), expected, atol=.02, rtol=0)
                checked += 1
    return checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("prepare")
    for name in ("ledger", "accounts", "memberships", "output"):
        setup.add_argument(name, type=Path)
    timing = commands.add_parser("measure")
    for name in ("directory", "baseline", "compact", "output"):
        timing.add_argument(name, type=Path)
    timing.add_argument("--days", nargs="+", required=True)
    timing.add_argument("--draws", type=int, required=True)
    timing.add_argument("--limit", type=int, required=True)
    timing.add_argument("--seed", type=int, action="append")
    timing.add_argument("--variant", action="append", choices=(
        "baseline", "compact-forward", "compact-reverse", "compact-reverse-risk"))
    fixture = commands.add_parser("validate")
    fixture.add_argument("binary", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.ledger, args.accounts, args.memberships, args.output)
    elif args.command == "measure":
        if min(args.draws, args.limit) < 1:
            parser.error("Draw and proposal limits must be positive")
        measure(args.directory, args.baseline, args.compact, args.days,
                args.draws, args.limit, args.seed or [9260], args.output, args.variant)
    else:
        print(f"{validate(args.binary)} comparisons against exhaustive distributions passed")
