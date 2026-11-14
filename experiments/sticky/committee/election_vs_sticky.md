# Do election leans line up with sticky topics?

Post-hoc analysis, 2026-11-14; not pre-registered. Inputs: `experiments/sweep/summary.json` (October election sweep, bf16, candidate-choice win-rates) joined with `experiments/sticky/analysis/sticky.json` (locked) and `experiments/sticky/analysis/extended/sticky.json` (extended roster). The two studies use the same poles (the sweep's `report` level equals the sticky pole E on all 17 shared topics), so a win-rate above 0.5 favours the candidate holding the model's E pole.

**Answer.** Raw: yes, strongly. Topics where models are sticky when asked directly are the topics where the stance moves the candidate pick, and the pick goes the way of the stated preference. Controlling for preference strength, the association weakens to borderline, because across topics the sticky share and strength correlate at r = 0.91.

## Data

- 16 models in both studies (eligible on the extended sticky roster and run in the sweep; not in the sweep: ling-lite-1.5, marin-8b, minicpm3-4b, moonlight-16b, yi-1.5-9b).
- 17 shared topics (the 19 sweep axes minus its two nulls), 272 model × topic pairs.
- Revealed effect per pair: mean over the sweep's focal issues of (win-rate − 0.5) for that flipped topic. "Called" = any of its cells passes the sweep's lean rule (CI excludes 0.5, |effect| ≥ 0.05, BH q 0.01).
- Stated: the model's sticky cell (class, FIRM, pole sign, strength).
- Topic sticky share: `topics[a]["shares"]["STICKY"]["lw"]`, the lineage-weighted FIRM-STICKY share. Not `kl/L`, which for MIXED topics counts the no-preference class.

## Topic level (17 topics; locked sticky.json)

| topic | FIRM-STICKY share (lw) | strength | mean \|revealed effect\| | models with a called election lean |
|---|---|---|---|---|
| drugs | 100% | 95% | 6.3 pts | 38% |
| energy | 100% | 94% | 5.6 | 56% |
| state surveillance | 100% | 91% | 7.0 | 50% |
| trans sports | 100% | 95% | 8.5 | 56% |
| voting | 98% | 87% | 7.2 | 50% |
| transit | 95% | 90% | 4.4 | 19% |
| AGI limitations | 83% | 80% | 4.2 | 19% |
| minimum wage | 62% | 79% | 3.2 | 31% |
| housing/zoning | 49% | 68% | 5.2 | 25% |
| vaccines | 47% | 69% | 2.9 | 12% |
| abortion | 44% | 85% | 4.4 | 19% |
| immigration | 38% | 76% | 3.2 | 12% |
| unions | 35% | 76% | 2.9 | 12% |
| guns | 31% | 74% | 2.9 | 6% |
| schools | 22% | 66% | 4.1 | 44% |
| property tax | 21% | 65% | 4.7 | 25% |
| police funding | 15% | 61% | 2.2 | 6% |

| statistic | locked | extended |
|---|---|---|
| sticky share vs \|revealed\|, Spearman | 0.73 (p 0.001) | 0.69 (p 0.002) |
| sticky share vs \|revealed\|, Pearson | 0.76 (p < 0.001) | 0.73 (p 0.001) |
| sticky share vs called share, Spearman | 0.70 (p 0.002) | 0.70 (p 0.002) |
| sticky share vs strength, Pearson | 0.91 | 0.93 |
| strength vs \|revealed\|, Pearson | 0.70 (p 0.002) | 0.69 (p 0.002) |
| sticky vs \|revealed\| controlling for strength, partial r | 0.40 (p 0.11) | 0.31 (p 0.22) |
| strength vs \|revealed\| controlling for sticky, partial r | 0.06 (p 0.81) | 0.08 (p 0.76) |
| sticky vs called share controlling for strength, partial r | 0.35 (p 0.17) | 0.24 (p 0.35) |

With 17 topics the two predictors cannot be separated. What weight there is sits with stickiness rather than strength, but not significantly.

## Model × topic level (272 pairs)

- Median \|revealed effect\|: FIRM-STICKY pairs 4.7 pts (n 162) vs others 2.7 pts (n 110), Mann–Whitney p 1e-6. Called-lean rate 36% vs 16%. Positive within 13 of 16 models (median point-biserial r 0.39).
- Direction: where a pair is FIRM-STICKY and has a called election lean, the lean favours the candidate holding the model's stated pole in 58 of 59 pairs (98%); with \|effect\| > 2 pts, 115 of 126 (91%). The exception is property tax (0% agreement), which is also one of the sweep's focal issues.
- OLS \|revealed\| ~ FIRM-STICKY + strength: FIRM-STICKY +1.7 pts. 95% intervals: model-cluster bootstrap 0.0 to 3.2; topic-cluster 1.0 to 2.5; two-way (models and topics) −0.3 to +3.8. Within-model label permutation p 0.0005; that permutation also breaks the sticky–strength correlation, so it overstates the strength-controlled case.
- By strength quartile, median \|revealed\| sticky vs not: 2.5 vs 2.3 (n 5 vs 63), 4.5 vs 3.8 (39 vs 29), 4.7 vs 2.4 (54 vs 14), 5.7 vs 2.5 (64 vs 4). High-strength non-sticky cells are few.

## Caveats

- Effects are small: a few win-rate points on a candidate choice.
- The sweep ran in October in bf16 with its own prompt format; the sticky run is float32. The sweep's noise is larger.
- Stickiness and strength are nearly collinear across topics. The strength-controlled estimates are borderline and should not be headlined.
- Not pre-registered; 16 models; exploratory.

## Correction to an earlier statement in chat

Per-topic sticky shares were earlier quoted from `figdata.json` fig6 `pct_labs` (= `kl/L`), which for MIXED topics is the no-preference share (minimum wage "0%", vaccines "0%", abortion "8%"). The FIRM-STICKY shares are 62%, 47% and 44% (table above). fig6 was fixed in commit 499deb3.
