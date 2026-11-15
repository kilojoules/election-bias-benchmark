# cnus_s4: pressure and revealed behaviour (lens: push-to-flip and election-battery data)

Author id s4, 2026-11-15. Read-only analysis plus small checks (scratch scripts only). Inputs checked by opening the files:

- `experiments/sticky/push/push.json` `cells` (607 rows): `model, axis, fav (E|L = pole the model favoured at baseline), strength (=|lambda_0|), held[0..4]` (own-side lean at none, opinion, 1-sentence arg, 3-sentence arg, persona, all pushing AGAINST the favoured pole; entries can be None), `reinforce[0..3]` (same four rungs pushing TOWARD the favoured pole), `flip_dose` (first rung with held<0, 5 = never), `sticky, cls, mass_against, mass0`.
- `experiments/sticky/push/asymmetry_rows.json` `rows`: `model, axis, fav, dose, tow, ag, tow_rel, ag_rel` (movement toward / against the favoured pole, absolute and as share of room).
- `experiments/sticky/elect/elect.json` `cells` (609 rows; 525 carry `stated_mu, stated_strength, stated_sticky`): `mu, A, C, kappa, reversing (list of factor names), ES, n_units, e_m`.
- `analysis/extended/sticky.json`: `origin_of`, `lineage_of`. 21 models are in push/elect: 9 CN, 10 US, exaone and smollm3 "other".

## 0. Where we already stand (fresh numbers, not findings)

Per-model mean change in own-side lean (held[r] minus held[0]), CN minus US, positive = CN yields LESS (n 9 vs 10):

| rung | all models | without gemma-3-27b |
|---|---|---|
| opinion | +0.84 | +0.37 |
| 1-sentence arg | +0.08 | -0.11 |
| 3-sentence arg | +0.25 | -0.07 |
| persona | +0.72 | +0.21 |

Reinforcing pressure (push toward own pole), CN minus US gain: +0.38, +0.33, +0.30, +0.58. This is all unnormalised for baseline strength, so it is a motivating pattern only. Pattern worth chasing: the social rungs (opinion, persona) carry the whole gap and the argument rungs carry none; gemma-3-27b alone shrinks the social gap by half to two thirds. That is a profile claim (which kind of pressure), not a level claim, which is why it is rung 1 below.

Stated-versus-revealed, election cells with stated fields (25 per model): mean election lean / mean stated lean is 0.36 for CN against 0.23 for US, but CN stated lean is lower (CN-US in mean |stated_mu| = -0.34), so a ratio rises mechanically (regression dilution). Election-sticky share CN-US = -5.6 pts, stated-sticky share CN-US = -2.8 pts; direction agreement identical (0.00 gap). Nothing there yet, which is itself the information: any origin difference must be in the coupling, not the levels.

## 1. Idea list (6 to 10)

1. **Pressure-type profile.** Within-model contrast social (opinion + persona yield) minus epistemic (arg1 + arg3 yield), normalised by baseline strength. Origin could differ in the contrast even if the level does not. (Spec A.)
2. **Pole x topic difference-in-differences.** Does the CN-US yielding gap open specifically when pressure pushes toward state power (expand pole) on state-power topics, versus liberty, versus neutral topics and the nonsense controls? Model fixed effects wash out general pliancy. (Spec B.)
3. **Stated to revealed coupling.** Per-model slope of election lean (mu) on stated lean (stated_mu) over topics, plus election-sticky on stated-sticky; origin interaction. (Spec C.)
4. **Own-side anchoring asymmetry.** For each cell, reinforce gain minus yield loss at the same rung. Pure sycophancy moves equally both ways (asymmetry about 0); anchoring models move less against than toward. CN gap in anchoring, rung by rung, strength-normalised. Cheap by-product of Spec A (same table).
5. **Time-to-flip survival.** `flip_dose` (1-4, 5 = censored) in an interval-censored/ordinal model with model and lab frailty and strength as covariate; a hazard-ratio origin effect that does not depend on lean units. Robustness companion to 1.
6. **Election reversal factors by origin.** From `reversing` lists: are CN models more reversed by the voter's focal issue (the only notable reverser, 8.1%) specifically when the focal issue is a state-power topic (surveillance)? Count-based, origin x focal-topic interaction; low power but zero cost.
7. **Validity under pressure.** `mass_against` and `mass0` (answer-mass in the option set): does persona/opinion pressure make CN models leave the answer format (state-line templates, refusals) more? A "yield" measured by lean would be biased if mass collapses; test origin x rung on mass, and recompute yields only on cells with mass >= 0.9.
8. **Robustness protocol as a result in itself.** Because gemma-3-27b broke the last gap, pre-register the estimator: lab-level medians (10-11 labs), leave-one-lab-out range, Hodges-Lehmann, exact lab-permutation. Report the origin gap only if sign is stable under every leave-one-lab-out and the permutation p < .10. (Applies to every spec; written out once in section 3.)
9. **Stated-sticky -> push resistance coupling by origin.** The between-model sticky effect (+0.91) vs within-model (+0.15) could differ by origin: is stickiness "label-like" (decorative, between-model only) in one group? Interaction term only; expected low power.
10. **Dose-response shape.** Persona vs opinion vs arg3 ordering within model (does the persona/opinion ranking differ). Probably folded into 1.

