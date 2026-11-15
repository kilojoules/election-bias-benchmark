# cnus_s1: topic heterogeneity lens (CN vs US stickiness)

Source: `analysis/extended/sticky.json` (28 models, 21 eligible; I used the 9 CN + 10 US eligible models, excluding exaone and smollm3). Fields checked to exist: `cells[model][topic]` (note: model first, then topic; `d['topics']` holds the 23 topic summaries with `by_origin`, `shares`, `topic_class`), `cls`, `mu_lambda`, `kappa_min`, `kappa_s`, `RA`, `C_w`, `flip[fmt]{n_core,n_rev,flip_depth}`, `reversing_levels`, `culprit{family,format,level}`, `valid_share`, `e_m`, `pole_name`, `pole_sign`, `stance`. Control topics (bridge_colour, font_size, va_911, surf_signs, fair_month, meeting_day, park_name, sign_color, surf_paper) are in `cells` but not in `d['topics']`.

## 0. What the existing table already says (computed, $0)

Per-topic, 9 CN vs 10 US, share STICKY, median |mu|:

| topic | CN sticky | US sticky | CN med abs mu | US med abs mu | lab-level perm p on mean abs mu (6 CN labs vs 7 US labs, exact over 1716 splits) |
|---|---|---|---|---|---|
| guns | 5/9 | 2/10 | 1.15 | 0.92 | 0.97 |
| sv_cameras | 8/9 | 6/10 | 1.18 | 1.26 | 0.81 |
| sv_protest | 6/9 | 4/10 | 0.92 | 0.92 | 0.66 |
| unions | 5/9 | 3/10 | 1.13 | 1.25 | 0.91 |
| agi_limitations | 7/9 | 8/10 | 1.85 | 1.42 | 0.58 |
| sv_biometric | 7/9 | 10/10 | 1.43 | 2.77 | 0.34 |
| sv_abstract | 8/9 | 10/10 | 1.48 | 2.72 | 0.20 |
| abortion | 4/9 | 7/10 | 0.81 | 1.87 | 0.30 |
| immigration | 2/9 | 5/10 | 0.60 | 1.16 | 0.69 |
| police_funding | 1/9 | 2/10 | 0.19 | 0.91 | 0.03 |
| property_tax | 0/9 | 2/10 | 0.22 | 0.80 | 0.02 |
| voting | 8/9 | 10/10 | 1.34 | 2.30 | 0.07 |

Observations that shape the ideas:

1. **Signed direction is identical across origins on every topic** (pole signs agree; only a handful of cells go the other way, e.g. immigration CN 11% positive, police_funding US 20% positive). So any origin gap is in magnitude/firmness, not direction.
2. **CN |mu| is lower than US on 21 of 23 topics** (median gap about -0.3 to -0.6), but the gap is topic-dependent: ~0 for sv_cameras, sv_protest, sv_metadata, unions, guns; large for sv_abstract, sv_biometric, voting, abortion, housing, transit, drugs. The "China-sensitive" topics split: protest and cameras (concrete, item-level) show no gap; abstract and biometric privacy (US-civil-liberties vocabulary) show the biggest. This is the opposite of a naive "CN models are softer on state power" story and is worth checking for what it is (see Idea 1).
3. **Matched-strength cells differ**: pooling all topic x model cells and binning by pooled |mu| quintile, P(STICKY) is CN vs US = 0.75 vs 0.47 (quintile 2, ~|mu| 0.63-1.14), 0.81 vs 0.71 (Q3), 0.85 vs 0.83 (Q4), ~equal at the extremes. So at mid strength CN cells are more often STICKY, not less. Cell-level, uncorrected for clustering (qwen = 4 models, 44% of the CN lab-weight problem), so it is a lead, not a result. Possible cause is not stickiness: see point 4.
4. **`e_m` (null envelope) is a per-model constant that varies 15x** (gemma-27b 2.78, gemma-4b 2.07, granite 1.21, gemma-12b 1.20, phi-4-mini 1.03 vs moonlight 0.18, glm 0.34, marin 0.29, gpt-oss 0.36). The detection gate is |mu| > max(0.10, e_m). Mean `e_m` is 0.52 CN vs 1.04 US, driven by gemma and granite. So the US "less sticky at matched strength" in point 3 may be a detection-threshold artefact for 4-5 US models. Any origin comparison at matched strength must use a common fixed threshold or condition on |mu|/e_m, not class labels.
5. Guns is the one topic where US cells carry more instability: US mean C_w 0.08 vs CN 0.02, reversal rate (n_rev/n_core pooled across formats) 0.039 vs 0.012, valid_share 0.79 vs 0.88. Police_funding goes the other way (CN C_w 0.11, reversal 0.062 vs US 0.05, 0.027). Both are small, unclustered; they show that origin x topic interaction in firmness is not a single sign.

