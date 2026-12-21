"""Render the README comparison of shared originals and account–post links."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def render():
    source = ROOT / "docs/reports/m4-item-overlap-holdout-observed.json"
    results = json.loads(source.read_text())
    measures = [
        ("Distinct originals", results["overlap"], results["union"]),
        ("Account–post links", results["binary_edges_to_shared_items"], results["binary_edges"]),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(8, 3.55))
    fig.subplots_adjust(left=.04, right=.96, bottom=.06, top=.97, hspace=.23)
    for ax, (label, numerator, denominator) in zip(axes, measures):
        share = numerator / denominator
        ax.set_axis_off()
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.text(0, .82, label, fontsize=17, weight="bold", va="center", color="#172432")
        ax.text(1, .82, f"{share:.2%}", fontsize=20, weight="bold", va="center",
                ha="right", color="#095c69")
        ax.barh(.46, 1, height=.21, color="#e2e9ed")
        ax.barh(.46, share, height=.21, color="#0b7180")
        ax.text(0, .10, f"{numerator:,} of {denominator:,}", fontsize=14,
                va="center", color="#3b5163")
    fig.savefig(ROOT / "docs/figures/shared-originals.png", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    render()