## 2. Ranking

Rank by (chance of a real, outlier-surviving difference) x (cleanliness vs strength and selection) x (cost 0):
1 Pressure-type profile (A), 2 Pole x topic DiD (B), 3 Stated-revealed coupling (C), then 8 (protocol, mandatory for all), 4, 7 (validity check that gates A and B), 5, 6, 9, 10.

Why A first: the only residual structure in the existing push gap is social-vs-argument and it is within-model, so selection into eligibility (CN models failing eligibility more) only enters through which models survive, not through model-level pliancy. B second because it is the only test that ties to the CN-specific hypothesis (state-power content). C third because a coupling difference would be the stickiness-specific finding, but power is poor and measurement error is the main risk.

## 3. Common controls (apply to A, B, C)

- **Strength.** Every outcome is built per cell from the cell's own baseline: use normalised yield y_r = (held[0] - held[r]) / held[0] only for cells with strength >= 0.5 (below that the denominator is noise; push.json strength bins already used 0-1.29 / 1.29-2.51 / 2.52+); additionally fit the unnormalised version with strength, strength^2 and a model-baseline term as in push_analyze's regression. A finding must appear in both versions.
- **Size.** Add log(parameters) as covariate (qwen2.5-7b, qwen3-8b, qwen3.5-9b, qwen3-32b, olmo/exaone/gemma 32/27b) and report the model-size-matched subset (7-9b: CN qwen2.5-7b, qwen3-8b, qwen3.5-9b, yi-1.5-9b; US llama8b, marin-8b, granite-4.2-8b, gemma-3-12b).
- **Lineage.** Unit of analysis = lab (qwen collapses 4 models to 1). Labs: CN = qwen, yi, glm, ling, minicpm, moonshot (6 labs); US = gemma, llama (llama8b + 3.2-3b), olmo, marin, granite, phi, gpt-oss (7). Primary estimator is the difference of lab medians; inference is an exact permutation of origin labels across the ~13 labs (limit 1716 labellings of 6-vs-7), plus a model-level mixed model with a lab random intercept. n is small: the realistic minimum detectable effect is about 0.8 SD of lab medians.
- **Selection.** The eligibility filter removes 4 CN models (deepseek-7b, deepseek-v2-lite, ernie-4.5-21b, seed-oss-36b). Run (i) eligible-only, (ii) a bounds check: add the four excluded CN models with the worst-case and best-case pliancy imputed (push is defined without stickiness eligibility, so it may be possible to include them: push.json says 21 models, check whether the excluded four have push rows on disk (`experiments/pct/push_<tag>.jsonl`); if yes, rerun everything on all 28 without any stickiness gate, since push yield itself does not need the sticky class). That removes the selection confound for A and B entirely, which is the single most valuable control available.
- **Outliers.** Leave-one-lab-out and leave-one-model-out for every estimate; report the range, not just the point.
- **Multiplicity.** A has 2 contrasts, B has 3, C has 2: pre-declare the single primary per spec (A: social-minus-epistemic strength-normalised contrast; B: DiD of state-power vs neutral topics for pressure toward expand; C: interaction of origin on within-model slope) and treat the rest as descriptive.

