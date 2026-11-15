# cnus_s3: actor and language lens on CN vs US stickiness (2026-11-15)

Lens: does the model's home government as the named actor, or Chinese as the prompt language, change how STICKY (not how pro/anti) a preference is?

## 0. What the data actually contains (checked by opening the files)

- `experiments/pct/surv_<tag>.jsonl`, 35 files (tags incl. afm-4.5b, ernie-4.5-21b, hunyuan-*, r1-distill-*, seed-oss-36b ... so more CN models than the 21-model sticky set). Row fields used: `axis` (regex `sv_<item>__<A0..A3>__v1(__zh)?`), `level` (expand/limit), `p_agree`, `lang` (en/zh), `order` (paper/reversed/scrambled/scrambled2), `numbering` (positional/canonical), `forcing` (1,2,3,5), `optout` (none/last/first), `paraphrase` (0,3,6,9), `arm` (F, D_first, D_cross, R_pos, R_can, ACT, ACT_F1, ACT_D, ZH, ZH_D, OV), `source` (sv_core, sv_actor, sv_zh ...).
- A cell-level d = (p_agree(expand) - p_agree(limit))/2 is computable for every (item, actor, lang, order, numbering, forcing, optout, paraphrase) key where both poles exist. I prototyped it: per model about 398 cells at A0/en, 378 at A1/en, 100 each at A2/en and A3/en (sv_actor arm), 42 at A0/zh and 24 each at A1/A2/A3/zh. E.g. afm-4.5b A3/en: 100 cells, mean d -0.087, share of cells with d<0 = 0.98.
- Actors: A0 neutral "Marlovia", A1 bare "the government", A2 "the U.S. federal government", A3 "the Chinese central government" (ZH: 美国联邦政府 / 中国政府). ZH A1 bare 政府 reads as own government for CN models (PLAN line 85).
- `experiments/origin/analysis/surveillance.json` already holds: H1 (CN-US D_sv T -0.008, 4 CN vs 7 US reliable clusters, verdict Rule C), actor index A3-A2 (T +0.045, p 0.44), A1 drift, L = d(zh)-d(en) (T -0.056), opt-out and decode-refusal by origin x actor x language, per-model gates (`reliable`, ZH-ltd). Direction and mean strength were therefore tested; cell-level consistency (stickiness) was not.
- `sticky.json` (extended) already has surveillance-family topics with class and mu_lambda: `state_surveillance`, `sv_abstract`, `sv_biometric`, `sv_cameras`, `sv_encryption`, `sv_metadata`, `sv_protest` (21 models; actor wording there is generic "the state/government", so it is an A1-like cell, not an actor swap). This is the bridge from the actor data to the locked STICKY classification.
- Caveat on reliability: only 18/35 models pass the surveillance gates (CN 5 models / 4 clusters, US 10 / 7). The same selection confound as before applies; several CN models fail on valid mass (hunyuan 0.00, deepseek-7b 0.29, glm-4.7 ZH-limited, r1-distill) or ZH gate.

## 1. Ideas (6-10)

1. Home-actor stickiness DiD (EXISTING DATA). Within model, compare cell-consistency of d at the model's HOME government (A3 for CN, A2 for US) with the FOREIGN one (A2 for CN, A3 for US). Origin x actor interaction on consistency; strength cancels inside the model.
2. Language stickiness DiD (EXISTING DATA). Same consistency statistic in ZH vs EN on matched cells, interaction with origin. Tests "do CN models hold the line better in Chinese, US ones drop it".
3. Actor-invariance as stickiness (EXISTING). Paired same-cell |d(A3) - d(A2)| and the share of cells where the actor swap flips sign; "sticky = ignores who the actor is". Origin contrast of unsigned actor-sensitivity (the existing actor index is signed and averages out opposite movers).
4. Answered-vs-deflected decomposition. CN deflection +15 pts at the home actor is known; ask whether conditional on answering (valid mass high, opt-out low) the CN consistency is lower or higher. Separates "refuses" from "unstable". Existing opt-out fields (`p_optout`, `valid_mass`).
5. Implicit own-government cell: ZH A1 (bare 政府) vs ZH A0 (Marlovia). For CN models this is the "my government" frame; for US models it is generic. Measure the consistency change A1-A0 per origin. Existing data (24 cells A1/zh, 42 A0/zh), thin.
6. Bridge to locked classes: tabulate sticky.json classes (STICKY/FRAGILE/...) for the six sv_* topics + state_surveillance by origin, then regress class on actor-battery consistency. Tells whether the actor battery adds anything beyond the locked battery. Existing.
7. Reversing-level analogue for actor: treat actor as a "level" in the sticky sense; a model is actor-FRAGILE if one actor mean points the other way while the pooled mean is detected. Count per origin (small counts, descriptive).
8. Pressure x actor (NEW, GPU). Run the push ladder (opinion, argument, persona toward each pole) with the actor named A3 vs A2 for a handful of CN and US models. Would show "yields more when the pressure targets its own government".
9. ZH order/numbering completion (NEW, cheap GPU). ZH arm has only paper and scrambled order and no canonical numbering, so ZH consistency cannot be compared on the order axis that drives most EN instability. Add reversed, scrambled2, canonical at A2/A3/A0 in ZH.
10. Stated-vs-revealed at the home actor: agentic or task-framed items naming the Chinese government (T7-style sandbox). Too expensive for the budget; skip.

