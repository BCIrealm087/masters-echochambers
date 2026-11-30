"""Compare reference precision and runtime on isolated M3 benchmark inputs."""
import argparse
import json
from pathlib import Path
import subprocess
from time import perf_counter

import numpy as np


def stratum_scores(directory):
    paths = sorted(directory.glob("[0-9]*.json"))
    groups = {}
    for path in paths:
        group = int(path.stem.split("-")[0])
        groups.setdefault(group, []).extend(json.loads(path.read_text())["scores"])
    arrays = {group: np.asarray(scores, dtype=float) for group, scores in groups.items()}
    if not arrays or any(len(scores) != 9999 for scores in arrays.values()):
        raise ValueError("Expected all 9,999 frozen draws per stratum")
    return arrays


def budget_report(directory, reference, seed, repetitions):
    data = json.loads(reference.read_text())
    total = data["slots"]
    # Primary checkpoints also carry group and equal-sharer columns.
    combined = sum(scores[:, 0] if scores.ndim == 2 else scores
                   for scores in stratum_scores(directory).values())
    observed = round(data["observed_share"] * total)
    shares_pp = 100 * combined / total
    center = float(shares_pp.mean())
    endpoints = np.quantile(shares_pp, [.025, .975])
    random = np.random.default_rng(seed)
    budgets = []
    for draws in (99, 249, 499, 999, 1999):
        values = random.choice(shares_pp, size=(repetitions, draws))
        means = values.mean(axis=1)
        quantiles = np.quantile(values, [.025, .975], axis=1).T
        budgets.append({
            "draws": draws, "smallest_plus_one_p": 1/(draws+1),
            "mean_mcse_pp": float(shares_pp.std(ddof=1)/np.sqrt(draws)),
            "mean_abs_error_p95_pp": float(np.quantile(np.abs(means-center), .95)),
            "max_endpoint_abs_error_p95_pp": float(np.quantile(
                np.max(np.abs(quantiles-endpoints), axis=1), .95)),
            "fraction_both_within_0_1pp": float(np.mean(
                (np.abs(means-center) <= .1) &
                (np.max(np.abs(quantiles-endpoints), axis=1) <= .1))),
        })
    return dict(seed=seed, repetitions=repetitions, exact_draws=len(combined),
                observed_internal=observed, exact_mean_reference_share_pp=center,
                exact_reference_quantiles_pp=endpoints.tolist(), budgets=budgets)


def weighted_quantile(values, weights, probability):
    order = np.argsort(values)
    position = np.searchsorted(np.cumsum(weights[order]), probability)
    return float(values[order[min(position, len(order)-1)]])


def importance_report(binary, payload, draws, seed, exact=None, count_origin=0):
    started = perf_counter()
    with payload.open("rb") as stream:
        slots = int.from_bytes(stream.read(8), "little")
        stream.seek(0)
        result = subprocess.run([str(binary.resolve()), str(draws), str(seed),
                                 str(4*draws), "--importance"], stdin=stream,
                                capture_output=True, check=True)
    elapsed = perf_counter() - started
    proposals, visited = map(int, result.stderr.split())
    values = np.loadtxt(result.stdout.splitlines(), ndmin=2)
    if values.shape != (draws, 2) or not np.isfinite(values).all():
        raise ValueError("Unexpected weighted sample output")
    shares = 100 * values[:, 0] / slots
    weights = np.exp(values[:, 1] - values[:, 1].max())
    weights /= weights.sum()
    mean = float(weights @ shares)
    error = float(np.linalg.norm(weights*(shares-mean)))
    quantiles = [weighted_quantile(shares, weights, q) for q in (.025, .975)]
    report = dict(input=payload.stem, slots=slots, seed=seed, complete_draws=draws,
                  proposals=proposals, visited=visited, seconds=elapsed,
                  ess=float(1/(weights@weights)), max_weight=float(weights.max()),
                  time_feasible_proposal_acceptance_estimate=float(
                      np.exp(values[:, 1]).sum()/proposals),
                  mean_pp=mean, mean_mcse_pp=error, reference_quantiles_pp=quantiles)
    if exact is not None:
        shares_exact = 100 * stratum_scores(exact)[count_origin] / slots
        mean_exact = float(shares_exact.mean())
        reference_mcse = float(shares_exact.std(ddof=1) / np.sqrt(len(shares_exact)))
        exact_quantiles = np.quantile(shares_exact, [.025, .975])
        cutoff = float(np.quantile(shares_exact, .95))
        exceed = shares >= cutoff
        tail = float(weights @ exceed)
        exact_tail = float(np.mean(shares_exact >= cutoff))
        tail_mcse = float(np.hypot(np.linalg.norm(weights*(exceed-tail)),
                                   np.sqrt(exact_tail*(1-exact_tail)/len(shares_exact))))
        report["exact_comparison"] = dict(
            mean_difference_pp=mean-mean_exact, exact_mean_pp=mean_exact,
            exact_mcse_pp=reference_mcse,
            combined_mcse_pp=float(np.hypot(error, reference_mcse)),
            quantile_differences_pp=(np.asarray(quantiles)-exact_quantiles).tolist(),
            moderate_tail=dict(cutoff_pp=cutoff, exact_probability=exact_tail,
                               weighted_probability=tail, combined_mcse=tail_mcse))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    budgets = commands.add_parser("budgets")
    budgets.add_argument("checkpoints", type=Path)
    budgets.add_argument("reference", type=Path)
    budgets.add_argument("--repetitions", type=int, default=1000)
    importance = commands.add_parser("importance")
    importance.add_argument("binary", type=Path)
    importance.add_argument("payload", type=Path)
    importance.add_argument("--draws", type=int, default=512)
    importance.add_argument("--exact-checkpoints", type=Path)
    importance.add_argument("--exact-stratum", type=int, default=0)
    for command in (budgets, importance):
        command.add_argument("--seed", type=int, default=9261)
    args = parser.parse_args()
    if args.mode == "budgets":
        report = budget_report(args.checkpoints, args.reference, args.seed, args.repetitions)
    else:
        report = importance_report(args.binary, args.payload, args.draws, args.seed,
                                   args.exact_checkpoints, args.exact_stratum)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
