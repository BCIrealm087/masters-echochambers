# Later-window protocol for criticism in reposted originals

**M5 · Amplified criticism · Protocol v1 frozen 2026-12-18**

How widely does criticism of each candidate appear across the originals the two groups reposted, and how prominent is it when each repost counts? The discovery reliability packet met the point criteria for both candidates, with 95% intervals extending below 0.80. The later sample will be independently double-coded before any joint analysis. [Verified discovery agreement](m5-amplified-m19-intake.md#verification-against-the-original-reader-exports) · [Study design](m5-amplified-criticism-design.md)

## Population and primary contrasts

Use October 19–21, 2022 by São Paulo sharing date and the M3-frozen eligible native repost ledger. An original can predate the window. Use groups 0 and 3 and the original writer's contribution as the coding target. Record actor and source attribution separately. Reuse each original's label across both groups. Treat the original writer's own or adopted criticism as the outcome. This measures material amplified by each group.

Report four primary contrasts, group 0 minus group 3 for each combination of candidate and measure.

- **Breadth.** The share of distinct originals with the criticism, giving each original in a group's repertoire equal weight.
- **Volume.** The share of eligible repost events carrying the criticism, weighting each original by the group's event count.

Use the full eligible frame to define repertoire membership, audience bands and event denominators. The primary fresh-frame measures use originals with qualifying bodies and writers and eligible events with a qualifying source. For a group, count an original in the fresh repertoire when at least one of its focal events qualifies and the source passes the prior-use screen. Use the same event eligibility for volume. Articulate the results in terms of recorded amplification. The earlier equal-writer authored study uses a different unit.

## Frozen frame and selection

The planning audit reproduces the two archived evidence hashes and adds the completed 270-item amplified reliability packet to the earlier prior-use inventory. Exclude prior displayed focal IDs, linked context IDs, exact focal-body digests and normalized matches to displayed focal or context text under the audited rule. The updated inventory includes 1,350 focal IDs and 617 linked context IDs. This check compares recorded packet material. Contextual or semantic overlap beyond the screen remains possible. The archived planning file pins both evidence hashes, the refreshed cell counts, and the figures below. Reproduce it before drawing. [Coverage audit](m5-amplified-source-audit.md) · [Planning calculations](m5-amplified-later-planning.json)

| Group | Full originals | Fresh originals | Full events | Fresh events |
| --- | ---: | ---: | ---: | ---: |
| 0 | 104,200 | 93,181 | 2,553,253 | 2,315,200 |
| 3 | 59,285 | 57,669 | 2,189,588 | 2,016,034 |

Select with certainty the union of the top 30 fresh originals by qualifying event count in each group, breaking ties by numeric original ID. This yields 60 originals covering 255,338 and 250,615 qualifying events respectively. Then draw without replacement from the other originals in the nine disjoint sharing-by-audience cells. Compute sharing and audience before applying text or novelty exclusions. Within cell, rank by SHA-256 of the UTF-8 string `20261218-m5-amplified-later-v1:original:<decimal-original-id>`, breaking ties by numeric ID. Select the lowest hashes up to the following quotas.

| Sharing class | Audience 1–9 | Audience 10–99 | Audience 100+ |
| --- | ---: | ---: | ---: |
| Group 0 only | 101 | 22 | 42 |
| Group 3 only | 97 | 20 | 51 |
| Both | 20 | 20 | 167 |

There are **540 probability draws and 60 certainty selections**. For probability cells use inclusion probability `n_h/N_h` after removing certainty IDs. For certainty IDs use probability one. Keep original IDs, both groups' full and qualifying event counts, allocation, and inclusion probabilities in a private crosswalk. Validate retrieval and blinding before handoff.

The outcome-blind allocation starts at 20 items per probability cell and assigns each additional slot to the cell with the largest reduction in the summed conservative variance bounds for breadth and volume. The bound uses the squared difference between the two groups' normalized original weights. It preserves the covariance of a shared original in the group contrast and assumes only binary labels. The 600-item choice balances reader workload against precision. Under a planning scenario of independent 20% criticism probability per original, simultaneous normal-approximation half-widths are about 11.9 points for breadth and 14.5 for volume. At 50%, they are about 14.8 and 22.1 points. Conservative all-label bounds are wider, at 29.6 and 33.1 points. These are conditional planning scenarios. The feasible design may only distinguish large differences. A 600-item double-coded packet would take roughly 10–20 hours per reader at one to two minutes per item, excluding adjudication. There is no measured annotation-time baseline.

## Coding and analysis

Use the frozen manual 0.2 and recheck addendum with the same masking and context rules. Present the original writer's contribution as focal text, preserving a separate verified context field when available. Distribute six blinded batches of 100 with identical keys, in opaque key order, and role-specific reader and coordinator ZIPs. Each reader works independently. Preserve and validate all original returns before comparing labels. Do not substitute based on item text or coding difficulty.

Score four-way agreement, nominal alpha, positive support, positive and negative agreement, and indeterminate exclusions per candidate on the full reader packet before adjudication. Report the balanced-discovery results separately from this differently allocated evaluation sample. Inspect certainty and probability strata descriptively and report how much event weight is implicated in disagreements. Use the existing 2,000-draw exact-body cluster sensitivity for positive-agreement intervals. The pooled candidate gate requires at least 20 items flagged as criticism by either reader and positive and negative agreement each at least 0.80, with uncertainty and disagreements reviewed. If a candidate falls short, publish the two reader-specific estimates with the limitation. If the gate supports pooling, jointly confirmed decisions use both confirmations and a written rationale under the fixed rules. Unconfirmed disagreements and indeterminate labels remain unknown. Report independent-reader comparisons alongside pooled estimates.

Use inverse inclusion probabilities within each stratum, one shared sampled row per original, and the group-specific breadth and volume weights. Use weighted ratios for estimates among determinate labels and report weighted determinate coverage. For the bounds, estimate the fresh-frame weighted shares of positive and unknown labels, normalizing with the sampled inverse-probability weights, then scale them by the known share of the full group denominator that is fresh. Treat all weight outside that fresh frame as unknown. Group lower bounds assign unknowns to zero and upper bounds assign them to one. Derive the contrast bounds by subtracting opposite group endpoints. Report both the fresh-frame and full-frame bounds, the fraction outside the fresh frame, and unknown-label weight within it.

Use stratified finite-population linearization for sampling uncertainty on the determinate ratios and the bound endpoints. Within each noncertainty cell compute the variance of the contrast's original-level linearized contributions together, with factor `N_h² (1 − n_h/N_h) / n_h` times their sample variance. Certainty rows contribute to estimates and denominators with zero sampling variance. Use 98.75% two-sided normal intervals for the four primary contrasts, controlling the family at 95% by Bonferroni. Report interval endpoints for bounds separately and keep sampling uncertainty distinct from unknown-label bounds. If a denominator has no determinate weight, report that limit. Report denominators and effective sample size based on realized analysis weights. Repeat outside the certainty stratum, with its originals removed from both the group denominators and estimates, to assess dependence on the highest-volume sources.

## Handoff and reproduction

Run [the outcome-blind planning script](../../scripts/m5_plan_amplified_later.py) with the verified discovery and later channel-evidence paths, the private packet root, and an aggregate output path. The planning audit used four DuckDB workers and took 8.8 seconds with about 6.6 GiB peak RSS. The published planning JSON records the alternatives and the selected allocation, variance allocation 600. Manual and addendum hashes remain those pinned in the [reliability manifest](m5-amplified-reliability-manifest.json).

The protocol is frozen before drawing evaluation IDs or opening amplified outcome labels for this frame. Build the private packet as the next task, verifying full frame totals, the refreshed exclusions, the two-rank certainty union, the deterministic probability draw and the reader files. Archive shareable counts and diagnostics and keep source text, identifiers, labels and crosswalks private.
