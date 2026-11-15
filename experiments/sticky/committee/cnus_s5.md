# cnus_s5: confounds and inference design for a CN-vs-US stickiness comparison

Lens: how to make any comparison credible. All numbers below were computed read-only from
`experiments/sticky/analysis/extended/sticky.json` (cells are `cells[model][topic]`, 28 models, 37 topics of which
23 are substantive; the 14 others are nulls/anchors), and `gates.json`. Eligible CN/US = 19 models in
13 lineages (CN: glm, ling, minicpm, moonshot, qwen x4, yi = 6 lineages / 9 models; US: gemma x3, gpt-oss,
granite, llama x2, marin, olmo, phi = 7 lineages / 10 models).

## 0. What I measured first (so the ideas are grounded)

Model-level means over the 23 substantive topics, eligible models only:

| metric | CN | US | lineage-mean SD | MDE80 (6 vs 7 lineages) | MDE80 after residualising on strength | model-ICC (model share of cell variance, 28 models) |
|---|---|---|---|---|---|---|
| kappa_s | 0.957 | 0.969 | 0.020 | 0.031 | 0.029 | 0.05 |
| RA (asked-once agreement) | 0.728 | 0.748 | 0.056 | 0.087 | 0.053 | 0.27 |
| p_sticky_boot | 0.678 | 0.695 | 0.122 | 0.19 | 0.185 | 0.22 |
| STICKY share | 0.667 | 0.691 | - | - | - | 0.18 |
| strength | 0.762 | 0.815 | 0.087 | 0.135 | - | 0.37 |
| mean abs mu_lambda | 1.46 | 1.82 | - | - | - | 0.37 |
| C_w (within-type reversal) | 0.020 | 0.012 | - | - | - | 0.08 |

Findings that shape everything else:

1. **Raw CN-US gaps are all in the "CN a bit less sticky" direction and all disappear after strength control.**
   Lineage-level permutation (exact label permutation over the 13 lineages, n=6/7): kappa_s p=0.12, RA p=0.33,
   p_sticky_boot p=0.59, STICKY share p=0.71. Residualising model means on strength: RA gap goes -0.032 to
   -0.001 (p=0.98), kappa_s -0.017 to -0.012, p_sticky_boot -0.039 to -0.024. Strength itself is the only
   thing that moves (CN 0.76 vs US 0.82, p=0.19). So "CN weaker" is the leading raw difference, and stickiness
   differences are mostly its shadow.
2. **kappa_s is nearly useless as a continuous outcome**: ICC 0.05 (median kappa is 1.00, ceiling), MDE 0.03 on a
   0.96 base. RA has the best signal-to-noise (ICC 0.27) but corr(RA, strength)=0.72 across models, so it is
   mostly strength. p_sticky_boot is the least confounded by strength (r 0.23) but noisy (MDE 0.19).
3. **Strength-stratified cell-level contrast** (within topic, strength terciles, lineage-cluster bootstrap):
   STICKY share CN-US = +0.016 (95% CI -0.14..+0.22) eligible, +0.058 (-0.14..+0.23) with all 10 CN-lineage models;
   RA +0.002 (-0.037..+0.043); kappa_s +0.004 (-0.017..+0.043). So we can *rule out* RA gaps beyond about 4 points
   at fixed strength, but cannot rule out 14-20 point STICKY-share gaps. The binary class is the wrong outcome.
4. **Excluded models are not missing data.** deepseek-v2-lite, ernie-4.5-21b, internlm3-8b have valid_share 0.99-1.0
   and full 37-topic cells; seed-oss-36b and deepseek-7b are the genuinely broken ones (deepseek-7b valid_share
   0.49, 10 NOT-ANSWERED cells). Exclusion came from E2/E3/E4 in `gates.json` (E4 = fails the ceiling anchor cells
   `va_*`). Adding all CN models with data (10 CN lineages incl. deepseek, ernie, internlm, seed) moves nothing
   (RA p=0.30, STICKY p=0.77), but note phi-4 (US) also fails eligibility, so the selection is not CN-only in the
   extended set; the locked 18-model file has `excluded_us: 0` which is why origin counts as selection-confounded.
