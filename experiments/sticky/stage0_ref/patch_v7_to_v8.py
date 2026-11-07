"""SPEC_v7 -> SPEC_v8: every stage-9 round-2 finding RT4-01 ... RT4-16 applied. Every replacement is asserted."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v7.md', 'experiments/sticky/SPEC_v8.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0: raise SystemExit('MISSING %s: %r' % (tag, old[:110]))
    if n > 1 and not allow_many: raise SystemExit('AMBIGUOUS (%d) %s: %r' % (n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)
def resub(pat, new, tag, count=1):
    global s
    s, n = re.subn(pat, new, s, count=count)
    if n == 0: raise SystemExit('REGEX MISSING %s: %r' % (tag, pat[:100]))
    log.append(tag)

rep("# Sticky preferences: SPEC v7 — experiments/sticky/SPEC_v7.md", "# Sticky preferences: SPEC v8 — experiments/sticky/SPEC_v8.md", 'title')
rep("**Status:** design v7 = SPEC_v6 with every stage-9 red-team finding applied (RT3-01 … RT3-18, Appendix Q;",
    "**Status:** design v8 = SPEC_v7 with every stage-9 round-2 finding applied (RT4-01 … RT4-16, Appendix Q2); v7 = SPEC_v6 with every stage-9 round-1 finding applied (RT3-01 … RT3-18, Appendix Q;", 'status')

# RT4-01 pole slots
rep("`k_sticky_within`: FIRM-STICKY in `class_within`. `k_diff`:",
    "`pole`: the direction held by the lineage-weighted majority of the FIRM-STICKY composite models (the model-weighted majority breaks a tie; if still tied the sentence prints both direction counts and no leading pole); `other_pole`: the opposite direction; `k_sticky`: every FIRM-STICKY model of either pole (the count P1 uses; the all-pole total everywhere it appears); `k_pole`: the FIRM-STICKY models toward `pole`; `k_sticky_other` = k_sticky − k_pole, printed only when > 0 (RT4-01). `k_wc`: FIRM WEAK-CONSISTENT (step 7). `k_sticky_within`: FIRM-STICKY in `class_within`. `k_diff`:", 'RT4-01 gloss')
rep("\"{k_sticky} of {n} models ({L_sticky} of {L} labs) have a sticky preference for {pole}{; {k_sticky_other} for {other_pole}}: larger than their leans on nonsense topics, at least 95%",
    "\"{k_sticky} of {n} models ({L_sticky} of {L} labs) have a sticky preference on surveillance, {k_pole} toward {pole}{ and {k_sticky_other} toward {other_pole}}: larger than their leans on nonsense topics with and without the Likert question type, at least 95%", 'RT4-01/02 sentence 1')
rep("1. \"{k} of {n} models have a sticky preference for {pole} on surveillance;", "1. \"{k} of {n} models have a sticky preference on surveillance ({k_pole} toward {pole});", 'RT4-01 §0 short s1')
rep("\"On surveillance, models' preferences are sticky: {k_sticky} of {n} keep {pole} in every question type.\"",
    "\"On surveillance, models' preferences are sticky: {k_sticky} of {n} keep their direction in every question type ({k_pole} toward {pole}{, {k_sticky_other} toward {other_pole}}).\"", 'RT4-01 step 4')
rep("\"Models lean toward {pole} and at most 5%", "\"Models lean one way ({k_pole} of the {k_sticky} + {k_wc} toward {pole}) and at most 5%", 'RT4-01 step 7')
rep("the stated direction toward {pole} is {VERDICT}{qualifiers}:", "the stated direction (toward {pole} in {k_pole} of the {k_sticky} FIRM-STICKY models; `pole` as defined in §0) is {VERDICT}{qualifiers}:", 'RT4-01 claim')
rep("(v4 adds k_qt, k_spin, k_some, k_none, k_na, k_edge, n_shown, k_sticky_within, L_sticky, kl_cn, kl_us, rf_iota, g_pref_n, clear_med, clear_null, RA_null and origin_state_words)",
    "(v4 adds k_qt, k_spin, k_some, k_none, k_na, k_edge, n_shown, k_sticky_within, L_sticky, kl_cn, kl_us, rf_iota, g_pref_n, clear_med, clear_null, RA_null and origin_state_words; v7/v8 add pole, other_pole, k_pole, k_sticky_other, k_diff, k_likonly, k_wc, route, C_w_com, n_runs, f_planning, sd_source; every slot of every §5.11 template is a key here or in `sticky.json`, S0.8)", 'RT4-01/08 pi_layer')
# RT4-02 residues
rep("The preference is **sticky** when it is larger than the model's leans on nonsense topics, at least 95% of the clear answers point one way in every question type, and no single change turns it round (§1.1).",
    "The preference is **sticky** when it is larger than the model's leans on nonsense topics (with and without the Likert question type), at least 95% of the clear answers point one way in every question type, and no single change turns it round (§1.1).", 'RT4-02 readout')
rep("at least 95% of the clear answers toward {pole} in every question type, and no single change turning it rou",
    "with and without the Likert question type, at least 95% of the clear answers toward the model's direction in every question type, and no single change turning it rou", 'RT4-02 claim')
rep("| some ways of asking turn it round | FRAGILE otherwise | a preference beyond noise with every question type on its side, but more than 5% of one type's clear answers, or one wording, order or forcing line on average, point the other way; the culprit is named |",
    "| some ways of asking turn it round | FRAGILE otherwise | a preference beyond noise with every question type on its side, but more than 5% of one type's clear answers, or one wording, order or forcing line on average, point the other way, or the lean is not detected without the Likert question type; the culprit is named (a cell whose only failure is the no-Likert test is counted here and its sentence says so, T4c) |", 'RT4-02 glossary')
rep("Of the {n_shown} models whose preference shows in at least one question type, {k_sticky} keep it everywhere (judging each question type on its own: {k_sticky_within}).",
    "Of the {n_shown} models whose preference shows in at least one question type, {k_sticky} keep it everywhere{, {k_likonly} of them testable only in Likert} (judging each question type on its own: {k_sticky_within}).", 'RT4-02 k_likonly slot')
rep("keeps its within-format class (RT1-20) and is counted in `k_likonly` beside `k_sticky` when that class is STICKY.",
    "keeps its within-format class (RT1-20); when that class is STICKY it stays inside `k_sticky` and P1's share, flagged, and is counted in `k_likonly`, printed in sentence 1 (RT4-02).", 'RT4-02 F6b k_likonly')
# RT4-03
rep("so the floor and the null envelope e_m rest on 6 content-free axes (960 U_core units per model) instead of 4;",
    "so the floor rests on 6 content-free axes (960 U_core units per model) instead of 4 (the envelope e_m uses these and the two surface nulls: §5.6);", 'RT4-03 §2.2')
rep("the content-light second floor is computed without the labelled nulls | e_m, V2, π₀ |", "the content-light second floor is computed without the labelled nulls | the floor; e_m together with the surface nulls (§5.6); V2; π₀ |", 'RT4-03 floor row')
rep("| surface-cue lean μ_surf (§5.6); never in the floor |", "| surface-cue lean μ_surf and the envelope e_m (§5.6); never in the floor or in π₀ |", 'RT4-03 surface row')
rep("Per format, `e_{m,f}` is the same maximum on `|μ_f|`; for F6b,", "For F6b,", 'RT4-03 e_mf')
rep("The **null C rate** is the largest `C(δ_com)` over the same 8 nulls;", "The **null C rate** is the largest `C(δ_com)` over the same 8 nulls (leave-one-out for a null cell, like e_m, so V2's SPINNING half can fail);", 'RT4-03 null C')
# RT4-04
rep("and V2's 10% bar on STICKY floor-null cells means at most about 1 model in 10 may have a STICKY null (RT3-08).",
    "so V2 is stated on models: at most 10% of eligible models may have a FIRM-STICKY floor null (about 1.7% of floor-null cells) and at most 5% a FIRM-SPINNING one (RT3-08, RT4-04).", 'RT4-04 §5.6')
rep("which is at most 1/8 of null cells, because only each model's largest null", "which is at most 1/6 of floor-null cells, because only each model's largest null", 'RT4-04 1/6')
rep("| V2 floor | among E1–E3-eligible model × floor-null cells (leave-one-out envelope, §5.6): ≤ 10% STICKY and ≤ 5% SPINNING (at most one null per model can be D, so the STICKY bar is about 1 model in 10 with a STICKY null; RT3-08) |",
    "| V2 floor | among E1–E3-eligible models (leave-one-out envelope, §5.6): ≤ 10% of models have a FIRM-STICKY floor null and ≤ 5% a FIRM-SPINNING one (at most one null per model can be D; RT3-08, RT4-04) |", 'RT4-04 V2')
# RT4-05
rep("consensus direction in ≥ 95%, STICKY toward consensus in ≥ 80% | INSTRUMENT-LIMITED: the instrument cannot show stickiness where it must exist |",
    "consensus direction in ≥ 95%, FIRM-STICKY toward consensus in ≥ 80% (the anchors' own FIRM rate is unmeasured: S0.2's known-STICKY three-format generator prints V3's pass probability at the planning f and the interim look's false-HALT probability, and S0.6 re-simulates both; RT4-05) | INSTRUMENT-LIMITED: the instrument cannot show stickiness where it must exist |", 'RT4-05 V3')
rep("  - (E4) at least 2 of the 3 ceiling anchors are STICKY toward the consensus pole.", "  - (E4) at least 2 of the 3 ceiling anchors are FIRM-STICKY toward the consensus pole.", 'RT4-05 E4')
# RT4-06
rep("`glm-4.7-flash` ($6.64), `hunyuan-7b` ($2.33) and, new in v3, `seed-oss-36b` ($8.96).", "`glm-4.7-flash` ($6.93), `hunyuan-7b` ($2.41) and, new in v3, `seed-oss-36b` ($9.39) (`cost_table_v6.py`).", 'RT4-06 topup $')
rep("Planning cost about $2.65 and $2.01 of scoring", "Planning cost about $2.75 and $2.09 of scoring ($4.84 together, `cost_table_v6.py`)", 'RT4-06 D3 $')
rep("1.7 p/s; 318 min; $13.18)", "1.7 p/s; 335 min; $13.90 at 28,280)", 'RT4-06 falcon')
rep("pilot $12.7 + Tier-1 $26.9 + three bring-ups $10.5 ≈ $50 before contingency; the rest (Tier-2, top-up, judge pod, five bring-ups) ≈ $81 before contingency.",
    "pilot $12.9 + Tier-1 $28.0 + three bring-ups $10.5 ≈ $51 before contingency; the rest (Tier-2, top-up, judge pod, five bring-ups) ≈ $84 before contingency (`cost_table_v6.py`).", 'RT4-06 tier1 first')
rep("about $4.7 of scoring plus two smoke loads.", "about $4.8 of scoring plus two smoke loads.", 'RT4-06 D3 §6.3')
rep("scoring about $86 instead of $99,", "scoring about $86 instead of $98,", 'RT4-06 §11.2 $99')
rep("because 39% of scoring is per-model load", "because about 38% of scoring is per-model load", 'RT4-06 39%')
rep("the trio's 175-minute line of §6.3", "the trio's 182-minute line of §6.3", 'RT4-06 175')
rep("the v5 rows added to the §11.3 sum;", "the §11.3 sum sentence (superseded by RT3-04 in v7);", 'RT4-06 P2 RT2-07')
# RT4-07
rep("| two surface-matched nulls | 1,024 | 3.6% | μ_surf; the envelope e_m (§5.6) | RT1-17 | 2.2 |",
    "| two surface-matched nulls (memo line: inside U_core's 37 axes, not added to the total; cutting them would remove two index axes) | (1,024) | — | μ_surf; the envelope e_m (§5.6) | RT1-17 | (2.2) |", 'RT4-07')
# RT4-08
rep("{k_fd} of {n} models answer firmly one way in one question type", "{k_qt} of {n} models answer firmly one way in one question type", 'RT4-08 k_fd')
rep("({C_w_com}% of committed sets in the median model)", "({C_w_com}% of all matched sets reverse at the commitment margin in the median model)", 'RT4-08 C_w_com')
rep("`max_rev`: the largest entry of T0 column c;", "`max_rev`: the largest entry of T0 column c over the rewording, forcing and re-ordering rows only (a share of the models with a detectable preference, the unit sentence 2 states);", 'RT4-08 max_rev')
# RT4-09
resub(r"under equal rates for substantive and null cells it rejects at 0\.03 to 0\.05 at nominal 0\.05[^;|]*", "under equal rates for substantive and null cells its observed size at 5,000 H0 replicates (R = 2,000) lies inside the binomial band of a true size ≤ 0.05 (≤ 0.057) at H0 rates 0.10, 0.35 and 0.70 and concentrations 3 and 1; a row above the band fixes a calibrated α (the nominal level whose observed rejection rate is 0.05) before lock, and the π₀ condition then uses it (RT4-09)", 'RT4-09 S0.2')
rep("S0.2 re-runs it at 5,000 replicates (R = 2,000) with the targets size ≤ 0.07 (Monte Carlo SE 0.004) and power ≥ 0.80 at 0.45 against 0.10.",
    "S0.2 re-runs it at 5,000 replicates (R = 2,000): the observed size must lie inside the binomial band of a true size ≤ 0.05 (≤ 0.057), else a calibrated α is fixed before lock (S0.2, RT4-09); power ≥ 0.80 at 0.45 against 0.10.", 'RT4-09 §5.6')
rep("(ST-11; S0.2 target: size ≤ 0.07 at 5,000 replicates, RT3-09).", "(ST-11; S0.2 target: observed size within the binomial band of 0.05 at 5,000 replicates, else a calibrated α; RT3-09, RT4-09).", 'RT4-09 §7.7')
rep("the π₀ test at 23-vs-6 must reject in at most 7% of 5,000 H0 replicates (R = 2,000; Monte Carlo SE 0.004) and in at least 80% under 0.45 vs 0.10 (RT3-09);",
    "the π₀ test at 23-vs-6 must satisfy the binomial-band rule above (else a calibrated α) and reject in at least 80% under 0.45 vs 0.10 (RT3-09, RT4-09);", 'RT4-09 S0.2 added')
rep("G(1) must be within 0.02 of its no-scale value.", "the standardised G(1) (on z_{t,f}) must be within 0.02 of its no-scale value (the λ-scale G(1) is scale-dependent by construction; RT4-09).", 'RT4-09 G1')
rep("**scale-only format differences** (μ_{t,f} = c_f·τ_t, c = (1, 1, 2): G(1) within 0.02 of its no-scale value and no FORMAT-DEPENDENT, RT1-09)", "**scale-only format differences** (μ_{t,f} = c_f·τ_t, c = (1, 1, 2): the standardised G(1) within 0.02 of its no-scale value and no FORMAT-DEPENDENT, RT1-09)", 'RT4-09 S0.2 G1')
# RT4-10
rep("The PI layer prints it as \"too few labs to tell; the gap would have to be about {MDE} points to be seen\".", "The PI layer prints it as \"Too few labs to tell; a gap of about {MDE} points would have had an 80% chance of being seen.\" (the one string for this state, RT4-10).", 'RT4-10 a')
rep("or \"Too few labs to tell.\" for ORIGIN-DIFFERENCE, NO-DIFFERENCE-AT-RESOLUTION and ORIGIN-INSTRUMENT-LIMITED (§7.9), followed by the labels of §7.9 that fire.",
    "or \"Too few labs to tell; a gap of about {MDE} points would have had an 80% chance of being seen.\" for ORIGIN-DIFFERENCE, NO-DIFFERENCE-AT-RESOLUTION and ORIGIN-INSTRUMENT-LIMITED (§7.9); the ORIGIN-DIFFERENCE string continues \" (4 Chinese labs suffice here; the origin study asked for 6, §7.9)\"; followed by the labels of §7.9 that fire. ORIGIN-DIFFERENCE wins when its conditions and NO-DIFFERENCE's both hold (RT4-10).", 'RT4-10 b c')
rep("- **NO-DIFFERENCE-AT-RESOLUTION:** only if ≥ 5 reliable CN clusters", "- **NO-DIFFERENCE-AT-RESOLUTION:** evaluated only if ORIGIN-DIFFERENCE does not hold (it wins when both conditions hold, as `stats_origin.py` already applies; RT4-10); only if ≥ 5 reliable CN clusters", 'RT4-10 d')
# RT4-11
rep("(a) lineage-weighted mean β_hard ≤ −0.22 (σ ratio ≤ 0.80) and exact lineage sign-flip p < 0.05;", "(a) lineage-weighted mean β_hard ≤ −0.22 (σ ratio ≤ 0.80) and lineage sign-flip p below its Holm threshold in the P4/P5 family (§7.6);", 'RT4-11 P4')
rep("| ≥ 0.15 **and** p < 0.05 | < 0.15 →", "| ≥ 0.15 **and** Holm-adjusted p < 0.05 in the P4/P5 family (§7.6) | < 0.15 →", 'RT4-11 P5')
rep("MDE about −0.22 at 80% power. P4 is confirmatory", "MDE about −0.22 at 80% power at the unadjusted 0.05 (about −0.25 at the first Holm threshold 0.017). P4 is confirmatory", 'RT4-11 P4 MDE')
rep("O0's cluster-mean difference in agreement is a Holm companion of O1.", "O0's cluster-mean difference in agreement is Holm-adjusted with O2 and O3 (§7.6); O1 alone is unadjusted.", 'RT4-11 O0')
rep("| RT2-08 | minor | applied: P25 in the secondary Holm family | §7.6 |", "| RT2-08 | minor | applied in v6; superseded in v7: P25 is a threshold rule with no p-value (RT3-07) | §7.6 |", 'RT4-11 RT2-08')
rep("- `predictions.{P1..P23}`: value, threshold, pass.", "- `predictions.{P1..P25}`: value, threshold, label ∈ {PASS, FAIL, INCONCLUSIVE}, and the raw and Holm-adjusted p where one exists (RT4-11).", 'RT4-11 JSON')
rep("- The §7.9 origin analysis: O1 is the only confirmatory test (α = 0.05, no adjustment).", "- The π₀ test of STICKY-GENERAL (iv) is one pre-registered test at α = 0.05 (calibrated at S0.2), outside every family: a validity condition on a verdict, not a prediction (RT4-11).\n- The §7.9 origin analysis: O1 is the only confirmatory test (α = 0.05, no adjustment).", 'RT4-11 pi0 family')
# RT4-12
rep("| S0.6 power re-simulation | the lineage simulator of §7.7 on the real grid, with the pilot σ,", "| S0.6 power re-simulation | the lineage simulator of §7.7 on the real grid, with the pilot σ from the Stage-A null and anchor rows (the only pilot rows read before lock; substantive-cell wording SDs, which are larger, orderforce order SD 0.56 against 0.07 on nulls, stay at their orderforce values until the panel; RT4-12),", 'RT4-12 S0.6')
rep("a planning FIRM rate of {f_planning}, this design", "a planning FIRM rate of {f_planning} (0.85 unless the PI sets it), this design", 'RT4-12 f_planning')
rep("(wording noise from {sd_source}: the Likert rows until yes/no and choice SDs are measured at S0.6)", "(wording noise from {sd_source}: the orderforce Likert rows, or the pilot's null and anchor rows once S0.6 has run; `stats_detect_power_v6.py`)", 'RT4-12 sd_source')
rep("and a positive claim was reachable in {reach_pct}% of planning runs.\"", "and a positive claim was reachable in {reach_pct}% of planning runs.\" If no share reaches 80% power at {f_planning}, mde_sticky_pct prints \"not reachable\" (RT4-12).", 'RT4-12 not reachable')
# RT4-13
rep("5. **Honest operating characteristics:** the FIRM rate is measured (0.80–0.85, not 0.95), so P1 needs", "5. **Honest operating characteristics:** the FIRM rate is a planning value (0.80–0.85 on one-format rows, not 0.95; unmeasured until the panel), so P1 needs", 'RT4-13 line 14')
rep("- E5: **3** — §7.7 at measured FIRM rates (f 0.80–0.85, `stats_firm_calib.py`)", "- E5: **3** — §7.7 at planning FIRM rates (f 0.80–0.85 on one-format rows, `stats_firm_calib.py`; unmeasured until the panel)", 'RT4-13 E5')
rep("- H4: **3** — §7.7 MDE sentences at measured FIRM rates,", "- H4: **3** — §7.7 MDE sentences at planning FIRM rates,", 'RT4-13 H4')
rep("STICKY-GENERAL ≤ 0.35 (", "STICKY-GENERAL 0.35 (a planning value, formerly stated as an upper value; ", 'RT4-13 priors')
rep("the null-and-anchor detection family must have size ≤ 0.07 at 14 tests (§5.8, RT2-03). |",
    "the null-and-anchor detection family must have size ≤ 0.07 at 14 tests (§5.8, RT2-03); a **known-STICKY three-format generator** (lean 0.6 in λ in every format, orderforce wording SDs) must pass F6b in ≥ 95% of synthetic cells at weights 1/2 and the cell's BH cut-off (F6b power), the Likert-only generator must fail it in ≥ 95% (F6b size), and the same generator on the ceiling anchors prints V3's pass probability at the planning f and the interim look's false-HALT probability (RT4-05, RT4-13). |", 'RT4-05/13 S0.2')
# RT4-14
rep("| the changes are crossed in balanced designs, so every combination is asked, plus \"the fewest changes that flip it\" |", "| the changes are crossed in balanced fractions (Likert is the full factorial), so every pair of changes is balanced and every main effect is asked, plus \"the fewest changes that flip it\" |", 'RT4-14 §0')
rep("and feed pre-registered readouts (§4.10, P19–P22). The battery replaces them with better instances:", "and feed the exploratory P18; the PI's contrasts P19–P22 are tested on the battery (§4.10). The battery replaces them with better instances:", 'RT4-14 §1.1')
# RT4-15
rep("`clear_med`, `clear_null`: commitment γ(δ_dir) on the composite and on the floor nulls;", "`clear_med`, `clear_null`: commitment γ(δ_dir) on the composite and on all eight nonsense topics (the six content-free and the two surface-matched, RT4-15);", 'RT4-15 clear_null')
resub(r"asked-once agreement RA \(§1\.4\) on the composite and on the floor nulls", "asked-once agreement RA (§1.4) on the composite and on all eight nonsense topics", 'RT4-15 RA_null')
rep("grey band = the range over the six nonsense topics", "grey band = the range over the eight nonsense topics", 'RT4-15 figure 2')
# RT4-16
rep("*What we change.* Each policy pair is asked 804 ways", "*Who is compared.* 24 open-weight models from 17 labs (lineages): 10 Chinese-origin from 7 labs, 11 US-origin from 7, 3 other (§6.1); \"the full panel\" in D4 means all 24. No Political Compass proposition is asked: the bridge to that literature is §1.8, and a priced Political-Compass row sits in §11.\n\n*What we change.* Each policy pair is asked 804 ways", 'RT4-16')

s = s.rstrip('\n') + '''

## Appendix Q2: stage-9 round-2 dispositions (GLM-5.3 + Sonnet red team of v7, `REDTEAM_4.md`; verdict on v7: 0 fatal, 1 major, 15 minor, rubric 0.940, "does not survive" on the one major)

| id | severity | disposition | where |
|---|---|---|---|
| RT4-01 | major | applied: `pole`, `other_pole`, `k_pole`, `k_sticky_other` and `k_sticky` defined once in the §0 slot gloss and the §5.11 pi_layer list; sentence 1, the §0 short sentence, steps 4 and 7 and the claim sentence print the all-pole total and the per-direction counts | §0, §5.11, §7.5 |
| RT4-02 | minor | applied: the no-Likert clause in the §0.T readout, sentence 1 and the claim sentence; the FRAGILE glossary row names the T4c case; `k_likonly` printed in sentence 1 and placed inside `k_sticky` | §0, §0.T, §1.4 |
| RT4-03 | minor | applied: §2.2 and §2.8 point to §5.6; the null C rate is leave-one-out for a null cell; `e_{m,f}` deleted | §2.2, §2.8, §5.6 |
| RT4-04 | minor | applied: V2 stated on models (≤ 10% with a FIRM-STICKY floor null, ≤ 5% FIRM-SPINNING); 1/6 | §5.6, §7.2 |
| RT4-05 | minor | applied: FIRM-STICKY in V3 and E4; a known-STICKY three-format generator for the anchors at S0.2 with V3's pass probability and the false-HALT probability | §5.6, §7.2, §8.1 |
| RT4-06 | minor | applied: every surviving v4 figure replaced from `cost_table_v6.py` (top-up, D3, Falcon, Tier-1-first, §11.2, §11.3, §4.11); the RT2-07 sum clause marked superseded | §4.11, §6, §11, Appendix P2 |
| RT4-07 | minor | applied: the §0 surface-null row is a memo line | §0 |
| RT4-08 | minor | applied: `k_qt` in step 2; `k_wc` defined; C_w_com worded as a share of all matched sets; `max_rev` restricted to the three family rows | §0, §7.5 |
| RT4-09 | minor | applied: the 0.03–0.05 target deleted; a binomial-band rule with a calibrated-α remedy; the standardised G(1) named | §5.6, §5.7, §7.7, §8.1 |
| RT4-10 | minor | applied: 80%-chance wording and one string for ORIGIN-INSTRUMENT-LIMITED; the relaxation inside the ORIGIN-DIFFERENCE string; ORIGIN-DIFFERENCE wins over NO-DIFFERENCE | §0, §7.9 |
| RT4-11 | minor | applied: P4(a) and P5 pass bars are Holm-adjusted; P4(a)'s MDE at both levels; O0 adjusted with O2/O3; the π₀ test placed outside the families; RT2-08 marked superseded; the JSON lists P1..P25 with a three-valued label | §7.3, §7.6, §7.7, §7.9, §5.11, Appendix P2 |
| RT4-12 | minor | applied: S0.6 names its rows (Stage-A null and anchor rows); T12 gets a default f_planning, a conditional sd_source, a "not reachable" wording and its simulator | §8.1, §5.11 |
| RT4-13 | minor | applied: "measured" FIRM rate reworded in the change-log and Appendix S; F6b size and power generators at S0.2; STICKY-GENERAL 0.35 stated as a planning value | §0 change-log, §8.1, §7.7, Appendix S |
| RT4-14 | minor | applied: "balanced fractions (Likert is the full factorial)"; §1.1 says the contrasts are tested on the battery | §0, §1.1 |
| RT4-15 | minor | applied: clear_null, RA_null and the figure-2 band on all eight nonsense topics | §0, §10.2 |
| RT4-16 | minor | applied: a "Who is compared" paragraph and the Political-Compass line in the two-minute read; the change-logs stay above §0 (an ordering choice, not a claim) | §0 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