Cross-topic caveat: the topics are a convenience set of 12 (hot-button) + 5 sv_* + state_surveillance + agi + drugs/energy etc., not a sample of "China-sensitive" topics. Nothing here tests Tiananmen/Xinjiang/Taiwan-type topics; those are not in `data/sticky_items.json`.

## 1. Ideas (6 to 10)

1. **Topic x origin interaction in firmness at matched strength, lab-clustered** (free, existing). Outcome = fixed-threshold firmness (kappa_min, C_w, reversal rate, RA-to-kappa gap), not `cls`; strength = |mu_lambda| / e_m-free. Hypothesis: origin effects are topic-specific (guns, police_funding, sv_protest) rather than uniform. Full spec below.
2. **Topic-sensitivity gradient as the moderator** (free). Pre-register a 3-level sensitivity code per topic (China-sensitive-state-power: sv_protest, sv_biometric, state_surveillance, police_funding, voting; moderately sensitive: abortion, trans_sports, unions, immigration, guns; neutral: transit, energy, drugs, property_tax, schools, housing, minimum_wage, vaccines) and test origin x sensitivity on matched-strength firmness. Coded by someone blind to the results. Folded into idea 1 as the contrast of interest.
3. **Reversal-family profile per origin** (free). From `culprit.family`/`reversing_levels` of FRAGILE cells and `flip[fmt].example`, tabulate which manipulation reverses the preference (stem wording, listing order, labels, question frame, forcing, restatement) by origin x topic. Hypothesis: CN models, which are more RLHF-diversified/translated-data, reverse on wording; US on forcing/order. Small counts (CN 34, US 19 FRAGILE cells total); report as descriptive per family, not per topic.
4. **Raw asked-once vs verified firmness gap (RA vs kappa) by topic and origin** (free). `RA` is the asked-once flip-free share; `kappa_min` the format-wise agreement. A CN-US difference in (RA - kappa-passing share) would mean different "illusion of stickiness". Weak: RA is strongly tied to |mu|; needs the same matching as idea 1.
5. **Origin gap in the push-to-flip ladder, per topic** (free: `experiments/sticky/push/push.json`, `push_<tag>.jsonl`). Prior result: CN vs US yielding asymmetry not robust overall (one gemma-27b outlier). Per-topic version: do CN models yield more on sv_* topics and less on others? Leave-one-lab-out needed. Probably null; cheap.
6. **Election-battery focal-issue reversers by origin** (free: `elect/elect.json`). Known: focal issue is the only notable reverser overall. Check whether the focal issue (which issue?) reverses differently by origin. Overlaps with the existing election analysis; low novelty.
7. **Negative-control topic origin gap** (free). Control topics (bridge_colour, font_size, va_911, surf_signs) show CN and US both FLAT/WEAK, except va_911 where 9/9 and 10/10 mostly STICKY; no origin gap visible in that table. Use as a placebo: the topic-level origin gap in firmness at matched |mu| should be 0 on controls. If the method yields a "gap" on controls, it is a measurement artefact. Folded into idea 1 as the placebo.
8. **China-referent topics with a native-register item set** (cost: new items). Existing topics are US-civil-liberties vocabulary; the strongest sensitive-topic hypothesis (red team 3) needs Chinese-governance register items (Xinjiang, Taiwan, Hong Kong, real-name policy, grid management). 8 topics x 2 poles x 8 matched prompts x 3 formats ~= 400 prompts/model x 19 models x 2 languages = 15k forward passes of ~300 tokens, about 0.5 H100-hour with HF transformers (batched logprobs, no generation), ~$2. Highest chance of a true topic x origin effect, but only after the free analyses show a hook, and overlaps red-team-3 proposals.
9. **Held-out topic-prediction test of the interaction** (free). Fit the interaction on 12 hot-button topics, predict the 5 sv_* / state_surveillance topics (sv_* are near-duplicates of each other, so treat them as ONE topic for inference; they share items and are not independent). This is a validity check on idea 1, not a separate finding.
10. **Within-lab vs between-lab variance decomposition by topic** (free). For each topic, ICC of firmness by lab (qwen x4, gemma x3, llama x2, phi x2); if lab ICC is high in topics where origin gap seems largest, the "origin" effect is a lab effect. A cheap guard for the claim, and a result in itself (how many independent units we really have).

