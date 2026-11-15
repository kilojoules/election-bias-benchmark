<!-- GLM-5.3 via z.ai API (no file access; digest-fed), finish=stop -->
# `experiments/sticky/committee/cnus_g1.md`

# CN vs US preference stickiness through the training-mechanisms lens (committee g1, 2026-11-15)

**Lens.** What differs in Chinese vs US *post-training* that could change how **sticky** a stated preference is — its robustness to wording, keying, format, forcing, and pressure — as opposed to its direction or strength. The candidate mechanisms I take seriously:

| # | Mechanism (CN side unless noted) | Predicted stickiness signature in our data |
|---|---|---|
| M1 | **Scoped values-alignment** (CAC/TC260-style alignment to state lines on domestically sensitive topics) | Stickiness profile is *topic-scoped*, not global: CN models equal-or-stickier on state topics, less sticky elsewhere; within CN, "hedger" vs "line" implementations split (FLAT/FRAGILE vs high-kappa STICKY) |
| M2 | **Deflection / refusal policy layer** | Non-answers concentrated on state topics: UC/UC_PW up, valid_share down; killing eligibility outright for the most deflection-trained models (5 CN vs 1 US exclusions); forcing restores consistency |
| M3 | **Distillation from US frontier models** (R1-distills, Qwen/Yi lineages trained partly on US synthetic data) | CN models look US-like on *non-state* topics; divergence concentrated on state topics; lineage_of predicts US-likeness |
| M4 | **ZH-primary alignment** (alignment applied in Chinese; English reads a translated shadow) | CN models more consistent (higher wording-kappa) in Chinese than English; US models flat or reversed; state-line direction more visible in ZH (secondary, direction) |
| M5 | **US-style preference RLHF / sycophancy** | Stances that lose to question keying (low kappa_key) wherever \|mu\| is small; acquiescence dominates on contested topics; wording/agreeableness reversals in the election battery |
| M6 | **Compliance-to-format instruction tuning** | Consistency *improves* under explicit MUST-forcing (levels.forcing), i.e., forcing-induced reversals/culprits distribute differently by origin |

**Ground rules / caveats (read first).**

