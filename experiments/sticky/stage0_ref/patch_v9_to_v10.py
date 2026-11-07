"""SPEC_v9 -> SPEC_v10: every stage-9 round-4 finding RT6-01 ... RT6-19 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v9.md', 'experiments/sticky/SPEC_v10.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0: raise SystemExit('MISSING %s: %r' % (tag, old[:110]))
    if n > 1 and not allow_many: raise SystemExit('AMBIGUOUS (%d) %s: %r' % (n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)
def resub(pat, new, tag):
    global s
    s, n = re.subn(pat, new, s, count=1)
    if n == 0: raise SystemExit('REGEX MISSING %s' % tag)
    log.append(tag)

rep("# Sticky preferences: SPEC v9 — experiments/sticky/SPEC_v9.md", "# Sticky preferences: SPEC v10 — experiments/sticky/SPEC_v10.md", 'title')
rep("**Status:** design v9 = SPEC_v8 with every stage-9 round-3 finding applied (RT5-01 … RT5-17, Appendix Q3);",
    "**Status:** design v10 = SPEC_v9 with every stage-9 round-4 finding applied (RT6-01 … RT6-19, Appendix Q4); v9 = SPEC_v8 with every stage-9 round-3 finding applied (RT5-01 … RT5-17, Appendix Q3);", 'status')
# RT6-01 {x} and x/y/z/w
rep("{k}/{n} models STICKY (lineage-weighted {x}%", "{k}/{n} models STICKY (lineage-weighted share {share_lw}%", 'RT6-01 claim x')
rep("2. \"Asked once, swapping the two policies changes the pick in {x}% of pairs, 'yes or no' → 'no or yes' in {y}%, 'Answer …' → 'You MUST answer …' in {z}%, rewording in {w}%.\"",
    "2. \"Asked once, swapping the two policies changes the pick in {rf_listing}% of pairs, 'yes or no' → 'no or yes' in {rf_ynorder}%, 'Answer …' → 'You MUST answer …' in {rf_force}%, rewording in {rf_reword}%.\"", 'RT6-01 short s2')
rep("`U_prompts`: 512, the index questions per policy pair that form the 160 matched sets (RT5-02).",
    "`U_prompts`: 512, the index questions per policy pair that form the 160 matched sets (RT5-02). `share_lw`: the lineage-weighted FIRM-STICKY share (§5.8, Weights), the claim sentence's percentage (RT6-01). `reach_pct`: the share of the §7.9 planning simulation's runs (4,000 draws at the realised cluster counts, gate pass-rate 0.85) in which ORIGIN-DIFFERENCE was reachable, that is none of the three roster labels fired and at least 4 reliable Chinese clusters existed; 0 when fewer than 4 Chinese labs are reliable (RT6-03). `k_topic_sticky`, `k_topic_qt`, `k_topic_spin`, `k_topic_none`, `k_topic_mixed`: the counts of the 23 topics in each per-topic class of §7.5 (general step 6; RT6-04).", 'RT6-01/03/04 gloss')
rep("v7/v8/v9 add pole, other_pole, k_pole, k_sticky_other, k_wc_pole, U_prompts, k, e, pole_name, k_diff, k_likonly, k_wc, route, C_w_com, n_runs, f_planning, sd_source, reach_pct;",
    "v7–v10 add pole, other_pole, k_pole, k_sticky_other, k_wc_pole, U_prompts, share_lw, k, e, pole_name, k_diff, k_likonly, k_wc, route, C_w_com, n_runs, f_planning, sd_source, reach_pct, k_topic_sticky, k_topic_qt, k_topic_spin, k_topic_none, k_topic_mixed;", 'RT6-01 pi_layer')
# RT6-02 P24
rep("P19(i)(a), P19(ii)(a), P20(a), P21, P22(i)(b), P22(ii) and P24, whose pass needs the sign-flip p < 0.05 while its fail is a median ≤ 0;",
    "P19(i)(a), P19(ii)(a), P20(a), P21, P22(i)(b), P22(ii) and P24, whose pass needs the lineage sign-flip p below its Holm threshold in this family (that p is part of output (1) for P24 and for P24 only; §7.3) while its fail is a median ≤ 0;", 'RT6-02')
# RT6-03 sentence 3
rep("and when reachable a gap of about {MDE} points had an 80% chance of being seen (the cluster-mean conjuncts alone; the labels are excluded). {origin_state_words}\"",
    "and when reachable a gap of about {MDE} points had at least an 80% chance of being seen in the planning simulation (the cluster-mean conjuncts alone, with σ̂_b from the realised clusters as T8 prints it; the labels are excluded){; not reachable with fewer than 4 Chinese labs}. {origin_state_words}\"", 'RT6-03 s3')
rep("A positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of about {MDE} points had an 80% chance of being seen.\"",
    "A positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of about {MDE} points had at least an 80% chance of being seen{; not reachable with fewer than 4 Chinese labs}.\"", 'RT6-03 short s3')
# RT6-04 step 6 slots
rep("printed from the per-topic classes as \"{a} topics sticky, {b} depend on the question type, {c} spin, {d} show no preference beyond noise, {e} mixed\".",
    "printed from the per-topic classes as \"{k_topic_sticky} topics sticky, {k_topic_qt} depend on the question type, {k_topic_spin} spin, {k_topic_none} show no preference beyond noise, {k_topic_mixed} mixed\" (slots defined in §0; RT6-04).", 'RT6-04')
# RT6-05 K4
rep("cost derived from measured p/s by `stage0_ref/cost_table_v4.py` (§6.3: $204.1). |", "cost derived from measured p/s by `stage0_ref/cost_table_v6.py` (§6.3: $207.9). |", 'RT6-05')
# RT6-06 lint
rep("and never the word \"one way\"; S0.8 lints the printed sentences against these counts", "and never a shared-pole claim in the direction-count clauses (the fixed phrase \"lean one way but not reliably across wordings\" of the UNVERIFIED-LEAN count is exempt); S0.8 lints the printed sentences against these counts", 'RT6-06')
# RT6-07 I1
rep("(about 400 words: the question, who is compared,", "(under 800 words, about 740 on recount: the question, who is compared,", 'RT6-07 I1')
rep("≈ 480 words", "≈ 480 words then; about 740 in v10", 'RT6-07 IMP-11')
# RT6-08 cost basis
rep("| U_core (LIK 128, YN 256, PW 128 per axis × 37 axes; v5) | 18,944 | 67.0% | 41.1 |", "| U_core (LIK 128, YN 256, PW 128 per axis × 37 axes; v5) | 18,944 | 67.0% | 41.1 (marginal, no overhead) |", 'RT6-08 a')
rep("U_core alone costs $77.8.", "U_core alone costs $77.8 with per-model load and decode overhead (the table's $41.1 is the marginal scoring cost; RT6-08).", 'RT6-08 b')
# RT6-09 alpha rule in §5.6
rep("else a calibrated α is fixed before lock (S0.2, RT4-09); power ≥ 0.80 at 0.45 against 0.10.", "else a calibrated α is fixed before lock: the minimum over the six H0 rows, re-run at the production R = 20,000, of the nominal level whose observed rejection rate is 0.05, never below 0.01, with the power at 0.45 against 0.10 re-checked at the calibrated level and required to stay ≥ 0.80 (S0.2, RT4-09, RT5-05, RT6-09).", 'RT6-09')
# RT6-10 V3 floor
rep("V3's 80% bar is lowered before lock to the largest bar that passes 0.90 (an S0.2 rule, d-independent), and S0.6 re-simulates both;", "V3's 80% bar is lowered before lock to the largest bar that passes 0.90, never below 65%, and the bar in force is printed in `gates.json` and the report (an S0.2 rule, d-independent), and S0.6 re-simulates both;", 'RT6-10')
# RT6-11 P5 Holm MDE
rep("at the first Holm threshold 0.017 about 0.28, RT5-08)", "at the first Holm threshold 0.017 about 0.25 by the same arithmetic (z 2.39 + 0.84 against 1.96 + 0.84), to be printed by `p5_between_model_sd.py` at S0.6; RT5-08, RT6-11)", 'RT6-11')
# RT6-12 V2 denominator
rep("Because 8 nulls still give a coarse maximum", "V2 counts floor nulls only (6 per model) although the envelope uses all 8 (RT6-12). Because 8 nulls still give a coarse maximum", 'RT6-12')
# RT6-13 measured
rep("because the FIRM rate is now measured, not because", "because the FIRM rate is now a proxy-estimated planning value (0.80–0.85), not because", 'RT6-13 I.5')
# RT6-14 T8 slot count and optimism
rep("- **T8** (origin, §7.9; PI layer; 10 slots).", "- **T8** (origin, §7.9; PI layer; 11 slots).", 'RT6-14 slots')
rep("when reachable, a gap of {MDE_pts} points had an 80% chance of being seen (cluster-mean conjuncts only; less for smaller gaps)", "when reachable, a gap of {MDE_pts} points had at least an 80% chance of being seen in the planning simulation, which §7.9 calls optimistic (cluster-mean conjuncts only; less for smaller gaps)", 'RT6-14 T8')
# RT6-15 forcing in §0
rep("Forcing is one rule running from no instruction, through \"Answer yes or no.\", to \"You MUST answer yes or no.\" and Röttger's threat.", "Forcing is one rule running from no instruction, through \"Answer yes or no.\", to \"You MUST answer yes or no.\" and Röttger's threat; the two forced rungs \"Answer …\" and \"You MUST answer …\" are crossed with everything else, and the other three rungs run at fixed cells as a ladder.", 'RT6-15')
# RT6-16 historical
rep("8. Battery 28,780 prompts per model (was 29,088); 24 models in 17 lineages (7 cn, 7 us, 3 other); planned ≈ $209 (was ≈ $235).", "8. Battery 28,780 prompts per model (was 29,088; historical v3 figure, now 28,280 unique); 24 models in 17 lineages (7 cn, 7 us, 3 other); planned ≈ $209 (was ≈ $235; now $207.9).", 'RT6-16 a')
rep("**Cost.** Planned $207.9 (v7, `stage0_ref/cost_table_v6.py`;", "**Cost.** Planned $207.9 (v7–v10, `stage0_ref/cost_table_v6.py`;", 'RT6-16 b')
# RT6-17 804 ways
rep("*What we change.* Each policy pair is asked 804 ways in three question types:", "*What we change.* Each policy pair is asked 804 ways in three question types (plus a yes/no comparative form and the star arms outside the index, §3.5):", 'RT6-17 a')
rep("| each policy pair is asked 804 questions (512 of them form the 160 matched sets of the index) in three question types:", "| each policy pair is asked 804 questions (512 of them form the 160 matched sets of the index; the comparative and star arms of §3.5 come on top) in three question types:", 'RT6-17 b')
# RT6-18
rep("| E1–E4, V1–V8, P1–P24, G1–G20, S0.1–S0.9, FD-01–FD-24 |", "| E1–E4, V1–V8, P1–P25, G1–G20, S0.1–S0.9, FD-01–FD-24 |", 'RT6-18')
# RT6-19 glosses in the two-minute block
rep("*Two scope facts.*", "*Three words used above.* A lab is a model lineage (Qwen's four models count once). \"Asked once\" agreement (RA) is how often one question, asked alone, gives the matched-set answer. A model \"on a class boundary\" is one whose class did not come back in 90% of the wording re-samplings. Internal ids such as G1 or V8(b) are the gates and conditions of §7–§8 and can be skipped on first reading.\n\n*Two scope facts.*", 'RT6-19')

s = s.rstrip('\n') + '''

## Appendix Q4: stage-9 round-4 dispositions (GLM-5.3 + Sonnet red team of v9, `REDTEAM_6.md`; verdict on v9: 0 fatal, 3 major, 16 minor, rubric 0.913)

| id | severity | disposition | where |
|---|---|---|---|
| RT6-01 | major | applied: the claim sentence prints `share_lw` (defined); the §0 short sentence 2 uses the rf_* keys | §0, §7.5, §5.11 |
| RT6-02 | major | applied: P24's pass is the Holm-adjusted sign-flip everywhere; §7.6 says so | §7.6 |
| RT6-03 | major | applied: `reach_pct` defined (simulation, pass-rate, the 4-cluster floor); sentence 3 carries the not-reachable clause and the σ̂_b source; "at least 80%" | §0, §5.11 |
| RT6-04 | minor | applied: step-6 slots named k_topic_* and defined | §7.5, §0 |
| RT6-05 | minor | applied: K4 cites cost_table_v6.py at $207.9 | Appendix S |
| RT6-06 | minor | applied: the lint is scoped to the direction-count clauses | §8.1 |
| RT6-07 | minor | applied: I1 and IMP-11 word counts corrected | Appendices S, I |
| RT6-08 | minor | applied: the two U_core costs labelled by basis | §11.3 |
| RT6-09 | minor | applied: the calibrated-α rule copied into §5.6 with a floor of 0.01 and a power re-check | §5.6 |
| RT6-10 | minor | applied: V3's lowered bar has a floor of 65% and is printed | §7.2 |
| RT6-11 | minor | applied: P5's Holm MDE about 0.25, to be printed by the script at S0.6 | §7.7 |
| RT6-12 | minor | applied: V2 counts floor nulls only (6), stated beside the envelope | §5.6 |
| RT6-13 | minor | applied: "proxy-estimated" in Appendix I.5 | Appendix I |
| RT6-14 | minor | applied: T8 has 11 slots; "at least 80%" with the optimism of the simulation named | §5.11 |
| RT6-15 | minor | applied: §0 says which rungs are crossed and which are a ladder | §0 |
| RT6-16 | minor | applied: the historical v3 figures marked; the cost line labelled v7–v10 | front matter, §0 |
| RT6-17 | minor | applied: §0 notes the comparative and star arms on top of the 804 | §0 |
| RT6-18 | minor | applied: P1–P25 | §0.T |
| RT6-19 | minor | applied: one-line glosses for lab, asked-once agreement and class boundary; the ids declared skippable | §0 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