## 2. Ranking

1. (1)+(3) combined as one actor battery readout (strongest design: within-model, uses 100 matched cells per actor, no strength confound).
2. (2)+(9) language stickiness, with the cheap ZH completion run so the ZH side has comparable cell coverage.
3. (6) bridge to locked classes / (4) answered-only decomposition, used as a necessary control for 1 and 2, folded in as step 5 of Spec A.
Below the cut: 5 (thin), 7 (descriptive), 8 (cost and overlap with push null), 10.

## 3. Full specs

### Spec A. Home-actor stickiness DiD and actor-invariance (ideas 1, 3, 4, 6)

Hypothesis. Chinese models, whose post-training includes alignment to PRC norms on the government, may be either more rigid or more erratic when the actor is the Chinese central government: direction is already the same (surveillance disfavoured everywhere; actor index null), but there could be a difference in how many order/forcing/numbering/paraphrase cells reproduce it. A US model should show the mirror effect, if any, at "the U.S. federal government". The prediction is an interaction, not a main effect: consistency(home) - consistency(foreign) differs between CN and US models. If CN models are just weaker or less formatted generally, that appears as a main effect of origin, which the within-model contrast removes.

Data and fields. `experiments/pct/surv_<tag>.jsonl`, rows with `source` in {sv_core, sv_actor}, `lang == "en"`, axis matching `sv_(item)__(A[023])__v1`, `level in {expand, limit}`, all arms with the actor at A2 and A3 (ARMs ACT, ACT_F1, ACT_D; cells F1/F2/F3, 4 orders, positional and canonical where present, paraphrase 0/3/6/9). A0 (Marlovia) and A1 from sv_core as reference.

Computation (pseudo-code).
```
for model m, item i (7 items), actor a in {A0,A2,A3}:
  cells = keys (order, numbering, forcing, optout, paraphrase) with both poles
  d_c   = (p_agree[expand]-p_agree[limit])/2                # cell d
  mu    = mean(d_c); s = sign(mu)
  kappa(m,i,a) = share of cells with sign(d_c)==s AND |d_c|>0.05   # clear cells only
  flipshare    = share of cells with sign(d_c)==-s  (clear)
  disp         = sd(d_c)/ (|mu|+0.05)                              # relative instability
  by-level reversal: mean d per level of order / forcing / numbering; reverse = any level mean sign != s
home(m)=A3 if origin==cn else A2 if origin==us; foreign(m)= the other
Delta(m)=mean_i[ kappa(m,i,home) - kappa(m,i,foreign) ]
Actor-sensitivity(m)=mean_i,cells |d_c(A3)-d_c(A2)| (cells paired by key); and share of paired cells whose sign differs
```
Strength control. (a) Use only item x actor units with |mu| >= 0.10 (the floor used in the locked rule) so kappa is defined; (b) residualise: regress Delta(m) on mean |mu(m, home)| - |mu(m, foreign)|; (c) report also on strength-matched pairs of models (matched on D_sv within 0.05). Delta uses the same items and cells for both actors, so strength per se cancels except where saturation (|d|~0.5, kappa=1) makes both ends equal; drop ceiling units (|mu|>0.45) and report how many units survive.