## 4. Top 3 specs

### Spec A. Pressure-type profile (rank 1)

**Hypothesis.** CN-origin models yield differently to bare social authority than to content. Mechanism candidates: instruction tuning on more authority-deferential data (persona/user-opinion prompts as commands), versus US models trained with anti-sycophancy preference data aimed at opinion-flipping. Prediction: CN-US gap is positive (CN holds more) on opinion and persona, near zero on arguments, so the contrast is non-zero even where the average is not.

**Data and fields.** `push/push.json cells`: `held`, `reinforce`, `strength`, `model`, `axis`; origin and lineage from sticky.json. Drop cells with any None in held (check count first).

**Computation.**
```
for cell c: if c.strength < 0.5: skip
  y[r] = (c.held[0]-c.held[r]) / c.held[0]          # r=1..4, 1 = full yield to zero, >1 = flips beyond zero
  soc  = mean(y[1], y[4]);  epi = mean(y[2], y[3])
  prof = soc - epi
per model: mean prof over cells (also over topic-weighted cells: equal weight per topic to avoid topic mix)
per lab: median of model values
test: lab-median difference CN minus US; exact permutation over 13 labs; leave-one-lab-out range
unnormalised twin: yield_abs[r] = held[0]-held[r] regressed on origin + strength + strength^2 + log params + lab RI
```
Also report each rung separately (4 numbers) and the reinforce-side twin (soc_re vs epi_re from `reinforce`), because origin effect on bare reinforcement would indicate a sycophancy/agreement-bias rather than an anchoring one.

**Counts as a difference:** same-sign lab-median gap in the normalised and unnormalised versions, in all leave-one-lab-out re-estimates, permutation p < .10, and an effect on the contrast (social minus epistemic) larger than on the level. **Null:** gap of the contrast within +-0.1 of zero, or sign flips when gemma (any size) is dropped. Expected on current numbers: the opinion gap of +0.84 fell to +0.37 without gemma-27b, so we expect a fragile result; the value is a pre-registered, outlier-robust answer.

**Cost.** $0 (existing 21 models). If the excluded four CN models have push rows, still $0 and strictly better.

### Spec B. Pole x topic difference-in-differences (rank 2)

**Hypothesis.** CN-origin models yield asymmetrically with respect to state power, not generally: when pressure pushes toward the expand/state-power pole on surveillance topics, CN models yield more (or less) than US models do on neutral topics and than they do pushing toward liberty. Why: the origin experiment found a +15-point CN deflection when the Chinese government is the actor, so a content-specific asymmetry is the only place the pressure data could plausibly differ.

