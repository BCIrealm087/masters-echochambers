"""Compare reference precision and runtime on isolated M3 benchmark inputs."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from math import log1p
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


def observed_importance_weight(sharers, actions, observed_authors, original_seconds):
    """Replay one legal observed allocation under the forward proposal."""
    index = np.argsort(original_seconds, kind="stable")
    release = original_seconds[index]
    authors = observed_authors[index]
    pool = Counter()
    next_slot = 0
    log_weight = 0.0
    for row, (own, clock, assigned) in enumerate(zip(sharers, actions, observed_authors)):
        while next_slot < len(release) and release[next_slot] <= clock:
            pool[authors[next_slot]] += 1
            next_slot += 1
        if own == assigned or not pool[assigned]:
            raise ValueError("Observed assignment is outside the legal proposal support")
        log_weight += log1p(-pool[own]/(next_slot-row))
        pool[assigned] -= 1
    return log_weight


def exhaustive_corrected_test():
    # Distinct slots, with overlapping source/sharer accounts and a clock restriction.
    s, a, d, p, sg, ag = map(np.asarray, (
        [3, 1, 2, 0, 3], [2, 3, 4, 5, 6], [3, 1, 2, 3, 0], [1, 2, 0, 4, 3],
        [2, 2, 1, 1, 2], [2, 2, 1, 2, 1],
    ))
    states = []
    for order in permutations(range(len(s))):
        available = set(range(len(s)))
        q = Fraction(1)
        t = Fraction(1)
        for row, slot in enumerate(order):
            timed = {j for j in available if p[j] <= a[row]}
            legal = {j for j in timed if d[j] != s[row]}
            if slot not in legal:
                break
            q /= len(legal)
            t /= len(timed)
            available.remove(slot)
        else:
            indexes = np.asarray(order)
            score = int(np.count_nonzero(sg == ag[indexes]))
            weight = t/q
            np.testing.assert_allclose(
                np.exp(observed_importance_weight(s, a, d[indexes], p[indexes])), float(weight))
            states.append((score, weight, q))
    proposal_complete = sum(state[2] for state in states)
    assert len(states) == 11 and proposal_complete == Fraction(11, 18)
    p_distribution = Counter()
    for observed, left, right in product(states, repeat=3):
        weights = (observed[1], left[1], right[1])
        p_value = sum(weight for weight, case in zip(weights, (observed, left, right))
                      if case[0] >= observed[0]) / sum(weights)
        p_distribution[p_value] += left[2]*right[2]/(len(states)*proposal_complete**2)
    cumulative = Fraction(0)
    for p_value, mass in sorted(p_distribution.items()):
        cumulative += mass
        if cumulative > p_value:
            raise ValueError("Corrected weighted test is anticonservative on enumerated fixture")
    assert cumulative == 1
    return dict(legal_states=len(states), distinct_weights=len({state[1] for state in states}),
                test_draws=2, attainable_values=len(p_distribution))


def importance_report(binary, payload, draws, seed, exact=None, count_origin=0, timeout=None):
    started = perf_counter()
    with payload.open("rb", buffering=0) as stream:
        slots = int.from_bytes(stream.read(8), "little")
        stream.seek(0)
        result = subprocess.run([str(binary.resolve()), str(draws), str(seed),
                                 str(4*draws), "--importance"], stdin=stream,
                                capture_output=True, check=True, timeout=timeout)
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
        tail_weight_squares = float(np.sum((weights*exceed)**2))
        exact_tail = float(np.mean(shares_exact >= cutoff))
        tail_mcse = float(np.hypot(np.linalg.norm(weights*(exceed-tail)),
                                   np.sqrt(exact_tail*(1-exact_tail)/len(shares_exact))))
        report["exact_comparison"] = dict(
            mean_difference_pp=mean-mean_exact, exact_mean_pp=mean_exact,
            exact_mcse_pp=reference_mcse,
            combined_mcse_pp=float(np.hypot(error, reference_mcse)),
            quantile_differences_pp=(np.asarray(quantiles)-exact_quantiles).tolist(),
            moderate_tail=dict(cutoff_pp=cutoff, exact_probability=exact_tail,
                               weighted_probability=tail, combined_mcse=tail_mcse,
                               effective_exceedances=tail**2/tail_weight_squares
                               if tail_weight_squares else 0.0))
    return report


def calibration(binary, ledger, accounts, memberships, seed, replicates, draws):
    """Calibrate weighted estimates against a tractable stratified discovery null."""
    from m3_reference_score import pack
    from m3_reference_simulation import concentrated, distribution, generator, select_profiles

    random = np.random.default_rng(seed)
    ids, labels = np.load(accounts), np.load(memberships)
    profiles = select_profiles(ledger, ids, labels)
    results = {}
    for case in ("base", "concentrated", "concentrated-self-risk"):
        exact = np.array([1.0])
        scores = np.zeros((replicates, draws), dtype=np.int32)
        log_weights = np.zeros_like(scores, dtype=float)
        observed_scores = np.zeros(replicates, dtype=np.int32)
        observed_log_weights = np.zeros(replicates, dtype=float)
        completion_rates = []
        size = 0
        for profile, _ in profiles:
            if case != "base":
                profile = concentrated(profile)
            if case == "concentrated-self-risk":
                profile = add_self_risk(profile, ids, labels, random)
            profile = profile[:, np.argsort(profile[1], kind="stable")]
            size += profile.shape[1]
            exact = np.convolve(exact, distribution(profile))
            proposed = replicates * draws
            process = subprocess.run(
                [str(binary.resolve()), str(proposed), str(random.integers(2**63)),
                 str(proposed*64), "--importance"], input=pack(*profile[:6]),
                capture_output=True)
            if process.returncode:
                raise ValueError(f"{case} generated {len(process.stdout.splitlines())} of "
                                 f"{proposed} allocations: {process.stderr.decode().strip()}")
            attempts = int(process.stderr.split()[0])
            completion_rates.append(proposed/attempts)
            values = np.loadtxt(process.stdout.splitlines()).reshape(replicates, draws, 2)
            scores += values[:, :, 0].astype(np.int32)
            log_weights += values[:, :, 1]
            null = generator(profile, 0.0)
            for replicate in range(replicates):
                allocation = null(random)
                observed_authors = profile[2, allocation]
                observed_groups = profile[5, allocation]
                observed_scores[replicate] += np.count_nonzero(
                    (profile[4] != 0) & (profile[4] == observed_groups))
                observed_log_weights[replicate] += observed_importance_weight(
                    profile[0], profile[1], observed_authors, profile[3, allocation])
        grid = np.arange(size + 1)
        exact /= exact.sum()
        exact_mean = float(exact @ grid)
        exact_tail = np.cumsum(exact[::-1])[::-1]
        cutoff = int(np.flatnonzero(exact_tail <= .05)[0])
        known_tail = float(exact_tail[cutoff])
        weights = np.exp(log_weights-log_weights.max(axis=1, keepdims=True))
        weights /= weights.sum(axis=1, keepdims=True)
        means = (weights * scores).sum(axis=1)
        mean_se = np.linalg.norm(weights*(scores-means[:, None]), axis=1)
        tails = (weights*(scores >= cutoff)).sum(axis=1)
        tail_squares = np.sum((weights*(scores >= cutoff))**2, axis=1)
        tail_ess = np.divide(tails**2, tail_squares, out=np.zeros_like(tails),
                             where=tail_squares > 0)
        tail_se = np.linalg.norm(weights*((scores >= cutoff)-tails[:, None]), axis=1)
        exceedances = scores >= observed_scores[:, None]
        estimated_tests = (weights*exceedances).sum(axis=1)
        max_weight = np.maximum(observed_log_weights, log_weights.max(axis=1))
        observed_weights = np.exp(observed_log_weights-max_weight)
        sample_weights = np.exp(log_weights-max_weight[:, None])
        corrected = ((observed_weights + (sample_weights*exceedances).sum(axis=1)) /
                     (observed_weights + sample_weights.sum(axis=1)))
        results[case] = dict(
            slots=size, exact_mean_share=float(exact_mean/size),
            mean_bias_pp=float((means.mean()-exact_mean)*100/size),
            mean_95_interval_coverage=float(np.mean(abs(means-exact_mean) <= 1.96*mean_se)),
            tail_probability=known_tail, tail_bias=float(tails.mean()-known_tail),
            tail_95_interval_coverage=float(np.mean(abs(tails-known_tail) <= 1.96*tail_se)),
            unadjusted_weighted_test_rejection_rate=float(np.mean(estimated_tests <= .05)),
            corrected_weighted_test_rejection_rate=float(np.mean(corrected <= .05)),
            exact_test_rejection_probability=known_tail,
            median_ess=float(np.median(1/np.sum(weights**2, axis=1))),
            median_effective_exceedances=float(np.median(tail_ess)),
            minimum_completion_rate=float(min(completion_rates)),
        )
    return dict(seed=seed, replicates=replicates, weighted_draws_per_replicate=draws,
                exact_corrected_test_fixture=exhaustive_corrected_test(),
                scenarios=results)


def add_self_risk(profile, ids, labels, random):
    """Use active sharers as hypothetical authors, retaining a legal observed allocation."""
    profile = profile.copy()
    sharers = np.unique(profile[0])
    for target in np.unique(profile[6]):
        matches = profile[6] == target
        possible = sharers[~np.isin(sharers, profile[0, matches])]
        if len(possible):
            author = random.choice(possible)
            profile[2, matches] = author
            profile[5, matches] = labels[ids.searchsorted(author)] + 1
    return profile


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
    small = commands.add_parser("calibration")
    for name in ("binary", "ledger", "accounts", "memberships"):
        small.add_argument(name, type=Path)
    small.add_argument("--replicates", type=int, default=1000)
    small.add_argument("--draws", type=int, default=512)
    for command in (budgets, importance, small):
        command.add_argument("--seed", type=int, default=9261)
    args = parser.parse_args()
    if args.mode == "budgets":
        report = budget_report(args.checkpoints, args.reference, args.seed, args.repetitions)
    elif args.mode == "importance":
        report = importance_report(args.binary, args.payload, args.draws, args.seed,
                                   args.exact_checkpoints, args.exact_stratum)
    else:
        report = calibration(args.binary, args.ledger, args.accounts, args.memberships,
                             args.seed, args.replicates, args.draws)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