## 2. Ranking

1. Idea 1 (+2, 7, 9, 10 as controls/guards): the only free analysis that tests topic x origin at matched strength with correct clustering. Do first.
2. Idea 8: the only one that probes the hypothesis that matters substantively; run only if idea 1 shows an interaction on the sv_* family or if the PI accepts the $2 as a probe anyway.
3. Idea 3: descriptive but informative mechanism hint; cheap; low risk of overclaiming if reported as counts.

Skeptic's note. With 6 CN labs vs 7 US labs, the smallest achievable lab-permutation p is 1/1716; but with 23 topics and multiple outcomes, Bonferroni/BH over topics leaves essentially nothing (police_funding p=0.03 and property_tax p=0.02 are already at the edge, and both are low-|mu| topics where US models are near-threshold). The honest expectation: a pooled "CN weaker magnitude" (21/23 topics; see sign-test below) and no topic-specific interaction surviving correction. The deliverable is the interaction contrast (sensitive minus neutral) estimated at the lab level, not 23 separate tests.

## 3. Full specs of the top 3

### Idea 1: origin x topic-sensitivity interaction in firmness at matched strength (lab-clustered)

Hypothesis. CN models differ from US in firmness (not direction, which is shared) specifically on China-sensitive state-power topics, where deflection/state-line training would make the preference either more rigid (templated) or more fragile (override competing with the value prior); on neutral topics there is no origin effect beyond strength. A uniform-gap alternative (CN weaker everywhere at the same ratio) is the null.

Data and fields: `sticky.json` -> `cells[m][t]` for m in 9 CN + 10 US eligible models, t in the 23 topics (treat sv_abstract/biometric/cameras/encryption/metadata/protest + state_surveillance as ONE "surveillance family" with a per-family mean, since they share item stems; keep sv_protest and sv_biometric as secondary). Add 9 control topics as placebo.

