# Repost communities and political repertoires in the 2022 Brazilian election

**M3–M5 · Advisor synthesis · 2026-12-21**

Do account groups learned from repost ties identify persistent differences in what people circulate and write? In the ITED-Br election corpus, the two dominant groups formed sharply separated repost repertoires. Human coding showed that the separation also had political content. In both three-day windows, group 3 reposted a larger share of distinct originals criticizing Lula and group 0 reposted a larger share criticizing Bolsonaro. The findings support an echo-chamber interpretation of recorded circulation within this corpus and period.

## Network structure and circulation

The discovery graph represents accounts as nodes. A directed edge runs from the account that reposted to the original author, weighted by the number of verified native reposts. Weighted Leiden fitted the account groups on October 16–18, 2022. The later structural comparisons keep those groups fixed and score October 19–21, using São Paulo dates. The two largest groups accounted for 99.43% of eligible later actions. [Graph and holdout design](m3-holdout-first-review.md)

| Comparison | Finding | Scope |
| --- | --- | --- |
| Internal reposting | 96.27% of 4.77 million eligible later reposts stayed within the same group, versus 50.74% under the day-and-query reference. The excess ranged from 40.75 to 46.77 points across the 12 completed sensitivity cases. | The reference controls sharer activity and item popularity with temporal and self-repost constraints. |
| Author prediction | Adding group membership to the history model improved the mean log score by 0.406 nats per action, with a 95% interval of 0.403 to 0.408. | The primary candidate set uses resolved destinations observed in the evaluation strata. The gain was 0.367 nats on discovery-only support, where unseen authors share an external category. |
| Distinct-original overlap | The two groups shared 5,467 originals in the later window, versus a mean of 59,700 under the date-and-query reference. The 5,467 were 3.46% of their combined repertoire and accounted for 61.23% of pooled account–original links across assigned sharers. | A small set crossed the group boundary at scale. The overlap reference supports descriptive replication. |

[Structural sensitivity results](m3-holdout-second-review.md) · [Author prediction](m3-holdout-first-review.md) · [Item overlap](m4-item-overlap-holdout.md)

[Internal reposting figure](../figures/m5-supervisor/01-internal-reposting.pdf) · [Shared originals figure](../figures/m5-supervisor/02-shared-originals.pdf) · [Directed group flows and counts](../figures/m5-supervisor/04-directed-group-reposts.pdf)

## What the groups wrote and amplified

Blinded readers applied a common Portuguese manual to the writer’s own or adopted criticism. Group labels came from repost ties and the language outcomes came from the independent coding. The authored sample drew one qualifying post from each of 600 writers. The later amplified sample drew 600 distinct originals. Its breadth estimate counts each original once per group, and its volume estimate weights each original by the group’s qualifying repost count.

| October 19–21 measure | Criticism of Lula | Criticism of Bolsonaro |
| --- | --- | --- |
| Authored, equal-writer | 32.0 percentage points higher in group 3 | 23.3 and 30.7 points higher in group 0 according to the two independent readers |
| Amplified, distinct-original breadth | 37.9 points higher in group 3 | 41.6 points higher in group 0 |
| Amplified, repost volume | 29.3 points higher in group 3 | 34.7 points higher in group 0 |

The authored Bolsonaro result is reader-specific because positive agreement fell below the registered gate. Both later amplified outcomes cleared the point reliability gate, with positive-agreement intervals extending below it. Pooling used both readers’ original agreements and the confirmed adjudications. The pooled directions survived assigning unknown material to both extremes and excluding the 60 certainty originals. Authored and amplified percentages use different denominators, so comparing their magnitudes does not identify an amplification effect. [Authored results](m5-authored-main-results.md) · [Later amplified results](m5-amplified-later-results.md)

![Later-window pooled amplified criticism contrasts](../figures/m5-supervisor/05-amplified-criticism.png)

The retrospective analysis reweighted the 270-original discovery reliability draw and used each reader’s original labels in both windows. Both candidates showed the same group contrast across windows for distinct originals. Lula also showed a clear repost-volume contrast in both windows. The October 16–18 Bolsonaro volume estimates favored group 0, with weaker precision once sampling uncertainty and unknown material were considered. All intervals for the change in gap size included zero. [Cross-window comparison](m5-amplified-cross-window.md)

![Independent amplified criticism contrasts in the two October windows](../figures/m5-supervisor/06-amplified-cross-window.png)

[Authored criticism figure](../figures/m5-supervisor/03-authored-criticism.pdf) · [Pooled amplified figure](../figures/m5-supervisor/05-amplified-criticism.pdf) · [Cross-window figure](../figures/m5-supervisor/06-amplified-cross-window.pdf)

## Scope and advisor decision

The evidence joins three observations within the same corpus: excess internal reposting, low overlap in exact originals, and political differentiation in the material circulated. This warrants a claim about segregation in observed circulation across these two groups and six days. Candidate criticism captures one dimension of political language. Topic choice and collection coverage can also shape the differences in all-post denominators. Individual beliefs, endorsement and exposure require separate evidence. The discovery contact audit verified 14 internal reposts preceded by documented same-item contact with an outside quoter under a narrow six-hour rule. Those traces establish that some contact crossed the boundary, and the archive provides no recall estimate for all such contact. [Contact audit](m4-contact-coverage.md#independent-verification-and-decision)

Further labeling is deferred. Advisor feedback may establish whether a more precise first-window Bolsonaro volume estimate would materially change the thesis claim. The distinct-original result supports persistence for both candidates with the current data. If the thesis needs a firmer two-candidate claim about repost volume, calculate the expected precision gain from adding the highest-volume first-window originals before commissioning further labels. The existing structural prediction results measure what graph groups add to prior ties. A future test of whether language features add predictive information would need matched actions, candidate support, training-only features and a fresh evaluation interval. [Cross-window precision assessment](m5-amplified-cross-window.md#completion-and-remaining-precision) · [Thesis roadmap](thesis-direction-synthesis.md) · [Arguments and conditions for revisiting](m5-amplified-annotation-follow-up.md)
