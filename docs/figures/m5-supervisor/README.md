# Supervisor figures for repost structure and political criticism

**M3–M5 · Figure handoff · 2026-12-21**

These figures cover the structural and political comparisons for October 2022. Use the PNGs in slides and the vector PDFs for print or thesis drafts.

| Figure | PNG | PDF | Evidence |
| --- | --- | --- | --- |
| Internal reposting against the day-and-query reference | [PNG](01-internal-reposting.png) | [PDF](01-internal-reposting.pdf) | [M3 holdout](../../reports/m3-holdout-second-review.md) |
| Shared originals and their share of repost links | [PNG](02-shared-originals.png) | [PDF](02-shared-originals.pdf) | [M4 item overlap](../../reports/m4-item-overlap-holdout.md) |
| Authored criticism contrasts with bootstrap intervals | [PNG](03-authored-criticism.png) | [PDF](03-authored-criticism.pdf) | [M5 authored results](../../reports/m5-authored-main-results.md) |
| Directed reposts across frozen groups and exact count matrix | [PNG](04-directed-group-reposts.png) | [PDF](04-directed-group-reposts.pdf) | [Aggregate flows](directed-group-reposts.json) |
| Later-window pooled amplified criticism | [PNG](05-amplified-criticism.png) | [PDF](05-amplified-criticism.pdf) | [Later amplified results](../../reports/m5-amplified-later-results.md) |
| Independent amplified criticism across both windows | [PNG](06-amplified-cross-window.png) | [PDF](06-amplified-cross-window.pdf) | [Cross-window results](../../reports/m5-amplified-cross-window.md) |

In the fourth figure a node represents a frozen discovery group or a displayed aggregate. An edge runs from the group of the account that reposted the item to the group of its original author. Its weight counts eligible holdout repost actions. Groups 0 and 3 are the focal groups, and Group 1 had the next highest outgoing count. The remaining 4,058 frozen groups are pooled. Authors absent from the frozen partition appear as a separate destination. Between-node flows of at least 1,000 actions appear as arrows with width increasing logarithmically. The matrix shows exact counts for every displayed pair. The pooled diagonal can include both within-group and between-group edges among smaller groups. Its counts must be read at the displayed aggregation level.

The aggregation verified the M3 frozen inputs and reconciled 4,770,214 eligible actions and 4,592,489 same-group actions. The graph uses group-level flows and a manual layout. It carries no account identifiers and geometry does not represent graph distance. The fifth and sixth figures use the archived aggregate amplified-criticism estimates.

## Reproduce

Use Python with DuckDB 1.5.6, NumPy 1.26.4 and Matplotlib 3.10.8. Run from the repository root with the verified private M3 inputs.

```bash
python3 scripts/m5_supervisor_figures.py \
  runs/local/m3-holdout/holdout.parquet \
  runs/local/m3-discovery/leiden-weighted/accounts.npy \
  runs/local/m3-discovery/leiden-weighted/0.5-3.npy \
  docs/figures/m5-supervisor
```

Regenerate figures 05 and 06 from the public aggregate inputs with the same Python dependencies.

```bash
python3 scripts/m5_advisor_figures.py
```