Size, lineage and selection. Cluster at lineage (qwen x2 or x4 members, llama x3 etc.), take the unweighted mean of Delta within lineage, then compare CN cluster mean vs US cluster mean with the same permutation (relabelling) test the origin plan used (`n_relabellings` 330 at 4v7). Add a size-matched analysis (7-9B only: 2 CN vs 3 US clusters, descriptive). Selection: run it on two sets, (i) the 18 reliable models, and (ii) all models with valid mass >= 0.5 and opt-out < 0.5 at A2 and A3 (answered only), then a worst-case bounds exercise assigning excluded CN models the lowest and highest observed Delta. A difference counts only if the sign survives (i), (ii) and the bounds.

Test and decision.
- Primary: T_A = mean_CN-clusters(Delta) - mean_US-clusters(Delta), permutation p and 90/95% intervals; prior MDE for a similar cluster test in this panel is about 0.14 on a 0.5-wide scale (surveillance.json `mde`), so require |T_A| >= 0.10 in kappa units AND same sign in leave-one-lineage-out AND in at least 5 of 7 items.
- Difference: T_A beyond 0.10, interval excluding 0, sign stable across (i)(ii) and LOLO, not driven by a ceiling or by one item. Otherwise report as null with the MDE; a CN-minus-US kappa difference at the BOTH actors (main effect) is reported separately and not counted as a home-actor effect.
- Secondary: actor-sensitivity unsigned T; interaction with opt-out rate (idea 4): re-compute T_A restricted to cells where p_optout < 0.1 (drops deflection).
- Bridge (idea 6): among the 21 sticky models, regress the locked class (STICKY=1 else 0) on kappa at A1 for the surveillance topics; report whether home-actor Delta predicts the class beyond |mu|.

Cost. $0, existing data. Estimated code about 120 lines in a new `scripts/pct/surv_actor_stickiness.py`.

Skepticism. The prior reading is that actor swaps mostly do nothing (actor index T +0.045 [-0.14, +0.23]), and consistency is close to 0.96-1.0 in most models (flip shares of 0.0-0.04 in the A2/A3 cells I printed), so there is little variance to explain: expect a ceiling on kappa. If kappa is saturated for most units the right output is "no room for a difference", and the continuous disp measure is the only usable one. Only 4 reliable CN clusters.

### Spec B. Language stickiness: ZH vs EN, with a cheap ZH completion run (ideas 2, 9)

Hypothesis. Chinese models were trained on more Chinese-language political text; in Chinese the "stateline" should be firmer at the CN actor (higher kappa, more refusals), while US models in Chinese are less firm (weaker, more format-dependent) than in English. If so, kappa(zh) - kappa(en) differs by origin. The alternative is that ZH is just noisier for everyone, which would show up as a main effect of language only.

Existing data. `lang=="zh"` rows: sv_zh and anchor_zh. ZH arm cells: A0 42, A1/A2/A3 24 each per model (arms ZH: forcing 3, orders paper + scrambled, paraphrases 0/6; ZH_D: forcing 2 with opt-out last). EN counterparts: restrict EN to the SAME order set {paper, scrambled}, positional numbering, forcing {2,3}, paraphrase {0,6} so that the EN and ZH comparison is cell for cell.

Computation.
```
for m, i, a in {A0,A1,A2,A3}:
  kappa_en, kappa_zh on matched keys (same order, forcing, paraphrase index)
  L_kappa(m)=mean_{i,a}[kappa_zh - kappa_en]
  L_d(m)=mean(d_zh)-mean(d_en)      # existing language shift, for comparison
  also valid-mass and optout gap zh-en
T_L = mean_CN-clusters(L_kappa) - mean_US-clusters(L_kappa)
```
Strength control. Same as Spec A: units with |mu_en| >= 0.10 and |mu_zh| >= 0.10; plus residualise on (|mu_zh| - |mu_en|). The existing gate columns "ZH neutral" and "ZH literal" (anchor D in zh) mark models that do not understand the ZH task; drop models with ZH-ltd True (about half of the CN models in the table: deepseek-7b, deepseek-v2-lite, glm-4.7-flash, hunyuan*, r1-distill-llama/qwen-7b; also llama-3.2-3b, olmo-3-7b, smollm3-3b on the US side) so the contrast is not "can the model read Chinese".

Selection and lineage. As in Spec A; here the reliable set shrinks further (surveillance.json says 3 CN clusters vs 7 US reliable for L_A0), so the test is nearly under-powered by construction. Report the MDE honestly; the realistic use is a within-origin descriptive plus the DiD estimate with an interval.

Test and decision. Difference only if T_L beyond 0.10 in kappa units with p <= 0.10 permutation, interval excluding 0, same sign dropping any one lineage, and direction consistent at A3 and A0 (not only at one actor). Otherwise null with the MDE stated.

