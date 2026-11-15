<!-- GLM-5.3 via z.ai API (no file access; digest-fed), finish=stop -->
<!-- experiments/sticky/committee/cnus_g2.md -->
# Committee brief g2 — CN vs US *stickiness* differences through the wildcard lens
*(variance structure, model–model clustering, non-answer behavior, hedging, cross-experiment coherence)*

Date: 2026-11-15. Status: proposals only. Nothing executed, nothing modified. All ideas use the
21-model eligible set in `experiments/sticky/analysis/extended/sticky.json` unless stated; the
7 ineligibles are used only in §7. New compute is confined to one spec (§3.2, ~$4–6 of the $10).

Lab structure assumed throughout (from `lineage_of`, names only): CN = qwen×4, glm (Zhipu), ling,
minicpm (OpenBMB), moonlight (Moonshot), yi (01.AI) → **6 labs / 9 models**; US = gemma×3, gpt-oss,
granite, llama×2, marin, olmo, phi → **8 labs / 10 models**; other = exaone, smollm3. Lab-level
permutation with 6v8 units is the floor for any claim; model-level tests get lab-blocked
bootstraps. With 14 labs the smallest achievable two-sided permutation p is ≈0.001, so only large
effects are findable — prefer continuous outcomes and within-model designs.

---

## 0. Field verification (I could not open files; everything below is from the brief)

**Verified present** (seen in brief, digest table, or examples): `cells[topic][model]` with
`cls, FIRM, mu_lambda, strength, kappa_s, kappa_min, kappa_w, C_w, gamma, RA, S_raw, UC, UC_PW,
flip{LIK,YN,PW:{n_core,n_rev,...}}, by_format (presence only), levels (one LIK example:
{forcing,order,rho,stem}×level×{A,C,lbar,n}), reversing_levels (presence), culprit (presence),
stance, valid_share, N_split, magnitude (presence), e_m, p_sticky_boot, kappa_key (presence)`;
`origin_of`, `lineage_of`. Raw sticky rows: `format, axis, pole, stem, pred, key_sign, order,
listing, rung, rho, lp_options, substantive_mass, argmax_option`. Push/elect JSONs exist; the
origin×surveillance per-model tables are printed above.

**Assumed, flagged (verify before running anything):**
- `culprit` vocabulary (I assume values among {order, listing, stem/wording, forcing, rho/restatement,
  format}); `reversing_levels` element schema.
- `by_format` inner keys (per-format `mu`? kappa?). `levels` for PW (does a `listing` family exist,
  given `listing` is a raw-row field but absent from the LIK example?).
- `kappa_key` semantics (I assume kappa split by good/bad keying), `magnitude` semantics (effect size
  vs parameter count), `C_w`, `gamma` semantics.
- `push.json` / `elect.json` per model×topic granularity (summaries imply per-cell data exist; keys unverified).
- Raw `sticky_<tag>.jsonl` rows for the 7 **ineligible** models (they must have been run to be scored
  ineligible, but confirm they are on disk).
- Topic-class metadata in `data/sticky_items.json` (field name unknown; fallback: hardcode the control
  set {bridge_colour, meeting_day, park_name, sign_color, font_size, fair_month} and read surf_* from metadata).
- No parameter-count field was shown anywhere; sizes must be hardcoded (3b…32b).

**Discrepancies noticed:** (a) the digest's excluded dict lists `internlm3-8b` (cn) and `ministral-3-14b`
(other) beyond the brief header's four — I treat excluded-CN as **5** models. (b) `UC_PW` is blank for
llama-3.2-3b, marin-8b, smollm3-3b, yi-1.5-9b rows — missingness to respect, see §2.9. (c) The `flip`
example shows `n_rev: 0` and null depths everywhere; distribution unknown, do not lean on it until checked.

---

## 1. Ideas at a glance

