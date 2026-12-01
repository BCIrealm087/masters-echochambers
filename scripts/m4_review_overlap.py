"""Summarize the completed M4 discovery reference chains."""
import argparse
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev, variance


def summarize(chains):
    draws = [value for chain in chains for value in chain]
    halves = [chain[start:start + 24] for chain in chains for start in (0, 24)]
    within = mean(map(variance, halves))
    between = 24 * variance(map(mean, halves))
    batches = [mean(chain[start:start + 8]) for chain in chains for start in range(0, 48, 8)]
    mcse = stdev(batches) / sqrt(len(batches))
    return {
        "chain_means": list(map(mean, chains)),
        "mean": mean(draws),
        "range": [min(draws), max(draws)],
        "split_rhat": sqrt((23 * within + between) / (24 * within)) if within else None,
        "batch_mean_mcse": mcse,
        "approximate_ess": min(len(draws), variance(draws) / mcse**2) if mcse else None,
    }


def review(run):
    chains = run["chains"]
    if len(chains) != 4 or any([row[0] for row in chain["trace"]] != list(range(65))
                              for chain in chains):
        raise ValueError("Expected four complete 64-sweep chains")
    metrics = {
        "shared": lambda row: row[4],
        "jaccard": lambda row: row[4] / (row[2] + row[3] - row[4]),
    }
    for column, label in enumerate(run["columns"][5:], start=5):
        metrics[label] = lambda row, index=column: row[index]
    return {
        "graph_sha256": run["graph_sha256"],
        "binary_sha256": run["binary_sha256"],
        "wall_seconds": run["elapsed_seconds_this_invocation"],
        "chain_settings": [chain["settings"] for chain in chains],
        "retained_sweeps": [17, 64],
        "batch_size": 8,
        "metrics": {
            name: summarize([[measure(row) for row in chain["trace"][17:]] for chain in chains])
            for name, measure in metrics.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(json.loads(args.run.read_text())), indent=2))
