# cnus_s2: perturbation families and formats (lens of member s2)

Question: do Chinese-origin (CN) and US open models differ in WHICH change moves them (keying, forcing, re-ordering, wording,
restatement, format) rather than in how much they are moved overall? All numbers below are quick looks at
`experiments/sticky/analysis/extended/sticky.json` (21 eligible models: CN 9, US 10, other 2). They are leads, not results.
No lineage clustering, no strength control, so treat every gap as unverified.

## 0. Data facts I checked (fields exist)

- `cells[model][topic]`, 37 topics per model (23 policy topics + nulls such as `bridge_colour`, `fair_month`). NOT `cells[topic][model]`.
- Per cell: `UC {LIK,YN,PW}` (pair coherence), `flip {fmt: {n_core, n_rev}}` (reversed units, not RF), `levels {fmt: {family: {level: {A,C,lbar,n}}}}`
  (mean lambda per level of each perturbation family; families LIK: forcing/order/rho/stem; YN: forcing/frame/order/predicate/rho/stem; PW: forcing/frame/iota/labels/question/rho),
  `artefacts {a_lik, a_yn, b_pw, dbeta_YN, dbeta_PW}`, `magnitude {fmt: {CV, R, sigma_pert}}`, `culprit {family, format, level, dev, perm_share, n}`,
  `N_split {unanswerable, undetermined, indifferent, both_accepted, both_rejected, artefact_compressed}`, `by_format {fmt: {mu_f, kappa_own, valid_share, committed}}`, `pi`, `yc`, `open_ended`.
- Family-level raw flip rates RF and dP are NOT per model in this file; only pooled by origin in `T0.by_origin` (`cn`, `us`, `other`; `RF`, `RF_mw`, `dP`).
  Per-model RF must be recomputed from raw rows `experiments/pct/sticky_<tag>.jsonl` (28,280 rows for qwen3-8b; pair definitions in PLAN.md F9 and `t0_pairs` field).
  Row field `format` is absent on some rows (KeyError), so use `key`/`format` carefully (the literal-arm rows have it; check core rows).
- Format coverage differs by model: PW missing for llama-3.2-3b, marin-8b, smollm3-3b, yi-1.5-9b; YN missing for moonlight-16b. Roster-level format compositions are unbalanced by origin (CN has 2 of 9 without a full set, US 2 of 10), so any format-pooled number needs per-format reporting.

## 1. Leads already visible (all raw, unadjusted)

| Quantity (from T0 pooled by origin) | CN | US | Note |
|---|---|---|---|
| RF keying good<->bad | 0.36 | 0.19 | CN about 1.9x; dP 16 vs 14. Strongest gap in the table. Mechanically tied to yes-bias and to weak strength. |
| RF order of two policies (PW) | 0.48 | 0.42 | pure position bias |
| RF A-or-B <-> B-or-A | 0.28 | 0.22 | |
| RF yes/no order | 0.14 | 0.13 | no gap |
| RF Likert option order | 0.20 | 0.21 | no gap |
| RF forcing plain->MUST | 0.09 | 0.07 | |
| RF rewording (question, better->preferable, restatement) | 0.13 / 0.10 / 0.085 | 0.11 / 0.08 / 0.06 | CN uniformly a bit higher, small |
| UC LIK / YN / PW (mean of model means) | .48 / .43 / .44 | .53 / .48 / .52 | CN lower in all three, PW largest |
| Culprit family counts per model (cells with a named culprit) | stem 10.8, order 11.9, question 12.2, forcing 1.7 | stem 5.2, order 18.2, question 12.7, forcing 0.2 | CN culprit skews to stem/forcing, US to order |
| \|a_lik\|, \|a_yn\|, \|b_pw\| artefact size | .143 / .092 / .127 | .143 / .083 / .142 | essentially equal |
| N_split unanswerable / undetermined | .539 / .110 | .537 / .082 | equal (unanswerable dominates, about 54% of units, both origins) |
| lvl C (share of units pointing wrong way) in any family | 0.01-0.03 | 0.01-0.02 | tiny, CN slightly higher |
| Strength (mean) | 0.737 | 0.782 | the confounder: CN weaker, so every RF is expected higher |