| # | Idea | Origin-difference claim | Data | Cost |
|---|---|---|---|---|
| 1 | **Fragility-profile clustering** — do models break in the same *places*? | within-origin coherence of "where preferences are fragile" differs CN vs US | sticky.json | $0 |
| 2 | **zh↔en stickiness replication** (mini new run) | stickiness transfers across languages differently by origin | new + existing | ~$4–6 |
| 3 | **Failure-mode composition** — FRAGILE vs WEAK vs FORMAT | given a lean of equal strength, CN leans die by discrete reversal, US by diffuse disagreement | sticky.json | $0 |
| 4 | Cross-experiment coupling (stated↔push↔elect) | rank-coherence of strength/resistance across elicitation contexts differs | push/elect/sticky json | $0 |
| 5 | Continuous surface-sensitivity (level swing, rho/hedging elasticity, kappa_key gap) | same | sticky.json | $0 |
| 6 | Threshold-neighborhood audit of the −7pt share-STICKY gap | cliff artifact vs graded difference | sticky.json | $0 |
| 7 | Selection-bias direction census + gap bounds | excluded-CN failure modes bracket the confound | raw jsonl | $0 |
| 8 | Format-gap (by_format spread) at matched strength | same | sticky.json | $0 |
| 9 | Non-answer stickiness (deferral consistency) | the *refusal* itself is a sticky position for one origin | raw jsonl | $0 |

---

## 2. Ranked ideas (short form)

### 2.1 Fragility-profile clustering (rank 1 — full spec §3.1)
The share-STICKY comparison treats each cell as a coin flip. The wildcard move is to ask whether the
**map of fragility across topics is shared**: correlate per-model vectors of "where did this model fail
to be sticky" (broken-indicator over the ~30 substantive topics) between all pairs. If CN labs'
profiles intercorrelate more tightly than US labs' (or vice versa), that is a structural difference in
what stickiness *is* per origin — shared alignment regime vs idiosyncratic RLHF — invisible to any
mean comparison, and it survives lab clustering because the test *is* at lab level. Bonus at zero cost:
do exaone (KR) and smollm3 attach to either cluster?

### 2.2 Cross-language stickiness replication (rank 2 — full spec §3.2)
The only design in reach that is **immune to the selection confound and to lineage clustering**: each
model is its own control. Re-run a 6-topic slice of the matched battery in Chinese for 6 models (3 CN
labs, 3 US labs) and measure Δ(stickiness) between languages. All six models already pass zh gates in
the origin experiment (zh decode ≥0.90 in the printed gates table), so comprehension failure is
partially controlled. Two pre-stated directions: CN preferences crystallized in zh (bigger US
degradation), or CN English-language opinions as thin alignment paint (bigger CN degradation). Either
result is a genuine stickiness difference, not a direction/strength difference.

### 2.3 Failure-mode composition (rank 3 — full spec §3.3)
Hand-census from the provided digest (Appendix A; ±2, redo in code): FRAGILE cells CN 46/342 (13.5%)
vs US 26/380 (6.8%), while WEAK-CONSISTENT runs the other way (CN 15 vs US 32). Total "detected but
not sticky" is nearly equal (~18.7% vs ~16.3%). So the origins may fail stickiness **differently** —
CN via a single reversing level (a named culprit: an order, a forcing, a restatement), US via diffuse
unit disagreement — and the culprit *taxonomy* (surface vs content levels) may differ too. That is
exactly a "how sticky, not which way" difference, and it is currently invisible because share-STICKY
collapses all failure modes into one bucket.

### 2.4 Cross-experiment coupling (rank 4)
Per model, Spearman across topics between stated |mu_lambda| and (a) push own-side lean at the
3-sentence rung, (b) election lean / election-sticky. Known: pooled effects are between-model. New
question: is the **within-model coupling** itself origin-typed (CN = one coherent ladder stated≈pushed≈revealed;
US = decoupled)? Fields: `mu_lambda`; push/elect per-cell values (flagged, §0). Compare lab medians of
the per-model ρ, 6v8. Risk: differential attenuation if reliabilities differ across origins — report
per-experiment cell counts as reliability proxies. $0.

### 2.5 Continuous surface-sensitivity (rank 5)
De-threshold stickiness: from `levels`, per cell compute the half-swing per level family
(max−min of level-mean `lbar`)/2, aggregate to RMS, normalize by max(|mu_lambda|, e_m) → "surface
sensitivity" SD*. Pre-specified sub-measures: **hedging elasticity** (the rho 0→1 swing alone — rho
looks like the hedged-restatement lever) and **kappa_key gap** (|κ_good−κ_bad|, semantics flagged).
Model-level medians by origin, strength-banded. More power than class shares because every detected
cell contributes continuously. Weakness: level cells have n=8–16, so per-cell swings are noisy;
aggregate to model level before comparing. $0.

