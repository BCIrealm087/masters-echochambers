"""Plot the amplified-criticism comparisons from shareable aggregate results."""
from m5_supervisor_figures import BLUE, ORANGE, GRAY, LIGHT, INK, ROOT, heading, read, save
import matplotlib.pyplot as plt

CANDIDATES = (("lula", "Lula", BLUE), ("bolsonaro", "Bolsonaro", ORANGE))
MEASURES = (("originals", "Distinct originals"), ("events", "Repost volume"))


def forest(data, out, *, cross_window):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8 if cross_window else 3.9), sharex=True)
    fig.subplots_adjust(left=.22, right=.97, top=.72, bottom=.25, wspace=.13)
    if cross_window:
        heading(fig, "Candidate criticism separated the groups across both windows",
                "Independent ratings · October 2022 · São Paulo repost date")
        rows = [(c, label, color, who) for c, label, color in CANDIDATES for who in ("A", "B")]
        series = [("16–18 Oct", -.15, "o"), ("19–21 Oct", .15, "D")]
    else:
        heading(fig, "The groups amplified criticism of different candidates",
                "600 distinct originals · 19–21 October 2022 · Pooled ratings")
        rows = [(*row, None) for row in CANDIDATES]
        series = [("Pooled", 0, "o")]
    for panel, (ax, (measure, title)) in enumerate(zip(axes, MEASURES)):
        labels = []
        for y, (candidate, label, color, reader) in enumerate(rows):
            labels.append(f"{label} · Reader {reader}" if reader else label)
            if cross_window:
                pair = data[candidate][reader][measure]
                estimates = [pair["discovery"]["contrasts"]["determinate"], pair["later_determinate"]]
            else:
                estimate = data[candidate]["pooled"][measure]["all"]["contrasts"]["determinate"]
                estimates = [estimate]
                contrasts = data[candidate]["pooled"][measure]["all"]["contrasts"]
                ax.hlines(y, 100*contrasts["full_lower"]["estimate"],
                          100*contrasts["full_upper"]["estimate"], color=color, lw=9, alpha=.22)
            for estimate, (window, offset, marker) in zip(estimates, series):
                point = 100*estimate["estimate"]
                low, high = (100*v for v in estimate["interval"])
                ax.errorbar(point, y + offset, xerr=[[point-low], [high-point]], fmt=marker,
                            color=color, capsize=3, lw=1.8, markersize=5,
                            mfc="white" if cross_window and marker == "o" else color)
        ax.axvline(0, color=GRAY, lw=1)
        ax.grid(axis="x", color=LIGHT)
        ax.set_axisbelow(True)
        ax.set(title=title, yticks=range(len(rows)), yticklabels=labels if panel == 0 else [],
               ylim=(len(rows)-.55, -.45), xlim=(-90, 85) if cross_window else (-60, 65))
        ax.tick_params(axis="y", length=0)
    fig.supxlabel("Group 0 minus group 3 · Percentage points", y=.13, fontsize=10)
    note = ("Open circle  16–18 Oct     Filled diamond  19–21 Oct     Whiskers  98.75% intervals"
            if cross_window else
            "Dots  Determinate estimates     Whiskers  98.75% intervals     Shading  Full-frame bounds")
    fig.text(.07, .045, note, color=GRAY, fontsize=9)
    save(fig, out, "06-amplified-cross-window" if cross_window else "05-amplified-criticism")


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.spines.top": False, "axes.spines.right": False})
    output = ROOT / "docs/figures/m5-supervisor"
    forest(read("m5-amplified-later-results.json")["estimates"], output, cross_window=False)
    forest(read("m5-amplified-cross-window.json")["estimates"], output, cross_window=True)