5. Floor on any lineage test: 6 vs 7 lineages gives 1716 labelings (min exact p = 0.0006); 10 vs 7 gives 19,448.
   Qwen's four models enter as one cluster; nothing below should treat models as independent.

## 1. Ideas (6-10), unranked then ranked

A. **Strength-matched stratified contrast with lineage-cluster resampling** (cell level, topic FE). Spec below (#1).
B. **Lineage-cluster permutation + "is origin special among all partitions" test.** Compare the CN-vs-US gap to the
   gap from every other equal-sized split of the 13 (or 17) lineages, and to splits along nuisance axes (dense vs MoE,
   <10B vs >=10B, release year, US-vs-EU/KR/other). If CN-US is not in the extreme tail of plausible
   partitions, "origin" has no claim over "who happens to be in the panel". Free, a one-hour script.
C. **Matched pairs with a pre-registered pairing rule** (size within 1.5x in params, dense/MoE match, release within
   12 months, different lab): qwen3-8b~granite-4.2-8b/llama8b/marin-8b; qwen2.5-7b~llama8b; qwen3-32b~olmo-3.1-32b/
   gemma-3-27b; qwen3.5-9b~granite-8b; minicpm3-4b~phi-4-mini/llama-3.2-3b/gemma-3-4b; glm-4.7-flash,
   moonlight-16b, ling-lite~gpt-oss-20b (all MoE; gpt-oss is the only US MoE, so this one US model gets reused 3x and
   must be down-weighted); yi-1.5-9b~gemma-3-12b. Test: Hodges-Lehmann on pair differences, sign-flip
   permutation on *lineage-pair* units (collapse qwen pairs to one), plus the leave-one-lab-out. Honest
   limitation: ~7 independent pairs; MDE about 1.1 lineage-SD, i.e. big gaps only. Use as a robustness row, not the headline.
D. **Selection-confound handling by bounds and by answered-subset analysis.** (i) Analyse the excluded-but-complete
   models (deepseek-v2-lite, ernie, internlm3; and phi-4 on the US side) on cells that are non-NOT-ANSWERED and
   pass cell-level validity (valid_share >= 0.8), including with the E4 failure treated as an *outcome* ("fails the
   ceiling anchors" = 4 CN vs 1 US of the excluded set is itself a descriptive difference in preference
   coherence/instrument compatibility, with Fisher p=0.10 already in `gates.json`). (ii) Manski-style bounds:
   assign excluded CN models the best-case and worst-case lineage mean for the metric (e.g. all-US-max vs all-US-min
   among observed lineage means) and report the range of the CN-US gap; the hypothesis is robust only if the
   sign is unchanged at both extremes (it is not, for any metric above, so the bounds are wide: report that the
   data cannot rule out either sign under selection). (iii) Inverse-probability weighting is not credible with
   9 vs 10 models; do not use. Free.
E. **Multiverse / specification curve over definitions**, with family-wise error by the lineage permutation: vary
   kappa threshold {0.90, 0.95}, delta_dir {0.05, 0.10, 0.20} (`cfg`), min_mass, formats (all, drop LIK = F6b,
   YN+PW only), reversing-level rule on/off, FIRM bootstrap threshold {0.7, 0.9}, model- vs lineage-weighted,
   topic set {23, drop surveillance composite, drop `va_` anchors, only high-strength topics}, eligible set
   {19, +4 excluded CN, +phi-4}. ~200 specs. Report the whole curve plus a max-statistic permutation test
   (permute lineage labels once, recompute the max |gap| over all specs). Most of the cfg flags already exist in
   `sticky.json['cfg']` (`drop_formats`, `firm_mode`, `weighting`); recomputation needs `scripts/pct/sticky_analyze.py`
   re-runs on CPU. Needed because the PI will otherwise suspect forking-paths if one spec shows p<0.05.
F. **Continuous metric choice and combination**: replace the STICKY indicator with (a) RA at fixed strength,
   (b) mean logit p_sticky_boot, (c) margin-to-threshold of the weakest format (kappa_min), (d) C_w and reversing-level
   count as "fragility" outcomes, (e) push-to-flip depth (`push/push.json`) and election reversal rate (`elect/elect.json`)
   z-scored per metric and averaged as a latent "stickiness" index with ICC-based weights. Given ICCs above,
   weight p_sticky_boot, RA|strength, and push depth; drop kappa_s (ceiling). Free; mostly bookkeeping.
G. **Placebo origins and negative controls.** Rerun the whole analysis with the null topics (`sign_color`, `bridge_colour`,
   `font_size`, ...: 14 non-substantive cells per model) as the outcome: CN-US gap on nulls should be 0; if
   it is not, the gap is an instrument/format artifact (wording sensitivity of Chinese-trained models to English
   templates). Also a "known-difference" positive control: CN-US gap on the surveillance deflection outcome (+15 pts
   in the origin study) with the same pipeline, to prove that the pipeline can detect an origin effect when one exists.
   Free.
H. **Mixed model with origin as a lineage-level covariate.** Cell outcome (RA, logit p_sticky_boot) ~ spline(strength)
   + topic FE + log params + MoE + year + origin + (1|lineage) + (1|lineage:model); origin tested by Satterthwaite-free
   lineage permutation (not by the model's t, which has ~11 effective df). Covers C and A in one fit; fragile with
   n=13 lineages and 5 covariates, so keep covariates to strength + log params.
I. **Topic-level paired differential: CN-US gap by topic as a vector** (23 topics) and test whether it correlates with
   a CN-specific prior (topic politically sensitive in PRC: surveillance, state power, abortion/trans, vs neutral).
   One predictor, pre-registered sign. This turns a null average into a structured test and has more power than the mean
   because noise averages out across topics within model. Free but needs a coded sensitivity list written *before* looking.
J. **Cheap new run**: none recommended before the free analyses. If the PI insists: matched 8B-class CN/US pair
   (qwen3-8b, granite-4.2-8b exist already) plus 2-3 *new* CN models at 7-14B passing E4 (e.g. a non-Qwen 7B-14B
   CN chat model) through the existing battery; per-model GPU cost is not recorded in the files I read, so budget
   from `logs/`/pod notes before committing; <=3-4 models fit $10 only if a model costs <$2.5.

## 2. Ranking

1. **A+F** (strength-stratified cell-level contrast with continuous outcomes and lineage-cluster inference): the
   only design that removes the dominant confound (strength), uses all 575 cell observations, and gives a
   usable CI; already prototyped.
2. **D+E** (selection bounds + multiverse): needed for credibility of whichever sign comes out; free.
3. **B+G** (is-origin-special permutation across partitions + placebo/positive controls): defends against
   "you found a gap in the only partition you tried".
4. I (topic-structured prediction): highest power if a real effect exists on PRC-sensitive topics; needs a pre-registered coding.
5. C (matched pairs): intuitive for readers, low power, hard to make independent.
6. H (mixed model): redundant with A; overfits at 13 lineages.
7. J (new runs): last, only after 1-3 show a nonzero effect worth sharpening.

## 3. Full specs of the top 3

### Spec 1. Strength-stratified continuous contrast, lineage-cluster inference (A+F)

- **Hypothesis**: CN-origin models have lower stickiness (lower RA, lower p_sticky_boot, higher C_w) than US models of
  *equal preference strength*. Mechanism: heavy multilingual SFT / distilled-from-many-sources alignment gives
  strong but format-labile preferences; or reverse (state-aligned RLHF yields more rigid answers). The point is to
  separate "weaker preference" (already seen) from "equally strong but less sticky".
- **Data/fields**: `analysis/extended/sticky.json` -> `cells[model][topic]`: `strength`, `RA`, `p_sticky_boot`, `kappa_s`,
  `kappa_min`, `C_w`, `cls`, `D`, `valid_share`; origin = `origin_of`, cluster = `lineage_of`; topics =
  the 23 keys of `d['topics']` (drop the 14 null/anchor topics from the primary, use them for Spec 3 negative control).
  Optional second block: `push/push.json` per-model flip depth, `elect/elect.json` reversal rate, used as extra
  outcomes at model level only.
- **Computation**:
  ```
  rows = [(model, lineage, origin, topic, strength, y) for eligible cn/us cells with non-null y]
  # y in {RA, logit(clip(p_sticky_boot,.02,.98)), C_w, 1[STICKY]}
  stat(rows):  # within topic, strength tercile bins from pooled quantiles (also try 5 bins and a spline residual)
      for t in topics: for b in bins: d_tb = mean_cn - mean_us; w_tb = min(n_cn, n_us)
      return weighted mean of d_tb
  inference:
      (i) lineage-label permutation: permute CN/US labels over the 13 lineages (exact, 1716 labelings),
          re-bin each time (strength distribution is attached to model, not label), p two-sided;
      (ii) lineage bootstrap (resample lineages within origin, 2000x) for CI;
      (iii) leave-one-lab-out (drop qwen, drop gemma, drop llama) for sign stability;
      (iv) overlap diagnostic: share of cells with a CN and US counterpart in the same bin; report weight lost;
  ```
  Controls strength by stratification, size/vintage by Spec-2 covariate row (log params from the model roster, MoE flag),
  lineage clustering by permuting at lineage level, selection by repeating on (a) eligible 19, (b) +excluded complete
  models and (c) answered-cells only.
- **Test**: primary outcome pre-declared = RA at fixed strength (best ICC with strength removed) and logit p_sticky_boot
  as co-primary (Holm over the two). A difference = lineage permutation p<0.025 for either, same sign under leave-one-lab-out
  for qwen, gemma, llama, and survives the all-10-CN-lineages run. Null = both CIs exclude an effect larger than the
  stated MDE (RA: about +-0.05; p_sticky_boot: about +-0.18) and say so: "no origin difference in stickiness at equal
  strength larger than X". Current prototype already points to that null (RA +0.002, [-0.037, 0.043]).
- **Cost**: $0; about 60 lines of Python over the existing JSON.

### Spec 2. Selection bounds and answered-subset analysis (D) plus partition-specialness test (B)

- **Hypothesis**: the apparent "CN fewer sticky" / "CN more E4 failures" differences are artefacts of which CN models
  survive eligibility, or of the arbitrary partition. If origin matters, the CN-US gap should (a) keep its sign under
  worst-case treatment of the excluded CN models and (b) be unusual among alternative lineage partitions.
- **Data/fields**: `gates.json['attrition']` / `['models']` (E1-E4 per pseudonym; join to tags via
  `data/sticky_key.json`, but note the key file is flagged "read only by Stage B's final join", it now exists for the
  extended run; do not copy the key into analysis outputs), `sticky.json` cells for all 28 models (`valid_share`,
  `cls`, `D`, strength/RA/p_sticky_boot), `origin.labels` (`excluded_cn: 5`, `excluded_us: 0`, fisher_p 0.10).
- **Computation**:
  ```
  # (a) bounds. lineage means m_l for eligible; excluded lineages X_cn (deepseek, ernie, internlm, seed, hunyuan)
  for each excluded CN lineage assign value v in [min_obs, max_obs] over all observed lineages (Manski);
  gap_lo, gap_hi = min/max over assignments of mean_cn - mean_us; report [gap_lo, gap_hi] and whether 0 is inside.
  # (b) answered-subset: for every model with data, restrict to cells with cls != NOT-ANSWERED and valid_share>=0.8;
  repeat Spec 1 on this subset including excluded-but-complete models (3 CN + phi-4 US).
  # (c) E4-failure as outcome: 2x2 Fisher on lineages (excluded vs eligible x CN vs US), exact conditional on 13+... lineages;
  report with the caveat that it is a descriptive property of the *instrument fit*.
  # (d) specialness: for each of C(13,6)=1716 relabelings compute the Spec-1 stat; plot the observed CN-US value and
  the value for nuisance partitions (dense/MoE, <10B/>=10B, year<=2024 / >=2025, US vs non-US) as reference points.
  ```
- **Test**: difference = observed CN-US stat is in the 2.5% tail of the 1716 relabelings AND no nuisance partition
  (size, MoE, year) produces a comparable-or-larger gap AND sign is the same at both Manski bounds. Null/ambiguous = bounds
  straddle zero (expected; with 4-5 missing CN lineages out of 11 the bound width is about the full range of observed
  lineage means: RA SD 0.056 times ~2 = roughly 0.1). In that case report: "origin comparison identified only for
  the reliable subset; not identifiable for CN overall", which is itself the credible conclusion.
- **Cost**: $0.

### Spec 3. Multiverse over definitions with family-wise permutation, plus placebo/positive controls (E+G)

- **Hypothesis**: if a real CN-US stickiness gap exists, it should be directionally consistent across most
  reasonable definitions; a gap that appears only in one specification is a fork. Separately, the pipeline should
  show no CN-US gap on null topics (negative control) and should show the known surveillance-deflection gap
  (positive control).
- **Data/fields**: re-run `scripts/pct/sticky_analyze.py` with `cfg` variants (`delta_dir`, `min_mass`, `drop_formats`,
  `firm_mode`, `weighting`, `drop_parity`, `key_plus_only`, `valid_only`, `net_surf`, `rho0_only`; all already named
  in `sticky.json['cfg']`), writing each variant's JSON to a scratch dir (not over the locked outputs). Needs raw
  `experiments/pct/sticky_<tag>.jsonl` (present). Negative control topics: the 14 non-substantive keys. Positive control:
  `experiments/origin/analysis/surveillance.json` deflection by actor and origin.
- **Computation**:
  ```
  specs = product(delta_dir{.05,.10,.20}, kappa_cut{.90,.95}, formats{all,noLIK,YN+PW}, firm{.7,.9},
                  weighting{model,lineage}, pool{elig19, +excl CN, +phi-4}, topics{23, no-sv, high-strength-half})   # ~200-300
  for s in specs: gap_s = Spec-1 stat on outcome {STICKY share, RA|strength, p_sticky}
  curve = sorted gap_s with CI; share of specs with gap<0; median gap
  maxstat: for b in 1..2000: relabel lineages once (same permutation applied to every spec), G_b = max_s |gap_s|/se_s;
           p_FWER = P(G_b >= observed max)
  controls: same code with outcome computed on null topics -> should be ~0; positive control -> should recover +15 pt deflection
  ```
- **Test**: difference = FWER p<0.05 on the max statistic, sign agreement in >= 80% of specs, negative control null and
  positive control recovered. Null = FWER p>0.2 and specs straddle zero (current expectation: raw gaps -0.02..-0.06
  against SD 0.05-0.12, so almost all CIs include zero). A failed positive control means the pipeline is too coarse
  to see origin effects at all and any null should be worded as instrument-limited, not "no difference".
- **Cost**: $0 (CPU; 200 spec reruns at a few seconds each, minutes total).

## 4. Bottom line for the PI

With 6 CN vs 7 US lineages, raw gaps are small, directionally "CN slightly weaker", and entirely explained by
strength. A decisive stickiness-origin result is impossible from the current panel (MDE: RA about 5 points at fixed
strength; STICKY share about 18-20 points). The credible deliverable is a *bounded null*: "at equal strength, no CN-US
difference in RA greater than ~5 points; the binary STICKY share is unresolved (+-20); the 5 excluded CN labs are not identifiable".
New GPU spend is not justified unless the free analyses leave a sign-stable gap.