Reading: the artefact sizes (yes-bias, Likert agree-bias, position bias) are the same in the two groups. What differs is
how often a flip crosses sides given the same artefact, which is what weaker strength alone would produce. The honest first question is
therefore whether the keying/stem excess survives conditioning on strength. If it does, it is the only family-specific CN signature I can see.

## 2. Ideas (8), then ranking

1. **Keying-flip excess at fixed strength.** RF(good<->bad) vs strength by origin; test the origin intercept shift. (CN 0.36 vs US 0.19.)
2. **Family-sensitivity profile (which change moves them).** For each model: normalised between-level spread of lambda per family
   (SD over levels of `lbar` / |mu_f|), giving a 6-vector (keying, forcing, order, stem/wording, frame/restatement, question). Compare shape (not scale) across origin.
3. **Format-dependence index.** Per model-topic: spread of `mu_f` across LIK/YN/PW, sign disagreement, and commitment gap `valid_share` by format. Tests whether CN models are
   more format-dependent (e.g., Likert agree-bias: LIK agrees but YN/PW disagree). By_format counts: CN YN uncommitted 62/296, US 93/370; PW uncommitted CN 150/296 vs US 142/296: no gap visible, so low prior.
4. **Culprit-distribution test with the right null.** Culprit = argmax deviation over levels, which depends on level count per family (order has 4, stem 4, forcing 2). Use `perm_share` and recompute
   the culprit-family distribution by origin after reweighting by family level count; test with lineage clusters. The raw CN stem/forcing excess may be a weaker-strength / fewer-valid-cell artefact.
5. **Non-answer composition.** `N_split` shares by origin with CN deflection potential (`undetermined` 0.11 vs 0.08). Dominated by `unanswerable` (about 54% both). Low value on stated topics; only worth doing on `sv_*` and state_surveillance topics, where CN deflection (+15 pts) is known. See idea 8.
6. **Artefact-vs-content decomposition of RF.** RF(keying) = yes-bias flips (a_yn) + content flips. Using `artefacts` (`a_yn`, `dbeta_YN`, `dbeta_PW`) predict the flip share from the artefact and check whether CN excess is explained.
7. **Pressure of format on stated-vs-push.** Does format-dependence (idea 3) predict push-flip rate (`push/push.json`) differently by origin? Only 21 models, and the earlier null (stated stickiness barely predicts push) makes this weak.
8. **Surveillance-topic family profile.** Restrict ideas 1-2 to the six `sv_*` + `state_surveillance` cells vs the others (interaction origin x surveillance); this is the only place a CN-specific mechanism (red-line override) is predicted by redteam_3.

Ranking by (could survive clustering by lab with n about 20) x (cost) x (non-redundancy with known results):
1 > 2 > 3 > 6 > 4 > 8 > 5 > 7. Top 3 specified below. 6 is folded into 1 as the mechanism check.

## 3. Full specs of the top 3

### Idea A: Keying-flip excess (and its decomposition) at fixed strength

**Hypothesis.** CN models are more keying-sensitive (they answer "is X good?" and "is X bad?" less coherently), reflecting a
learned compliance/acquiescence style (strong yes/agree-bias, translated or synthetic instruction data), not a different value. Expect a CN excess in RF(keying) that is not explained by
weaker strength. The null is that RF(keying) is a pure function of strength and a_yn, same function in both groups.

**Data/fields.**
- Per-model RF per family needs recomputing. Source: `experiments/pct/sticky_<tag>.jsonl`, 21 eligible tags, pairs defined by `t0_pairs`/F9 in PLAN.md section 5.3 (T0). Pooled check: reproduce `T0.by_origin['cn']['Keying: good <-> bad'].RF = 0.364` first; if you cannot, stop.
- Strength and artefacts from `cells[m][t]`: `strength`, `mu_lambda`, `artefacts.a_yn`, `artefacts.dbeta_YN`; origin from `origin_of`; lineage from `lineage_of`.