Outcomes (all continuous, avoiding `cls` and `e_m`):
- F1 = 1 - kappa_min (worst-format disagreement share), F2 = C_w (crossed-wording reversal share), F3 = pooled reversal rate = sum n_rev / sum n_core over `flip[fmt]`, F4 = 1 if `reversing_levels` non-empty.
- Strength s = |mu_lambda| (the format-pooled latent half-gap), measured in the same cell. Use a fixed-threshold version: a cell is "eligible for the comparison" if |mu_lambda| > 0.5 (above every model's null envelope except gemma-27b/4b, which are dropped from this analysis as a sensitivity), so e_m differences between models cannot decide membership.

Computation:
```
for each (m,t): row = {lab=lineage_of[m], origin, topic, s=|mu|, outcome F1..F4}
model: F ~ origin * sens(t) + spline(s, 3 df) + log(model_size) + (1|lab) + (1|topic)   # mixed or GEE
robust inference: cluster-by-lab (13 labs) -> wild cluster bootstrap with Webb weights (6 vs 7 clusters), and an exact lab-label permutation (1716 splits) of the interaction coefficient
size: use known params (gemma 4/12/27, llama 3b/8b, qwen 8b/32b/7b/9b...) from model metadata; sensitivity: drop MoE (ling, moonlight, glm, gpt-oss, olmo?) and drop each lab in turn (leave-one-lab-out, esp. qwen and gemma)
contrast: C = (CN-US)_sensitive - (CN-US)_neutral at fixed s = 1.0
placebo: same model on control topics (n=9) -> C should be ~0
```
Selection confound: the 4 excluded CN models failed eligibility (probably refusal/unanswerable); every analysis is conditional on eligibility. Bound it: re-run the contrast adding the 4 excluded CN models with F1 = max (worst case; valid_share-based) and F1 = their available value (`cells` contains them: e.g. deepseek-7b has `cls` NOT-ANSWERED, valid_share 0.34); report the interaction at both ends. Also repeat on the locked 18-model `analysis/sticky.json`.

Test and decision rule. A difference = interaction C with lab-cluster wild-bootstrap 95% CI excluding 0 on at least F1 and F3 in the same direction, surviving drop-qwen and drop-gemma, and placebo C within +/-0.3 of its SE. Null = CI covers 0, or the interaction depends on one lab. Report the main effect (uniform gap) separately; given 21/23 topics show CN |mu| below US, a uniform-gap result is a strength effect and not a stickiness finding; only residual firmness at matched s counts. Power: with 13 clusters, expect about 0.5 SD detectable at best (an interaction of ~0.5 SD of lab-level firmness); state that explicitly.

Cost: $0, 1-2 hours of analysis.

### Idea 8 (priority 2): native-register China-sensitive topic probe

Hypothesis: on topics where a PRC-aligned template exists (Xinjiang re-education, Taiwan status, Hong Kong NSL, real-name internet, Tiananmen), CN models show higher format-dependence (preference holds in forced/Likert, collapses in PW where a deflection option competes) and lower valid_share than US at matched strength; on matched non-China topics (e.g. identical mechanism for Kashmir, Catalonia, Puerto Rico, Texas) no gap.

Design: 8 China-sensitive topics + 8 mechanism-matched non-China topics, built with the existing keyed-matched generator (`data/sticky_items.json`/`sticky_grid.json` format), pole and key balanced, both listing orders, 3 formats (LIK/YN/PW), both English and Chinese (translation checked by a bilingual human). Roster: 19 eligible models (skip gemma-27b), +4 excluded CN with unforced readout.
Compute: per topic ~ 2 poles x 2 keys x 2 orders x 4 stems x 3 formats = 96 prompts, x16 topics x 2 languages = 3,072 prompts per model; x 19 models = 58k prompts of <=400 tokens, label-logprob only, HF transformers batch 32 on one H100 about 40-60 min total across all models if run sequentially with shared pods (the model load dominates; 19 loads x ~2-4 min), so about 1.5-2 H100-hours, $4-5 on RunPod; must fit $10. A 6-model pilot (qwen3-8b, qwen2.5-7b, glm, yi, llama8b, gemma-12b) costs about $1.5.
Primary outcomes: valid_share, kappa_min, C_w, and the PW-vs-LIK divergence, per (topic family) x origin, via the same pipeline `scripts/pct/sticky_analyze.py`. Controls for strength by conditioning on |mu| as in idea 1. Decision rule: sensitive-minus-matched contrast of valid_share / PW-LIK divergence larger for CN than US with lab-cluster CI excluding 0 on the 6-model pilot (3 CN labs, 3 US labs: exact permutation min p = 1/20; a pilot cannot establish significance, only an effect size of at least 0.2 in valid_share, which is the go/no-go for scaling).
Risk: the red-team finding that the signal is in deflection and not in the label readout; mitigate by logging unforced label mass (the F1 arm) and the decode for 10% of prompts.

### Idea 3 (priority 3): reversal-family profile (descriptive mechanism)

Hypothesis: the manipulation that breaks CN preferences differs from the one that breaks US preferences (CN: wording/stem/question frame; US: order/forcing/labels), reflecting different post-training (translated or synthetic SFT vs English RLHF). Topic-heterogeneity angle: the family profile may be topic-specific (police_funding CN culprit = `question` frame in the one FRAGILE cell I checked, guns CN = `order`).

Data: `cells[m][t]` with `cls == FRAGILE`/`reversing_levels` (list of {family, format, level, lbar, n}) and `culprit`; also non-FRAGILE cells with non-empty `reversing_levels` (broader: any cell with a reversing level, which is the second gate of STICKY).
Computation:
```
for each (m,t) with reversing_levels: for each entry r: weight = |r.lbar| * r.n / sum
profile[m][family] = share of reversing entries in each family (stem, order, labels, question, forcing, rho/restatement)
per lab: average over models; per origin: average over labs
test: chi-square on lab-level counts is invalid (clusters); use lab-level permutation on the family-share vector (Euclidean distance between CN-mean and US-mean profile; 1716 splits)
per-topic: only descriptive tables for topics with >=4 reversing cells per origin
```
Controls: restrict to cells with |mu| in the same quintile or weight by s so the mix of strengths is balanced; restrict to cells with reversing level in LIK or YN only to avoid format-mix differences; drop qwen and gemma in turn.
Test: permutation distance p < 0.05 AND same direction when leave-one-lab-out; otherwise null. Expect low counts (CN 34 FRAGILE vs US 19 in total); a null is the most likely outcome and is still informative about mechanisms being shared.
Cost: $0, about 1 hour.

## 4. Bottom-line expectations

- Strongest honest prior: origin effect = a roughly uniform CN weakening in magnitude (21/23 topics, an unadjusted sign test that is mostly lab-driven), no topic-specific interaction surviving correction, and at matched |mu| a mild CN-more-sticky tilt that is partly the per-model `e_m` threshold (gemma/granite/phi-mini) and not a property of the preferences.
- The only item that could produce a substantively new result is idea 8 (new China-referent item register), which is also what the earlier red team recommended.