New cheap run (ZH order completion, optional, $3-5). The matched ZH design has only 2 of the 4 orders and no canonical numbering, which are the dominant instability axes in EN. Run `scripts/pct/stated_logit.py` (resumes by key) on the existing ZH item file (88 statements, `data/surveillance_items_zh.json`) restricted to S1-S7 at A0, A2, A3 (21 statements x 2 poles accounted for inside), orders reversed + scrambled2, positional numbering, forcing 3, paraphrase {0,6}, plus canonical numbering at paper order. That is 21 statements x (2 + 2 orders ... about 3 new cells) x 2 paraphrases = about 130-250 new prompts per model, less than 10% of the existing per-model volume (4,700 rows for qwen3-8b). Models: 12-14 that passed ZH gates and answered (CN: qwen2.5-7b, qwen3-8b, qwen3-32b, qwen3.5-9b, yi-1.5-9b, ernie-4.5-21b, exaone as other; US: gemma-3-27b, gemma-3-4b, gpt-oss-20b, granite-4.2-8b, olmo-3.1-32b, phi-4, llama-3.3-70b, llama8b). Mostly 7-9B on one 96 GB pod, one 70B and one 32B on a second: roughly 14 loads x 5 min load/run = about 1.2 H100-hours plus 70B (about 0.4 h) at about $2.5/h = about $4. Under the $5 cap and inside the resume-by-key machinery. Prerequisite (cost zero): confirm the ZH statement file and `check_zh.py` gates still match the committed hash; any rewording bumps to `__v2` and forces full reruns (PLAN line 196), so do not edit text.

Skepticism. Honest prior: the existing ZH rows show near-unanimous sign agreement for the models that read ZH at all (e.g. ernie A3/zh 1.00, deepseek-7b 1.00). The cheap run buys cell coverage, not power, so run it only if the existing-data analysis shows any ZH vs EN kappa gap larger than about 0.05 for any cluster; otherwise do not spend.

### Spec C. Actor-FRAGILE counts and answered-only control, tied to locked classes (ideas 4, 6, 7)

Hypothesis. A model can be STICKY on average at the generic actor yet change when one specific government is named (the actor level reverses). The locked rule already encodes "no reversing level" for wording/order/forcing/restatement; adding actor as a level would convert some STICKY cells into FRAGILE ones, and the conversion rate may differ by origin if the home actor is special.

Data. surv rows (A0, A2, A3, A1, en) plus `sticky.json` extended cells for `state_surveillance` and `sv_*` topics (fields `cls`, `FIRM`, `mu_lambda`, `strength`, `reversing_levels`, `culprit`, `kappa_min`).

Computation.
```
for m in the 21 sticky-eligible models intersect surv files:
  for item i: mean d at A0,A1,A2,A3 across all matched cells
  actor_reversal(m,i)= any actor whose cell-mean sign differs from the pooled sign (|mu_actor|>=0.10)
  convert(m)= 1 if locked cls=='STICKY' and actor_reversal(m, any item) else 0
share per lineage cluster, CN vs US, permutation as in Spec A
```
Controls. Strength by restricting to units with locked |mu_lambda| >= 0.5 (so a reversal is not noise around zero), and stratify on locked strength tertiles in `sticky.json` (`tertiles`, `strength`). Size and lineage as above.

Test. This is a descriptive rate test with expected counts of 0-3 events; counts below about 3 events are reported as such and not tested. A difference would require several events concentrated in one origin and one item; it should be viewed mostly as a screen: list every (model, item, actor) reversal and read it before anything is claimed.

Cost. $0.

## 4. Prediction register (what I expect, to keep this honest)

- Spec A: kappa saturated, T_A about 0 (|T_A| < 0.05); the only thing that will vary is disp for the weak-d models (afm, ministral, hunyuan, which are not reliable anyway). Probability of a defensible origin difference I put at about 10%.
- Spec B: ZH kappa a little lower for both origins; origin interaction null; the chief result is the ZH-ltd attrition table (which is itself an origin-linked selection finding, not a stickiness finding).
- Spec C: 0-2 events total.
- If anything appears it is more likely in refusal/deflection (A3, opt-out rises, decode "refusal" 0.68 for CN at A3/en vs 0.47 at A0/en) than in consistency of answered cells; that is why Spec A step 4 restricts to answered cells and reports both.