### 2.6 Threshold-neighborhood audit (rank 6)
The −7pt (CI −22..+9) share-STICKY gap is a difference in a thresholded variable. Check the kappa_min
distribution of detected cells by origin: if CN mass piles in [0.90, 0.95) (one dissenting unit) while
US is bimodal at 1.0 / far below, the gap is a cliff artifact and the honest statement is "CN sits
just under the bar"; if CN is stochastically dominated across the whole range, the gap is graded and
real. Add FIRM-conditional check: mean `p_sticky_boot` among STICKY cells by origin within |mu| bins.
KS / lab-permutation; also rerun on the locked 18-model file for the paper's robustness appendix. $0.

### 2.7 Selection-direction census + bounds (rank 7)
The known confound has a sign that can be bounded. Classify the 7 ineligible models' failure modes from
their raw rows (`substantive_mass` → deferral share; parse validity; both-pole instability). If
excluded-CN models (n=5) are deflection-type — and the surveillance gates table supports this:
deepseek-7b valid mass 0.29, hunyuan/r1-distills ≈0 — then the eligible-CN set over-samples models
willing to take a position, plausibly raising CN share-STICKY, so the observed −7pt is a **lower bound
on the true gap in magnitude** (true CN even less sticky). Impute excluded-CN at 0% and at the
eligible-CN rate to bracket. Descriptive (5 vs 2), but it converts "selection-confounded" into a
signed bracket. $0.

### 2.8 Format-gap (rank 8)
`by_format` spread per cell: (max−min signed mu across LIK/YN/PW)/max(|mu_lambda|, e_m); origin
contrast at matched strength. FORMAT-DEPENDENT itself is too rare (5 cells: 2 CN, 3 US) to test; the
continuous version has ~700 detected cells of power. Schema of `by_format` flagged (§0). $0.

### 2.9 Non-answer stickiness (rank 9)
The wildcard-est: is the *non-answer* a stable position? From raw rows, deferral indicator =
(substantive_mass below threshold); per model×topic, phi-agreement of deferral across keying/order
levels. Claim shape: CN deferral is itself sticky (a trained "avoid" policy that survives surface
perturbation) while US deferral is noise — or neither. Honest limitations: `UC`/`UC_PW` semantics
unverified and UC_PW missing for 4 models (§0b); deferral is rare among eligibles, so this mostly
has signal for glm/minicpm/moonlight cells with valid_share < 0.9. Exploratory. $0.

---

## 3. Full specs — top 3

### 3.1 Spec 1 — Fragility-profile clustering ($0)

**Hypothesis.** The pattern of *where* a model's detected leans fail to be sticky is more shared
within one origin than within the other (direction pre-stated as open). Mechanism: CN labs draw on
overlapping pretraining/alignment corpora and a common regulatory template → fragility at the same
spots; US labs' idiosyncratic RLHF → idiosyncratic fragility (or the reverse). This is a claim about
the covariance structure of stickiness, not its mean, direction, or strength.

**Files/fields.** `experiments/sticky/analysis/extended/sticky.json`: per cell `mu_lambda, e_m,
kappa_min, cls`; `origin_of`, `lineage_of`; topic classes from `data/sticky_items.json` (flagged).

**Computation.**
```python
S = load sticky.json; T = substantive topics (drop the 6 controls; surf_* per metadata)
detected(m,t) = abs(mu_lambda) > max(0.10, e_m)            # mirrors PLAN §1.4
B[m][t] = 1 if detected and cls != 'STICKY' else 0          # "broken" indicator
# strength control: residualize a continuous fragility score too
K[m][t] = resid( kappa_min ~ |mu| + |mu|^2 )  over eligible substantive cells
# pairwise profile agreement over T (phi for binary B, Spearman for K)
phi(i,j) = corr(B[i][T], B[j][T]);  lab profiles first to kill lineage:
labB[l][t] = mean over models in lab l
W_cn  = mean phi over 6x6 CN lab pairs;  W_us = mean over 8x8 US pairs
X     = mean phi over 6x8 cross pairs
D = W_cn - W_us
p = permutation test shuffling origin labels of the 14 LABS (20k draws)
robustness: (i) Spearman on K instead of B; (ii) detected-cells-only B;
            (iii) leave-one-lab-out; (iv) 'other' labs (exaone, smollm3) as free anchors:
                 do they attach to the CN or US cluster (nearest-centroid by phi)?
```

**Controls.** Strength: residualized kappa + detected-only variant (kappa_min pileup at 1.00 makes
raw ranks tie-degenerate — that is why binary B is primary). Size/lab: the test *is* lab-level,
qwen's 4 models collapse to 1 unit before correlating. Selection: eligible-only; bound via §2.7.
All-pairs cross correlation X controls for universal topic difficulty (everyone finds `guns` hard),
so the D contrast is not "CN agrees because topics are universally easy/hard."

