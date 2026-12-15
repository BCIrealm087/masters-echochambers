# Candidate-directed criticism in the two frozen repost groups

**M5 · Authored criticism main study · 2026-12-15**

How does criticism of Lula and Bolsonaro differ between the two groups in their own writing? Among determinate ratings of one randomly drawn qualifying post per writer on October 19–21, **34.7%** of group 3's posts expressed Lula criticism, versus **2.7%** in group 0. The result persists under the registered uncertainty bounds and context and duplicate-text checks. Both readers separately found more Bolsonaro criticism in group 0, with different estimates of the gap and positive agreement below the registered reliability threshold. [Frozen protocol](m5-authored-criticism-main-protocol.md) · [Independent reliability](m5-authored-main-reliability.md)

## Intake and adjudication

Both returned TSVs cover all 49 Lula disagreements. The consensus sheet preserved the original text, context and independent annotation fields. Its decisions and confirmations agree with the traceability sheet. Both readers confirmed all 49 decisions, including 15 own criticisms, 15 present targets without own criticism, three absent targets and 16 indeterminate ratings. One traceability note made a coverage reservation conditional on absence of a recovered focal text. The focal text was present and matched the verified reader packet. The original attachments and individual judgments remain in private storage.

## Group comparisons

The draw contains one qualifying authored post per sampled writer, from 300 writers in each group. The determinable proportions use ratings with settled binary outcomes. The group contrast is group 0 minus group 3. Sample identification bounds assign all unknown labels in each group to zero or one to produce the extreme contrasts. The bootstrap intervals quantify sampling uncertainty separately.

| Candidate and rating source | Group 0, determinate | Group 3, determinate | Contrast | 97.5% bootstrap interval | Sample identification bounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lula, jointly reviewed | 2.7% | 34.7% | −32.0 pp | −38.6 to −25.4 pp | −34.7 to −29.0 pp |
| Bolsonaro, reader A | 24.3% | 1.0% | +23.3 pp | +17.6 to +29.2 pp | +20.7 to +28.3 pp |
| Bolsonaro, reader B | 33.0% | 2.3% | +30.7 pp | +24.3 to +37.1 pp | +30.0 to +31.3 pp |

For Lula, group 0 had 8 criticisms among 295 determinate posts, and group 3 had 100 among 288. The independent reader contrasts were −32.5 and −30.8 points. The 97.5% bootstrap intervals for the joint comparison's lower and upper identification endpoints were −41.3 to −28.0 and −35.7 to −22.3 points, respectively. For Bolsonaro, both readers found the same direction, with a 7.4-point difference in estimated magnitude. The registered rule calls for reader-specific estimates because positive agreement was 75.7%.

The recovered-context comparison retained 283 and 291 sampled posts, with effective sample sizes of 280.0 and 285.9 after weighting. The duplicate-text restriction retained 294 and 299, with effective sample sizes of 291.9 and 298.9. The corresponding joint Lula contrasts were −32.8 and −32.2 points. Resampling the shared exact-body clusters put the Lula contrast interval at −38.7 to −25.3 points. Six digests repeated within the sample, with a maximum cluster of three. [Full estimates, bound intervals, channel counts and sensitivities](m5-authored-main-final.json)

## Interpretation and reproduction

The result establishes a difference in observed candidate-directed language across frozen interaction groups in this date and collection frame. It measures criticism in written output, and neither candidate's results establish the groups' overall political stance or what their members saw, believed or endorsed. The primary contrasts include posts without a candidate target, so topic and attention can contribute to the observed group difference. The aggregate output includes a descriptive comparison restricted to posts with identifiable candidate targets. The reposted-original criticism comparison remains a separate research task.

Use [the analysis script](../../scripts/m5_estimate_authored_main.py) with the private authored-main packet directory and an aggregate JSON output path. It verifies both original batch sets and the two adjudication returns, then uses 10,000 resamples with seed 20261204. The archive contains only aggregate scores.