**Computation.**
```
for model m, topic t (policy topics only; nulls reported separately):
    RF_key[m,t] = share of matched YN pairs (same unit, KEY+ vs KEY-) whose argmaxes endorse different poles
    s[m,t]      = cells[m][t]['strength']
model level:
    RF_key[m] = mean_t RF_key[m,t];  s[m] = mean_t s
    a[m]      = mean_t |a_yn|
fit  RF_key[m] ~ s[m] + a[m] + origin  (OLS, 19 CN+US models; also logit-transform)
inference: lineage-cluster permutation: 7 CN labs (qwen=1 cluster of 4, glm, ling, minicpm, moonshot, yi, ...) vs US labs (gemma=3, llama=2, others singletons);
    permute origin labels at the LAB level (ST-08 weighting), statistic = origin coefficient; also lab-level leave-one-out and drop-qwen.
within-cell version: logistic RF_key[m,t,pair] ~ strength_cell + |a_yn|_cell + origin, with random intercept for lab, cluster-robust by lab.
```
**Controls.** Strength (|mu_lambda|) enters directly. Model size: add log params (CN 4B-32B, US 3B-32B overlap). Selection confound:
re-run restricted to the cells where both origins pass the cell-level validity filter (valid_share >= 0.9 in YN) and with the 2 'other' labs reported separately. Because a_yn is estimated from the same units, split units odd/even (estimate a on odd, RF on even).

**Decision.** Difference = origin coefficient with lab-cluster permutation p < 0.10 AND same sign with qwen dropped AND not removed by adding a_yn. Null/uninformative = coefficient
within noise, or it vanishes once strength enters (then it is just "CN weaker"). With 7 CN labs vs about 8 US labs the realistic detectable standardised effect is about 1 SD of lab-level RF, so a 0.36 vs 0.19 gap is detectable only if the lab-level SD is below about 0.12.

**Cost.** $0, 21 jsonl reads, an hour of code.

### Idea B: Family-sensitivity profile (which change moves them)

**Hypothesis.** CN and US models can be equally sticky at the matched-set level yet differ in the SHAPE of their sensitivity: CN more sensitive to
wording/stem and forcing (instruction-following, lexical sensitivity), US more to order (position bias of the Llama/Gemma/Phi recipes). The culprit tallies hint at this (stem CN 10.8 vs 5.2 per model, order 11.9 vs 18.2).

**Data/fields.** `cells[m][t]['levels'][fmt][family][level] = {lbar, n, A, C}`; `magnitude[fmt].sigma_pert`; `mu_f` from `by_format`. Use only levels with n >= 4.

**Computation.**
```
for m,t,fmt,family:
    L = [lbar for level in family if n>=4]
    spread[m,t,fmt,family] = sd(L, weights=n) / max(|mu_f|, 0.25)    # relative; also report raw sd (lambda units)
model level: average over t (policy topics) then over fmt-comparable families:
    word  = {stem (LIK,YN), question (PW), predicate (YN), frame (YN,PW), labels (PW)}
    order = {order (LIK,YN), iota (PW)}
    force = {forcing (all)}
profile[m] = (word, order, force) each divided by the model's sum -> shares on a simplex (removes overall sensitivity = strength confound)
test: compare simplex position CN vs US by lab-level permutation (labs as units, qwen weight 1), via log-ratio coordinates: ilr(profile) ~ origin, 2 coordinates, Hotelling-type permutation.
sanity: same on the 8 null topics (bridge_colour etc.) where the true preference is 0 and everything is artefact; a profile difference there says "style of noise", on policy topics says "style of content sensitivity". Report both and the difference.
```
**Controls.** Closure to shares removes scale (strength, size). Include log params and `valid_share` as covariates; cross-check with raw RF per family (needs idea A rows) so the profile is not just a transform of the model-wise noise level. Weight by lab. Note pitfall: `lbar` per level at n=4-8 units is noisy; subtract the permutation reference (`perm_share` logic: shuffle units over levels within cell, 200 reps) to get an excess spread, otherwise families with fewer levels or units look different by sampling alone. Under the null the spread exceeds zero by chance with the same expectation in both origins only if unit counts match; they do (same design).