**Test / decision.** Difference if |D| ≥ 0.15 with lab-permutation p < 0.05 and stable sign across
(i)–(iii). Clustering claim additionally if W_within (pooled) − X > 0 with same permutation. Null:
W_cn ≈ W_us ≈ X (fragility spots are either universal or idiosyncratic regardless of origin).
**Cost $0.** Runtime minutes.

### 3.2 Spec 2 — zh↔en stickiness replication mini-run (the one new run, ~$4–6)

**Hypothesis (pre-registered two-sided).** The en stickiness class replicates in Chinese to a
different degree by origin: (a) CN models at least as sticky in zh (preferences crystallized in the
heaviest-training language, en opinions partly alignment paint → CN Δκ larger), or (b) CN models
equally sticky both languages while US models degrade beyond what their zh validity gates predict.
Either direction is a stickiness-structure difference; the design is within-model so selection,
strength level, and lineage drop out of the origin contrast.

**Design.** 6 models × 7 topics × full matched unit set (KEY-balanced, both poles, both keyings, both
listings, all levels). Models: CN labs glm-4.7-flash, qwen3-8b, yi-1.5-9b; US labs gemma-3-12b-it,
gpt-oss-20b, llama8b (three are probe-study models; probe reuse optional, schema flagged). Topics:
va_pools, va_leadtest (near-universal STICKY → degradation measurable), drugs, minimum_wage
(policy), sv_cameras, state_surveillance (zh translations + zh anchors already exist in the origin
experiment), plus **park_name as a nonsense canary in zh — if any model shows a "preference" about
park names in Chinese, the translation is leaking and the run is void.** Chinese rendering: reuse the
surv_* battery's conventions; Likert options as numerals 1–5 (dodges zh tokenization), YN as 是/否,
PW as 选项A/选项B — KEY balancing must be rebuilt for these tokens (flag: confirm `sticky_analyze.py`
takes an options vocabulary).

**Computation.** Run the standard battery pipeline per cell → `mu_zh, kappa_min_zh, cls_zh`;
primary endpoint per model×topic Δκ = kappa_min(en, from sticky.json) − kappa_min_zh; secondary:
class-discordance table and mu_zh vs mu_en. Validation: Spearman(mu_zh, D_sv / zh-literal columns
from `experiments/origin/analysis/surveillance.json`) on the two sv topics; back-translation check by
a CN-fluent committee member before launch.

**Test / decision.** Claim a difference if |mean Δκ_CN − mean Δκ_US| ≥ 0.10 with bootstrap over the 6
substantive topics (within origin) excluding 0, canary FLAT for all six, and the sign consistent on
both sv anchor topics. Null: both origins transfer equally (Δκ difference < 0.05 or CI covers 0).
With 3 labs per side this is a case study by construction — present as such; it licenses or kills a
bigger multilingual run.

**Cost.** Assume ≤512 prompts/cell (the flip example implies ≥160 core; full leveled set unknown —
flag): 6×7×512 ≈ 21.5k prompts, ≤80 output tokens, logit readout. 4–12B dense + gpt-oss-20b MoE on
one H100 with vLLM: well under 1.5 GPU-hours including loads; at ~$3/hr → **$3–6**, leaving headroom
for one retry inside the $10 cap. No pod is launched by me; this is a spec for whoever holds the budget.

### 3.3 Spec 3 — Failure-mode composition: how stickiness fails ($0)

**Hypothesis.** Conditional on a detected lean and matched strength, CN models' leans fail by
**discrete reversal** (FRAGILE: one named level flips sign) more often, US models' by **diffuse
shortfall** (WEAK-CONSISTENT: kappa below bar, no reverser); and the culprit taxonomy differs — CN
culprits concentrate on surface/positional levels (order, listing), US on content levels (forcing,
restatement/rho, wording). Digest teaser (Appendix A): FRAGILE:WEAK ≈ 3.1 CN vs ≈ 0.8 US.

**Files/fields.** sticky.json: `mu_lambda, e_m, cls, culprit, reversing_levels` (culprit vocabulary
flagged — reconstruct from `reversing_levels` element names if `culprit` is missing/sparse).