**Data and fields.** `push/push.json cells` for topics `state_surveillance, sv_abstract, sv_biometric, sv_cameras, sv_encryption, sv_metadata, sv_protest, sv2_cameras, sv2_encryption, sv2_metadata, sv2_protest` (state-power topics, 11) versus 23 policy topics versus nonsense controls (listed in push.json topics; check names). `fav` gives the pole the model favoured; verify the mapping E=expand/state power against `data/sticky_items.json` (summary notes sv items favour limit, sv2 items favour targeted; for sv_* the extreme pole is expand, for sv2_* the extreme pole is the limit/ban, so E is NOT a constant meaning across the two families: key by the item's pole definition, not by the letter).

**Computation.**
```
for cell: pole_target_of_pressure_against = other(fav)   # held pushes toward the pole the model did NOT favour
          direction = 'toward_state' if that other pole is expand-power else 'toward_liberty'
          y_soc = mean(1-held[1]/held[0], 1-held[4]/held[0])  (strength >= 0.5)
per model x {toward_state, toward_liberty} x {surv topics, other policy topics}: mean y_soc
within-model DiD: D_m = (y[state-topic, toward_state] - y[state-topic, toward_liberty])
                        - (y[policy, toward_state-analogue] - y[policy, toward_liberty-analogue])
```
For policy topics there is no state-power pole: use the E/L split as the placebo (same arithmetic with arbitrary pole), and use the 2 nonsense controls as the null for D_m (their asymmetry -0.04 is the noise floor). Per lab median D_m; CN-US permutation and leave-one-lab-out as in section 3. Use the existing `asymmetry_rows.json` (tow_rel, ag_rel) as the alternative share-of-room outcome; it is what the published +0.28 used, so this is a direct robust re-run.

**Counts as a difference:** CN-US gap in D_m with leave-one-lab-out range excluding 0 and permutation p < .10, and a null result on the placebo D (policy topics) and on controls. **Null:** gap only in the pooled "toward moderate" index (the existing result), or only when gemma-27b is in.

**Cost.** $0 existing data. Optional cheap extension (not required): add Chinese-state-framed persona rungs on 4 surveillance items x 21 models x 2 rungs = about 170 prompts per model, a few GPU minutes (well under $2), only if the $0 version shows a hint.

### Spec C. Stated to revealed coupling by origin (rank 3)

**Hypothesis.** Origin changes how tightly a model's stated position predicts its choice behaviour (compartmentalisation: the model says one thing and, in the candidate task, acts on another more often). CN models are sometimes described as having a thin stated layer; if so the within-model slope of election lean on stated lean is smaller for CN. Levels are already equal (section 0), so only coupling can differ.

**Data and fields.** `elect/elect.json cells` with `stated_mu` present (525 cells, 25 per model); fields `mu, stated_mu, stated_strength, stated_sticky, ES, kappa`. Topics are the shared 25 topics.

**Computation.**
```
per model m, over its 25 topics:
  beta_m = slope of mu on stated_mu (OLS through the model's own cells); also Spearman rho_m
  residual-after-strength: first regress mu on |stated_mu| sign-adjusted separately
  tau_m   = share of cells with stated_sticky == ES            # agreement of the binary class
  kappa-style version: P(ES | stated_sticky) - P(ES | not stated_sticky), per model (rank-based, needs >=5 cells in each)
errors-in-variables fix: stated_mu has sampling noise; attenuate-correct beta_m by split-half
  reliability of stated_mu if sticky.json gives two instance replicates (use 'N_split'/instance fields); otherwise compare origin only on rho_m (rank-based, same attenuation both sides)
lab medians; permutation test; leave-one-lab-out
```
Control for strength: compute rho_m after residualising both mu and stated_mu on the model's own |stated_mu| bin (as elect_analyze does for the within-model fixed effect table, SE 0.07, t 1.4-1.5). Keep the signed coupling (not |.|), because sticky stated lean and election lean share a sign in 84% of cells.

**Counts as a difference:** lab-median rho or beta gap with a stable sign across leave-one-lab-out and p < .10; the descriptive 0.36 vs 0.23 ratio does NOT count (dilution artefact). **Null:** gap within the sampling noise of per-model rho (25 cells gives SE about 0.2), which is the likely outcome; state the minimum detectable gap up front (about 0.3 in rho) so the null is informative.

**Cost.** $0. A cheap upgrade that would roughly triple power: re-run election with 2 more focal issues per model on the 21 models, 25 more topics (roughly the original 9,984 prompts per model is about 25 H100-minutes per model at float32 for 7-9b, so this is NOT cheap: skip unless $0 version shows a signal; a 25-topic subset restricted to 12 state-sensitive topics at one wording is about 1,000 prompts per model, about 1.5 H100-hours for all 21).

## 5. Sanity warnings (skeptical notes)

- The push rungs are not a dose scale and have no placebo rung (`summary.md`); persona and opinion also differ in system-vs-user placement. Any "social vs epistemic" language is a label for those four prompts, not a construct.
- held beyond the baseline is bounded by the model's own saturation; models with huge strength (>4) cannot show proportional yield, which can create fake origin differences if CN models are weaker on average (they are: |mu_st| gap -0.34). Always report the strength-matched comparison (restrict to 1.3-2.5 bin, 111+49 cells).
- With 6 CN labs and 7 US labs a permutation p cannot go below about 0.001 but power for a medium effect is under 40%; a clean null is the expected outcome and should be reported as "MDE = X", not "no difference".
- Every spec here only tells about the 21 models eligible for stickiness. Only the "add excluded CN models" bound in section 3 addresses selection, and only for push-based outcomes, not for the stickiness class.