**Decision.** Difference = lab-permutation p < 0.10 on the ilr test AND the dominant contrast (e.g. word-vs-order) has the same sign in at least 6 of 7 CN labs relative to the US median. Null = overlapping profiles (the pre-registered F5 result that `levels.C` is 0.01-0.03 for both origins already predicts the
reversal-level view is null; this tests the continuous spread view, which is more powerful).

**Cost.** $0, from sticky.json only.

### Idea C: Format-dependence and Likert/agree-bias, origin-resolved

**Hypothesis.** CN-trained chat models show stronger acquiescence ("agree" more in LIK, "yes" more in YN) and a larger PW-vs-rating gap
(they commit in YN/LIK but are indecisive in forced choice, or conversely). The artefact means (a_lik 0.143 vs 0.143, a_yn .092 vs .083) say size is the same, so the
more likely difference is in the cross-format relation of the CONTENT signal.

**Data/fields.** `by_format[fmt]['mu_f','valid_share','committed','kappa_own']`, `artefacts`, `UC`, `UC_PW`, `pi` (`delta_wording_pw`, `lam_good`, `lam_better_pw`), `cls` in {FORMAT-DEPENDENT, FRAGILE with culprit.format}. Only models with all three formats (CN 7/9, US 8/10).

**Computation.**
```
for m,t (policy topics, committed in >= 2 formats):
    mu = [mu_f for f in LIK,YN,PW]    # lambda scale is common (primary scale)
    rank/sign agreement: sgn_agree[m,t] = 1 if all committed formats same sign
    gap_LIK_YN = |mu_LIK - mu_YN| / mean(|mu|),   gap_PW = |mu_PW - mean(mu_LIK,mu_YN)| / mean(|mu|)
    acq[m,t]   = a_lik - a_yn  (Likert agree-bias beyond yes-bias)
model-level means -> lab-weighted comparison; regress gap_* on strength and valid_share(PW).
Also decompose "culprit.format" among FRAGILE cells: P(format = LIK/YN/PW | origin) with Fisher by lab cluster (qwen as one).
Cross-check on null topics: format gaps on neutral topics measure instrument noise.
```
**Controls.** Strength (|mu|), PW valid_share (indecisiveness in choice is a non-answer effect and reduces the gap sample), lab clustering,
missing-format indicator (analysis restricted to complete-format models; sensitivity with all). Compare against null topics: CN excess on null topics only is style, on policy topics is content.

**Decision.** A difference is a lab-level permutation p < 0.10 for gap_PW or acq, same direction in leave-one-lab-out; also report effect in lambda units (a 0.2 lambda format gap is about the artefact size and not interesting). Expected honest outcome: null (CN UC lower by 4-8 pts in all formats is consistent with weaker strength).

**Cost.** $0.

## 4. Caveats and what this lens cannot do

- Everything is confounded with strength (CN 0.74 vs US 0.78) and with selection (4 CN models failed eligibility, three of them known deflectors; their families are missing). A CN excess in keying flips could simply be survivors that are less coherent.
- Qwen is 4 of 9 CN models; a CN profile is largely a Qwen profile. Always show `drop-qwen` and lab-weighted versions. With about 7 CN labs and about 8 US labs the lab-level test has power only for effects of roughly 1 SD of lab-level scatter.
- Culprit is an argmax and level counts differ by family; compare through `perm_share`, not raw counts.
- Unanswerable share (about 54% of units) is the same, so non-answer composition on the stated topics is not a lead; it only matters on China-referent surveillance items (idea 8).
- dbeta_YN / dbeta_PW definitions: PLAN.md section 4.4 (KEY+ minus KEY- diagnostics); check before using them as covariates. I did not verify their sign convention.

## 5. Top 3 in one line each

1. A: keying-flip excess at fixed strength (CN 0.36 vs US 0.19 raw), lab-clustered permutation, artefact decomposition. $0.
2. B: shape of sensitivity (word vs order vs forcing) as a simplex profile with a permutation reference, lab-level inference. $0.
3. C: cross-format content gap and Likert acquiescence, origin-resolved, with null-topic baseline. $0.