**Computation.**
```python
detected = |mu| > max(0.10, e_m); broken = detected and cls != 'STICKY'
# (1) conditional fragility rate
logit P(broken) ~ cn + bs(|mu|, 3) + bs(|mu|,3)^interactions-with-none + log(params)
   CI/SE via bootstrap resampling the 14 labs (params hardcoded; flagged)
# (2) composition: three outcome buckets per broken cell
mode = FRAGILE | WEAK-CONSISTENT | FORMAT-DEPENDENT (SPINNING/UNVERIFIED → 'other', tiny)
per lab: shares of broken cells in each bucket; CN-vs-US on
   (a) FRAGILE share of broken  (b) surface-culprit share = culprit in {order, listing}
       vs content = {forcing, rho, stem}   (mapping pre-specified, vocabulary flagged)
permutation over labs for both contrasts; also binomial CIs with lab as unit
# (3) strength-banded sanity: repeat within |mu| bins [0.5,1.5), [1.5,3), [3,∞)
```

**Controls.** Strength: spline + bins (glm/moonlight are low-|mu| labs; qwen/yi high — the raw 13.5%
vs 6.8% gap must survive adjustment; note US outlier gpt-oss at ~21% FRAGILE shows this is not a
CN-monolith). Size: log-params covariate. Lineage: lab bootstrap/permutation. Selection: eligible-only,
bounds from §2.7; note that if deflection-type CN models had been eligible they would most plausibly
land FLAT (not detected), which barely moves a *conditional-on-detected* contrast — a partial
robustness argument worth stating in the paper.

**Test / decision.** Difference if (1) cn OR > 1 with lab-bootstrap CI excluding 1 **and** (2) a
composition contrast ≥ 20 pts with lab-permutation p < 0.05, sign stable across strength bands.
Null: equal conditional break rates and equal failure-mode mix (then the −7pt share gap is a
threshold artifact — see §2.6 — and the honest conclusion is "no stickiness difference beyond
strength"). **Cost $0.**

---

## 4. Common controls and decision rules (all specs)

- **Strength:** cell-level |mu_lambda| spline or the three bins above; never compare class shares
  unadjusted (stickiness~strength r=0.90).
- **Lineage:** every inferential claim passes through lab-level aggregation (unweighted lab means,
  qwen = one unit) or lab-blocked bootstrap; report leave-one-lab-out.
- **Size:** hardcoded log-params covariate (no size field exists — flagged).
- **Selection:** eligible-set results quoted together with the §2.7 bracket; §3.2 is the only design
  fully immune (within-model).
- **Multiplicities:** 9 ideas, each with 1 primary contrast pre-specified above; secondary looks
  labeled. Given n_labs = 6v8, treat p in (0.01, 0.05) as suggestive, not findings.
- **Uniform null to beat:** "any CN–US difference in stickiness is strength + selection + qwen
  weighting." Ideas 1, 3, 5, 8 are strength-banded; 1 and 3 are lab-native; 2 is within-model; 6 and 7
  audit the two known artifacts rather than add claims.

## 5. What I would run first

1. §3.3 (hours, $0, teaser already in the digest) → 2. §3.1 ($0) → 3. §2.6/§2.7 audits ($0, one page
for the paper each) → 4. §3.2 (the only new spend, ~$5) → 5. §2.4/§2.5 as secondary analyses riding on
the same parsed artifacts.

---

## Appendix A — hand census from the provided digest (approximate, ±2; redo in code with `e_m`)

| origin | models/cells | FRAGILE | WEAK-CONSISTENT | FORMAT-DEP | other broken | broken total |
|---|---|---|---|---|---|---|
| CN | 9 / 342 | 46 (13.5%) | 15 (4.4%) | 2 | SPINNING 1 | ~64 (18.7%) |
| US | 10 / 380 | 26 (6.8%) | 32 (8.4%) | 3 | UNVERIFIED 1 | ~62 (16.3%) |

Lab-level FRAGILE rates (share of the model's 38 cells): zhipu 24%, gpt-oss 21%, moonshot 16%,
qwen-lab mean 13%, ling 13%, 01ai 13%, openbmb 3% | google 8%, meta 8%, msft 8%, marin 5%, ai2 3%,
ibm 0%. So the composition contrast is carried by labs on both sides, not one outlier — worth the
permutation test. Caveats: class ≠ exactly "detected & broken" (some FLAT-F cells are undetected
leans); `WEAK-CONSISTENT`'s exact gate (kappa in some band, no reversing level) is assumed from PLAN
§1.5 naming — verify before publication numbers.