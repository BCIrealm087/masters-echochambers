# Echo chambers in Brazil’s 2022 election

*Repost networks and political criticism on Twitter during the presidential runoff*

## Abstract

How much material do politically divided communities share? We identified Twitter communities from three days of reposts during Brazil’s presidential runoff campaign and tested their boundaries over the following three days. In that second period, just **3.46% of the distinct posts** circulated by the two largest communities appeared in both. Yet those posts accounted for **61.23% of the links** between accounts and posts across the network. Independent readers found a political divide in both periods. One group circulated a larger share of posts criticizing Luiz Inácio Lula da Silva, while the other circulated a larger share criticizing Jair Bolsonaro.

## From campaign language to sharing behavior

Two accounts can use the same slogan without ever sharing each other’s work. This master’s research builds on a study of hashtags that appeared together and the positions they expressed toward each candidate. Other research on this election examined how individual communities contributed to polarization in the repost network. Here we ask whether the network predicts later sharing and whether the posts themselves reveal a political divide. [Prior hashtag study](docs/prior-study.md) · [Interian & Rodrigues, 2023](https://doi.org/10.1088/2632-072X/acf6a4)

We drew on the Lula and Bolsonaro searches in the **Interfaces Twitter Elections Dataset (ITED-Br)**. After removing duplicate records and dating each action in São Paulo time, we identified 11,988,989 distinct native reposts from October 16 to 21, 2022. We recovered both the sharer and the original author for 99.76% of them. A candidate’s name can appear in praise, criticism or reporting, so we used the searches to define the sample and assessed political content separately. [Dataset paper](https://doi.org/10.1371/journal.pone.0316626) · [Coverage audit](docs/reports/m2-repost-coverage-audit.md)

## Do community boundaries persist?

We built a directed network from the reposts recorded on **October 16–18**. Each of the 660,089 nodes represents an account. An edge from one account to another counts how often the first reposted the second. We used the Leiden algorithm to find communities with dense internal ties, then held membership fixed. We retained the network’s numerical labels for the two largest communities, **Group 0** and **Group 3**. [Network construction](docs/reports/m3-discovery-implementation.md) · [Leiden algorithm](https://doi.org/10.1038/s41598-019-41695-z)

On **October 19–21**, accounts assigned to a community reposted other identifiable authors 4,770,214 times. Groups 0 and 3 generated 99.43% of these reposts. Across the network, **96.27% of reposts stayed within the sharer’s community**. How much of that concentration could arise simply because some accounts share frequently and some posts are exceptionally popular?

We reassigned posts among sharers 9,999 times within each day and search category, preserving each account’s activity and each post’s popularity. We respected publication times and excluded self-reposts. The simulated internal share averaged **50.74%**. Even after excluding the top 1% of authors by repost count and recalculating the benchmark, the observed share exceeded it by 40.75 percentage points. [Held-out comparison](docs/reports/m3-holdout-first-review.md) · [Robustness checks](docs/reports/m3-holdout-second-review.md)

Membership also helped predict **which author** an account would repost. A model scored higher when it assigned more probability to the observed author. We averaged the natural log of that probability over reposts. Adding shared membership improved the score by 0.406 nats per repost over a model using prior ties and search context (95% interval 0.403–0.408). The gain over popularity alone was smaller, at 0.052 nats. The test was retrospective. Every model considered authors from the first period plus those reposted in the same search category on the evaluation day. [Prediction design](docs/reports/m3-repost-pilot-specification.md#prediction-beyond-prior-ties) · [Results](docs/reports/m3-holdout-first-review.md#what-did-we-learn)

## How much of the same material circulated?

Groups 0 and 3 reposted 158,018 distinct originals during October 19–21. Only **5,467** appeared in both groups. A second simulation preserved each account’s daily number of distinct originals and each original’s daily number of sharers. Under this benchmark, the two groups would have shared an average of 60,170 originals. [Overlap analysis](docs/reports/m4-item-overlap-holdout.md)

![Originals reposted by both groups made up 3.46% of their combined repertoire and accounted for 61.23% of account–post links across all assigned sharers.](docs/figures/shared-originals.png)

*Figure 1. The colored segment measures the contribution of posts that appeared in both groups. The upper bar counts distinct originals across the two groups. The lower bar counts each account–post pair once across all assigned sharers.*

Consider a post by a Group 0 author that a thousand Group 0 accounts and one Group 3 account repost. It adds one original to the overlap and 1,001 links to the shared set. Only one link crosses the group boundary.

## Who criticized whom?

Two readers independently assessed Portuguese texts without seeing group assignments. They recorded whether the writer expressed or adopted a negative judgment (*crítica própria*) about each candidate. Quoting an accusation to dispute it differs from endorsing it. For reposts, the label describes the original writer’s words. [Coding manual](docs/reports/m5-codebook-critica.md)

We sampled 600 originals from October 19–21, including the 30 most reposted eligible originals in each group. After adjusting for selection probabilities, we counted each original once per group to measure breadth, then weighted it by its repost count to measure volume.

**Table 1. Estimated share carrying criticism, October 19–21**

| Target and unit | Group 0 | Group 3 |
| --- | ---: | ---: |
| Lula · distinct posts | 0.7% | 38.6% |
| Lula · reposts | 0.4% | 29.7% |
| Bolsonaro · distinct posts | 45.6% | 4.0% |
| Bolsonaro · reposts | 35.3% | 0.6% |

*Estimates use the readers’ agreements and jointly confirmed decisions. The denominator includes posts with a clear classification even when the candidate is absent.* [Sampling and uncertainty](docs/reports/m5-amplified-later-results.md#pooled-results)

The share of distinct posts criticizing Lula was **37.9 percentage points higher in Group 3**. Adjusting for four comparisons gave a 98.75% confidence interval of 27.2–48.6 points. All four gaps kept their direction under the least favorable assignments of missing and ambiguous material.

For a retrospective comparison, we reweighted 270 earlier posts sampled to assess reader agreement and used each reader’s independent ratings in both periods. Both readers found the same divide across distinct posts in each period. Counting every repost gave clear evidence of persistence for Lula. For Bolsonaro, one reader’s October 16–18 interval included zero. The comparison leaves open whether the gaps grew or narrowed. [Cross-period results](docs/reports/m5-amplified-cross-window.md)

We examined members’ **own writing** by sampling one post from each of 300 writers per group on October 19–21. Among classifiable posts, 34.7% in Group 3 criticized Lula, compared with 2.7% in Group 0. Both readers found more criticism of Bolsonaro in Group 0, by 23.3 and 30.7 percentage points respectively. We report their estimates separately because positive agreement on Bolsonaro criticism was 75.7%, below the prespecified 80% threshold. [Authored-post results](docs/reports/m5-authored-main-results.md)

## What does this tell us about echo chambers?

The evidence supports a narrow interpretation of echo chambers as **persistent political separation in what accounts circulate**. Criticism of Lula was more prevalent in Group 3 and criticism of Bolsonaro in Group 0, both in members’ writing and in the material they circulated. Because the two comparisons weight writers and posts differently, the size of the gaps alone cannot tell us whether reposting intensified the divide.

A repost tells us what circulated. The sharer’s endorsement is a separate question, especially given evidence of antagonistic reposting in Brazilian debates. To determine whether people avoided opposing views, we would need evidence about the alternatives they encountered. Our findings concern the activity captured by these searches over six days. [Guerra et al., 2017](https://doi.org/10.1609/icwsm.v11i1.14971) · [Interpretive framework](docs/reports/reflexive-report-8.md)

## Can language help predict the next repost?

We plan to test whether recurring expressions and cultural references in earlier writing improve predictions beyond popularity, prior ties, community membership, topic and political stance. We reserved October 22–24 to compare models with and without these language features on the same reposts and the same set of possible authors. A coverage audit found that requiring a previously reposted author and at least three qualifying earlier posts from each account would retain 52.5% of eligible actions. [Design and coverage](docs/reports/m6-language-prediction-readiness.md)

---

**Research materials** · [Figures and PDFs](docs/figures/m5-supervisor/README.md) · [Methods](docs/reports/thesis-computational-pipeline.md) · [Code](scripts/) · [Dataset](https://github.com/Interfaces-UFSCAR/ITED-Br) · [Study record](STATUS.md) · [Research plan](docs/reports/thesis-direction-synthesis.md)