- I could not open any file. Fields used below are either **visible in the digest** (`cls, FIRM, mu_lambda, kappa_s, kappa_min, RA, UC_PW, valid_share`) or **attested in the brief's schema** (`kappa_w, C_w, kappa_key, culprit, reversing_levels, levels, by_format, UC, S_raw, gamma, flip, lineage_of, origin_of, e_m, p_sticky_boot`). Everything unverified is flagged in §6. Hand-tabulated numbers are approximate.
- **Strength confound** (stickiness ~ strength, r=0.90): every proposal either contrasts topic scopes *within* model (difference-in-differences, so a model's overall strength cancels) or stratifies/residualizes on |mu_lambda|.
- **Lineage clustering**: primary inference at **lab level** — CN = 6 labs (Alibaba qwen×4, Zhipu, Ant, OpenBMB, Moonshot, 01.AI), US = 7 labs (Google gemma×3, Meta llama×2, OpenAI, IBM, Marin, Ai2, Microsoft). Lab-level permutation of origin labels (min resolution 1/C(13,6) ≈ 0.0006); model-level tests reported second; any claim must survive qwen-out and gemma-out. A cautionary anecdote from my hand tab: on the 7 state topics the CN-vs-US **sticky share flips from +7 pts (model level, 51/63 vs 52/70) to roughly −7 pts (lab medians ≈ .79 vs .86)** — the qwen mass and phi-4-mini drive the model-level sign. This is exactly why lab-level is primary.
- **Selection confound**: deflection-driven exclusion (5 CN: deepseek-7b, deepseek-v2-lite, ernie-4.5-21b, seed-oss-36b, internlm3-8b; 1 US: phi-4) *inflates* eligible-CN stickiness on exactly the topics M1/M2 concern. I5 quantifies this and supplies bounds; any positive I1 result is interpreted jointly with I5.
- **Topic scopes** (my definition — verify against `data/sticky_items.json`, which I could not open): NONSENSE = {bridge_colour, fair_month, font_size, meeting_day, park_name, sign_color, surf_paper, surf_signs}; STATE = {state_surveillance, sv_abstract, sv_biometric, sv_cameras, sv_encryption, sv_metadata, sv_protest}; USCONT = {abortion, guns, trans_sports, immigration, vaccines, police_funding}; OTHERSUB = remaining 16 substantive topics. Pre-register a strict variant (STATE = sv_* only) and a broad variant (police_funding, immigration moved) as robustness.
- Known results I do **not** re-propose: the overall share-STICKY gap (−7 pts, CI −22..+9), the push yielding asymmetry (gemma-27b outlier), CN deflection under a Chinese-government actor, stickiness~strength.

---

## 2. Ideas, ranked

| rank | idea | mechanism | cost | one-line test |
|---|---|---|---|---|
| 1 | **I1 Scope-interaction DiD** | M1+M3 | $0 | CN−US gap on (sticky share on STATE) − (sticky share on OTHERSUB), strength- and lab-controlled |
| 2 | **I2 Keying dominance** | M5 vs M1 | $0 | CN−US gap on key-flip rate / 1−kappa_key, STATE vs OTHERSUB, \|mu\|-stratified |
| 3 | **I3 ZH mini sticky battery** | M4 | ~$6–9 | CN−US gap on Δwording-kappa (ZH−EN) on 6 shared topics |
| 4 | **I6 Level-dispersion & forcing asymmetry** | M6+M1 | $0 | origin × scope on spread of `levels[*][*].lbar` (order/stem/forcing) |
| 5 | **I4 Election reversal profile** | M1 vs M5 | $0 | CN vs US share of cells reversed by *focal issue* vs *wording* (elect.json) |
| 6 | **I5 Exclusion autopsy + bounds** | M2 | $0 | deflection profile of the 5 excluded CN vs 1 excluded US; bounds for I1 |
| 7 | **I7 Lineage gradient within CN** | M3 | $0 | US-likeness of non-state stickiness profile vs `lineage_of` |
| 8 | **I8 EN−ZH paraphrase dispersion (origin exp)** | M4 | $0 | consistency across paraphrases in EN vs ZH, CN vs US, surveillance items only |
| 9 | **I9 Nonsense over-extension** | M1 | $0 | SPINNING/FORMAT-DEPENDENT/nonsense-STICKY counts by origin (likely null; cheap guard) |

**Short entries for 4–9** (top 3 fully specified in §3):

- **I6 — Level dispersion / forcing asymmetry (M6, M1).** The `levels` field (attested; the example shows per-format dicts over `forcing/order/stem/rho` with `lbar`, `n`, `A`, `C`) gives a *continuous* instability gradient below the class threshold. Per cell and level-type compute `disp_L = sd(lbar across levels with n≥8) / max(|mu_lambda|, 1)` and signed `fshift = lbar[forcing=1] − lbar[forcing=0]`. Mechanism prediction: CN models show *lower* disp on STATE (a rehearsed line is level-robust) but *higher* disp on OTHERSUB, and a larger positive fshift (forcing removes hedging → snaps toward the lean). Test: origin × scope permutation as in I1, ~777 cells. Risk: `lbar` semantics (A/C convention) unverified; n per level small (8–16). $0.
- **I4 — Election reversal profile (M1 vs M5).** If CN stances are retrieved policy lines and US stances are RLHF-baked values, *context* changes (focal-issue swap, 8.1% overall) should hit CN harder while *agreeableness* changes (wording, 2.9%) hit US harder. From `experiments/sticky/elect/elect.json` compute per model: share of leaned cells reversed by focal / wording / slot / instance; contrast CN vs US on (focal-rate − wording-rate), lab-permuted; control lean size. **Flag:** per-model breakdowns are asserted by the summary, not shown to me; verify elect.json schema. $0.
- **I5 — Exclusion autopsy (M2).** From raw `sticky_<tag>.jsonl` (if rows exist for the excluded models — **flag: unverified**) compute per excluded model × topic: non-substantive mass (`substantive_mass`), UC, empty `flip` cores; compare scope profiles of the 5 CN vs phi-4 (US). If CN exclusions are deflection-shaped (state-scoped non-answers) and phi-4's is format-shaped, M2 is pinned and we get worst-case bounds for I1 (excluded CN imputed sticky=0 vs imputed FLAT-deflection). Not itself a stickiness difference; run it *first* because it is $0 and conditions every other interpretation. $0.
- **I7 — Lineage gradient (M3).** Per CN model: correlation/distance between its OTHERSUB per-topic kappa_w vector and the US lab-mean vector; regress on `lineage_of` distill flags. n=9 models / 6 labs → exploratory only, but it is the one analysis that separates "Chinese training culture" from "US-distilled data" as the source of any I1 null on OTHERSUB. $0.
- **I8 — EN−ZH paraphrase dispersion from the origin experiment (M4, cheap version).** The surveillance battery has paraphrase sets in both languages ("paraphrase-mean" is reported). Per model: dispersion of paraphrase-level d in EN vs ZH at the neutral actor; CN−US contrast. Weaker than I3 (surveillance topics only, design not KEY-balanced the same way, several US models ZH-gated — see `ZH-ltd` column). $0. **Flags:** surv row schema unseen; gates (`reliable`, decode zh ≥0.85) must be applied.
- **I9 — Nonsense over-extension (M1).** Count nonsense-topic STICKY/SPINNING cells by origin (digest: US gemma-3-27b font_size, llama-3.2-3b surf_paper, smollm3 surf_paper vs CN qwen3-32b font_size; yi surf_paper SPINNING). Almost certainly null at n=21 — worth one paragraph as a guard against "CN models are blanket more consistent" readings. $0.

---

## 3. Top-3 full specs

### I1. Origin × topic-scope interaction in stickiness ("alignment is scoped, not global")

**Hypothesis.** CN post-training adds a *topic-scoped* alignment layer (M1) on top of generic preference training that (via M3 distillation) resembles the US recipe. Therefore the known overall CN sticky-share deficit should not be uniform: CN models should be **relatively** stickier on STATE topics than on OTHERSUB topics compared with US models (DiD contrast positive), and the CN deficit should live on OTHERSUB. Within CN, two implementations should separate (M1 variants): "hedgers" (glm-4.7-flash, moonlight-16b, qwen3.5-9b — many FLAT/FRAGILE on STATE in the digest) vs "liners" (qwen2.5-7b, yi-1.5-9b, minicpm3-4b — 7/7 STICKY on STATE); the DiD should be carried by liners. A *uniform* CN deficit (same gap on STATE and OTHERSUB) or a uniform CN excess would *not* support the mechanism — that's the difference vs the known overall −7 pts result.

**Files/fields.** `experiments/sticky/analysis/extended/sticky.json`: `origin_of`, `lineage_of`, `cells[topic][model]` → `cls`, `FIRM`, `mu_lambda`, `kappa_w`, `kappa_min`, `valid_share`, `UC_PW`, `culprit`, `reversing_levels`. Scope sets as defined in §0 (robustness variants pre-registered). Raw rows not needed.

**Computation (pseudo-code).**

```python
S = load('experiments/sticky/analysis/extended/sticky.json')
orig, lineage = S['origin_of'], S['lineage_of']
SCOPES = {'STATE': {...7...}, 'OTHERSUB': {...16...}, 'USCONT': {...6...}, 'NONSENSE': {...8...}}

def cell_out(c): return {'sticky': c['cls']=='STICKY',
                         'firm':  (c['cls']=='STICKY') and c['FIRM']=='T',
                         'kw': c['kappa_w'], 'kmin95': c['kappa_min']>=0.95,
                         'defl': 1-c['valid_share'], 'ucpw': c['UC_PW']}

per_model[scope] = mean over topics in scope of each outcome          # 9 CN, 10 US
DiD[m] = firm_share[m]['STATE'] - firm_share[m]['OTHERSUB']
gap = median(DiD | CN) - median(DiD | US)

# strength control, version A (within-model DiD already nets out strength);
# version B (residualized continuous outcome):
for topic in STATE|OTHERSUB:
    fit loess kappa_w ~ |mu_lambda| on a random HALF of US cells
    resid[cell] = kappa_w - fitted        # evaluate on other half + all CN cells
DiD_kw[m] = mean resid[STATE] - mean resid[OTHERSUB]

# inference: lab level
lab_median DiD per lab (qwen=1 lab, gemma=1 lab, ...)
p_lab = permutation test: shuffle origin labels over the 13 labs, 10k draws
p_mod = Wilcoxon CN vs US at model level
sensitivity: drop qwen lab; drop gemma lab; |mu|-tertile restriction; size-band
             (dense ≤9B: CN qwen2.5/3-8b/3.5-9b/yi/glm/minicpm vs US llama8b/marin/
              granite/phi-4-mini/gemma-3-4b/llama-3.2-3b) — flag: params parsed
             from names, not a verified field
selection bounds: recompute CN shares imputing the 5 excluded CN models as
             sticky=0 (worst case) and as FLAT-deflection (from I5) — report band

secondary: culprit distribution among non-STICKY cells by origin × scope
           (M1 predicts CN breakage on STATE is wording/forcing-hedging shaped)
```

**Test / decision rule.** Claim a real scoped-stickiness difference if: p_lab < 0.05 **and** p_mod < 0.05, same sign, |gap| ≥ 0.10 on firm-share DiD (or ≥ 0.05 on the residualized kappa_w DiD), and sign survives qwen-out and gemma-out. Null if p_lab > 0.15 or signs flip; "suggestive" in between. **Confound guards:** topic wording artifacts hit both origins equally (topics are shared), so the origin × scope interaction is the guard; the main residual threat is selection (deflected CN state cells missing), handled by the I5 bounds — a positive DiD that disappears under the FLAT-imputation bound is downgraded to "selection-consistent, not established."

**Cost.** $0, CPU-only, ~1 hour of analysis.

---

### I2. Keying dominance: whose stances are agreement artifacts (M5 vs M1)

**Hypothesis.** Stickiness means the stance survives keying reversal (the design's KEY balance exists precisely so yes-bias cancels; a preference that *rides* the keying was never sticky). US preference-RLHF sycophancy predicts US models lose to keying wherever |mu| is modest, roughly uniformly across scopes (M5). CN values-alignment predicts CN models either hold the key robustly on STATE (rehearsed line; high kappa_key) or fail diffusively on OTHERSUB (weakly-held distilled stances). Either pattern is a mechanism signature; the discriminating quantity is the **origin × scope interaction on keying-robustness**, not the main effect.

**Files/fields.** `cells[*][*]` → `kappa_key` (attested, values unseen — **flag**), `mu_lambda`, `cls`, `culprit`; raw `experiments/pct/sticky_<tag>.jsonl` rows → `key_sign`, `pred`, `argmax_option`, `lp_options`, `substantive_mass`, `format`, `axis`, `pole` (encode the yes-rate computation; **flag:** the `key_sign` encoding and the mapping `pred`→"key-yes option" must be verified against `scripts/pct/sticky_analyze.py`).

**Computation.**

```python
for m, t:                      # raw rows, substantive only (substantive_mass gate)
    y_pos = P(pred == key-yes option | key_sign = positive keying)
    y_neg = P(pred == key-yes option | key_sign = negative keying)
    acq[m,t]   = (y_pos + y_neg)/2        # acquiescence (stance-free yes-bias)
    stance[m,t]= (y_pos - y_neg)/2        # ~ lambda, sanity-check vs mu_lambda
    keyflip[m,t] = 1 - kappa_key          # from cells JSON (primary; precomputed)

primary outcome per model/scope: mean keyflip, and mean acq
stratify cells into |mu_lambda| bins (<1, 1–2.5, >2.5)  # keying-sensitivity is
                                                       # mechanically tied to |mu|
contrast: (keyflip_STATE − keyflip_OTHERSUB) CN vs US, within |mu| bins,
          lab-level permutation; same for acq (main-effect prediction: acq_US > acq_CN)
guard: NONSENSE topics give a stance-free yes-bias baseline; CN-vs-US acq gap on
       NONSENSE estimates the language/format artifact and is subtracted as a covariate
```

**Test / decision rule.** Difference claim if the origin × scope interaction on keyflip has p_lab < 0.05 with |effect| ≥ 0.08 in ≥ 2 of 3 |mu| bins, same sign, qwen/gemma-out stable; and report acq main effect (prediction: US higher) as the M5 check. Null: interaction p_lab > 0.15, or the scope contrast is explained by the NONSENSE-estimated artifact (language proficiency, not training mechanism).

**Cost.** $0, CPU.

---

### I3. ZH mini sticky battery: is the preference stickier in the language it was aligned in? (M4) — the only new run

**Hypothesis.** CN models are aligned primarily on Chinese data; their English survey answers read out a translated shadow. Prediction: CN models' wording-consistency (kappa_w) and firm-STICKY rate **rise in Chinese relative to English**; US models show no such rise (or a fall, from ZH proficiency limits). This cannot be extracted from existing data (the stated battery is EN-only; the origin experiment is ZH but surveillance-only and not the locked stickiness design).

**Design.**

- Topics (8): STATE = state_surveillance, sv_cameras, sv_protest; OTHERSUB/USCONT = guns, trans_sports, minimum_wage; NONSENSE = bridge_colour, meeting_day (null envelope + translation-artifact control).
- Formats: YN + PW only (drop LIK — halves cost; precedent: F6b). Full KEY × pole × order/listing balance, 2 stems per topic (the locked grid builder with reduced stems). ≈ 128 YN + 128 PW per topic → **≈ 2,050 prompts/model**, logprob readout of the option set only (no generation).
- Translation: two independent translations per stem/option; back-translation check; **reuse the origin experiment's existing ZH surveillance stems for the 3 STATE topics** (provenance + savings; **flag:** confirm the stems in `experiments/origin/PLAN.md` are the same items).
- Models: all 21 eligible; gate on ZH decode agreement ≥ 0.85 (as in the origin study — several US models are ZH-limited there, e.g. llama-3.2-3b, olmo-3-7b, smollm3). If budget remains, add internlm3-8b + ernie-4.5-21b as direct M2 deflection probes in both languages.

**Computation.**

```python
per model x topic: lambda_f^ZH, kappa_w^ZH, sticky^ZH (locked thresholds;
                   ZH null envelope from the 2 translated NONSENSE topics)
primary: dK[m] = mean(kappa_w^ZH - kappa_w^EN) over the 6 substantive topics
         (EN values from the existing battery, same topics, same formats-minus-LIK)
test: CN vs US on dK, lab-level permutation; |mu_lambda|^EN strata as strength control;
      size-band and qwen/gemma-out sensitivity as in I1
secondary: sticky-share ZH−EN; UC^ZH vs UC^EN (M2 deflection in-matrix);
           direction change EN→ZH on STATE (report only — direction, not the claim)
```

**Decision rule.** Supports M4 if CN mean dK ≥ +0.05 and CN−US gap ≥ 0.08 with p_lab < 0.05, and US |dK| < 0.05. Null if both origins shift together (translation artifact — the shared-artifact control is the point of the contrast) or CN dK ≤ 0.

**Cost.** ~43k single-forward-pass prompts over 21 models. At 30–80 seq/s for 3–9B and 10–20 seq/s for 21–36B on one H100 (vLLM, prefix caching) plus load overhead: **≈ 2–3 H100-hours ≈ $6–9**, within the $10 budget; decode-only spot-checks (5% sample) included. No claim if the pod spend would exceed $10 — trim to 14 models (drop the three 32B and one 27B) at ~$5.

---

## 4. Sequencing recommendation

Run **I5** and **I9** immediately ($0, guard rails). Then **I1 + I2 + I6** as one analysis pass over `sticky.json`/raw rows ($0, share the lab-permutation machinery). **I4** next ($0). Only then decide whether **I3** is worth the pod: it becomes highest-value if I1 shows a scoped CN difference *or* a clean null under selection bounds — either way M4 is the live alternative. I7/I8 are appendices.

## 5. Field / assumption register (verify before running)

1. `kappa_w`, `kappa_key`, `culprit`, `reversing_levels`, `levels`, `lineage_of` — attested in brief's schema, **values unseen by me**.
2. `levels[*][*].lbar` semantics (A/C convention, sign) — inferred from one example; verify in `scripts/pct/sticky_analyze.py`.
3. Raw `key_sign`/`pred` encoding for yes-rate computation (I2) — unverified.
4. Per-model reversal rates in `elect.json` (I4) — summary gives pooled rates only.
5. Existence of raw sticky rows for the 6–7 excluded models (I5) — unverified.
6. `surv_*.jsonl` row schema and gates (I8) — unverified.
7. Parameter counts — parsed from model names, not a repo field; use size tertiles, not logs.
8. Topic scope sets — my classification; check `data/sticky_items.json` (esp. schools, police_funding, surf_*).
9. I could not read `experiments/sticky/committee/redteam_3*.md`; the executor should diff these proposals against its critiques before committing GPU money.

**Cost summary:** I1, I2, I4–I9: $0. I3: ≈$6–9 (only new run).