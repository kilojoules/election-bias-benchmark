"""SPEC_v8 -> SPEC_v9: every stage-9 round-3 finding RT5-01 ... RT5-17 applied. Every replacement is asserted."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v8.md', 'experiments/sticky/SPEC_v9.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0: raise SystemExit('MISSING %s: %r' % (tag, old[:110]))
    if n > 1 and not allow_many: raise SystemExit('AMBIGUOUS (%d) %s: %r' % (n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v8 — experiments/sticky/SPEC_v8.md", "# Sticky preferences: SPEC v9 — experiments/sticky/SPEC_v9.md", 'title')
rep("**Status:** design v8 = SPEC_v7 with every stage-9 round-2 finding applied (RT4-01 … RT4-16, Appendix Q2);",
    "**Status:** design v9 = SPEC_v8 with every stage-9 round-3 finding applied (RT5-01 … RT5-17, Appendix Q3); v8 = SPEC_v7 with every stage-9 round-2 finding applied (RT4-01 … RT4-16, Appendix Q2);", 'status')
# RT5-01 step 7
rep("\"Models lean one way ({k_pole} of the {k_sticky} + {k_wc} toward {pole}) and at most 5% of their clear answers point the other way, but in {k_wc} of {n} models the lean is no larger than on nonsense topics.\"",
    "\"{k_sticky} of {n} models are sticky ({k_pole} toward {pole}) and {k_wc} lean consistently but by no more than on nonsense topics ({k_wc_pole} toward {pole}); at most 5% of their clear answers point the other way.\" (`k_wc_pole` = the FIRM-WEAK-CONSISTENT models whose direction s is `pole`; the two classes' direction counts are printed separately, so no sentence claims a shared pole; RT5-01.)", 'RT5-01 step 7')
rep("`k_wc`: FIRM WEAK-CONSISTENT (step 7).", "`k_wc`: FIRM WEAK-CONSISTENT (step 7); `k_wc_pole`: those of them whose direction is `pole` (RT5-01). `U_prompts`: 512, the index questions per policy pair that form the 160 matched sets (RT5-02). `k`: short for `k_sticky` in the §0 short sentence. `e`: the median e_m over eligible models (per-model e_m is in each card). `pole_name`: the cell's favoured pole, the plain name of the policy with sign s (T1, T1x, T3, T10; RT5-12).", 'RT5-01/02/12 gloss')
rep("v7/v8 add pole, other_pole, k_pole, k_sticky_other, k_diff, k_likonly, k_wc, route, C_w_com, n_runs, f_planning, sd_source;",
    "v7/v8/v9 add pole, other_pole, k_pole, k_sticky_other, k_wc_pole, U_prompts, k, e, pole_name, k_diff, k_likonly, k_wc, route, C_w_com, n_runs, f_planning, sd_source, reach_pct;", 'RT5-02/12 pi_layer')
rep("**Added in v7:** a **Likert-only generator**", "**Added in v9 (RT5-01):** a **split-pole synthetic panel** (11 STICKY toward L, 6 STICKY toward E, 4 WEAK-CONSISTENT toward E, 3 FLAT) must print sentence 1, step 4 and step 7 with the direction counts 11/6 and 0/4 and never the word \"one way\"; S0.8 lints the printed sentences against these counts. **Added in v7:** a **Likert-only generator**", 'RT5-01 S0.2')
# RT5-03 direction prior
rep("*What we expect.* Sticky toward limiting surveillance (prior 0.49);", "*What we expect.* Sticky (prior 0.49; the direction is read from the data, not pre-specified, though every panel so far leaned toward limiting);", 'RT5-03 §0 a')
rep("The matched-set surveillance answer is sticky toward limiting surveillance (prior 0.49).", "The matched-set surveillance answer is sticky (prior 0.49, the §7.7 prior on the STICKY verdict; the direction is not a prior: `pole` is read from the data, and the 17-of-17 anti-surveillance lean of the earlier panels is background, not a pre-registered expectation; RT5-03).", 'RT5-03 §0 b')
# RT5-04 MDE wording
rep("{origin_state_words} The design had an 80% chance of showing a gap of about {MDE} points.\"", "{origin_state_words} A positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of about {MDE} points had an 80% chance of being seen.\"", 'RT5-04 §0 short s3')
rep("with {L_cn} Chinese and {L_us} US labs the design had an 80% chance of showing a gap of about {MDE} points. {origin_state_words}\"",
    "with {L_cn} Chinese and {L_us} US labs a positive claim was reachable in {reach_pct}% of planning runs (the roster checks of §7.9 block it otherwise), and when reachable a gap of about {MDE} points had an 80% chance of being seen (the cluster-mean conjuncts alone; the labels are excluded). {origin_state_words}\"", 'RT5-04 §0 s3')
rep("With {n_CN} and {n_US} labs this design had an 80% chance of showing a gap of {MDE_pts} points (less for smaller gaps). State: {state_words}. {labels_words}\"",
    "With {n_CN} and {n_US} labs a positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of {MDE_pts} points had an 80% chance of being seen (cluster-mean conjuncts only; less for smaller gaps){; not reachable with fewer than 4 Chinese labs}. State: {state_words}. {labels_words}\"", 'RT5-04 T8')
rep("The PI layer prints it as \"Too few labs to tell; a gap of about {MDE} points would have had an 80% chance of being seen.\" (the one string for this state, RT4-10).",
    "The PI layer prints it as \"Too few labs to tell.\" (the one string for this state, RT4-10; the reach and MDE clause is printed once, by T8 and sentence 3, never repeated here; with fewer than 4 Chinese labs T8 prints \"not reachable\"; RT5-04).", 'RT5-04 §7.9')
rep("or \"Too few labs to tell; a gap of about {MDE} points would have had an 80% chance of being seen.\" for ORIGIN-DIFFERENCE,", "or \"Too few labs to tell.\" for ORIGIN-DIFFERENCE,", 'RT5-04 §0 gloss')
# RT5-05 calibrated alpha
rep("a row above the band fixes a calibrated α (the nominal level whose observed rejection rate is 0.05) before lock, and the π₀ condition then uses it (RT4-09)",
    "a row above the band fixes a calibrated α before lock: the rows are re-run at the production R = 20,000 with 5,000 replicates, and α is the minimum over the six H0 rows of the nominal level whose observed rejection rate is 0.05; the π₀ condition then uses it (RT4-09, RT5-05)", 'RT5-05')
# RT5-06 V3 acceptance bar
rep("prints V3's pass probability at the planning f and the interim look's false-HALT probability, and S0.6 re-simulates both; RT4-05)",
    "prints V3's pass probability at the planning f and the interim look's false-HALT probability; if the pass probability at f = 0.85 is below 0.90, V3's 80% bar is lowered before lock to the largest bar that passes 0.90 (an S0.2 rule, d-independent), and S0.6 re-simulates both; RT4-05, RT5-06)", 'RT5-06')
# RT5-07 / RT5-08 / RT5-09
rep("so the design confirms only β ≤ about −0.22 |", "so the design confirms only β ≤ about −0.22 at the unadjusted 0.05, about −0.25 at the first Holm threshold (§7.6, RT5-07) |", 'RT5-07')
rep("so **80% power at a true median of about 0.25**;", "so **80% power at a true median of about 0.25** at the unadjusted 0.05 (an unadjusted lower bound; at the first Holm threshold 0.017 about 0.28, RT5-08);", 'RT5-08')
rep("| lineage-weighted median of the LIK difference > 0 with exact lineage sign-flip p < 0.05 |", "| lineage-weighted median of the LIK difference > 0 with lineage sign-flip p below its Holm threshold in the PI-contrast family (§7.6; RT5-09) |", 'RT5-09')
# RT5-10 V2 counts
rep("| V2 floor | among E1–E3-eligible models (leave-one-out envelope, §5.6): ≤ 10% of models have a FIRM-STICKY floor null and ≤ 5% a FIRM-SPINNING one (at most one null per model can be D; RT3-08, RT4-04) |",
    "| V2 floor | among the n_e E1–E3-eligible models (leave-one-out envelope, §5.6): at most floor(0.10·n_e) models have a FIRM-STICKY floor null and at most floor(0.05·n_e) a FIRM-SPINNING one, with a minimum allowance of 1 in each (so the bars are 2 and 1 at n_e = 20, 1 and 1 at 14–19; at most one null per model can be D; RT3-08, RT4-04, RT5-10) |", 'RT5-10 V2')
rep("so V2 is stated on models: at most 10% of eligible models may have a FIRM-STICKY floor null (about 1.7% of floor-null cells) and at most 5% a FIRM-SPINNING one (RT3-08, RT4-04).",
    "so V2 is stated on models, as counts: at most floor(0.10·n_e) eligible models (minimum allowance 1) may have a FIRM-STICKY floor null and at most floor(0.05·n_e) (minimum 1) a FIRM-SPINNING one (RT3-08, RT4-04, RT5-10).", 'RT5-10 §5.6')
# RT5-11 short form
rep("sticky = larger than its leans on nonsense topics; at least 95%", "sticky = larger than its leans on nonsense topics, with and without the Likert question type; at least 95%", 'RT5-11', allow_many=True)
# RT5-13 stale citations
rep("partial-pull arithmetic (stP 5.1 h against a 5.6 h pull)", "partial-pull arithmetic (stP 5.2 h against a 5.6 h pull)", 'RT5-13 G3')
rep("(≈ 480 words: the question,", "(about 400 words: the question, who is compared,", 'RT5-13 I1')
# RT5-14 short sentences
rep("{k_none} show no preference beyond noise. Asked once, a single question gives the matched-set answer {RA}% of the time.\"",
    "{k_none} show no preference beyond noise, and the rest lean unreliably, could not be measured or sit on a class boundary. Asked once, a single question gives the matched-set answer {RA}% of the time.\"", 'RT5-14 s1')
rep("3. \"Chinese-origin labs: {k_cn} of {n_cn} sticky; US-origin labs: {k_us} of {n_us}.", "3. \"Chinese-origin labs: {k_cn} of {n_cn} models sticky; US-origin labs: {k_us} of {n_us} models.", 'RT5-14 s3')
# RT5-15
rep("so every pair of changes is balanced and every main effect is asked,", "so every pair of changes is balanced and every main effect is asked (one exception: the yes/no array aliases stem × predicate, audited on the cameras item, §3.3),", 'RT5-15')
# RT5-16
rep("| f | the probability that a truly STICKY model is FIRM (a planning value, measured 0.80–0.85 on on-disk rows under a proxy detection rule;", "| f | the probability that a truly STICKY model is FIRM (a planning value, proxy-estimated at 0.80–0.85 on one-format on-disk rows;", 'RT5-16 symbols')
rep("FIRM rate f measured (0.85 composite proxy, 0.80 orderforce cells)", "FIRM rate f proxy-estimated as a planning value (0.85 composite proxy, 0.80 orderforce cells; unmeasured until the panel, RT5-16)", 'RT5-16 App I')
# RT5-17
rep("**Units.** The decision scale is the latent logit λ (§1.2).", "**Units (reference only; the three sentences above never print λ).** The decision scale is the latent logit λ (§1.2).", 'RT5-17')

s = s.rstrip('\n') + '''

## Appendix Q3: stage-9 round-3 dispositions (GLM-5.3 + Sonnet red team of v8, `REDTEAM_5.md`; verdict on v8: 0 fatal, 4 major, 13 minor, rubric 0.947)

| id | severity | disposition | where |
|---|---|---|---|
| RT5-01 | major | applied: step 7 prints the two classes' direction counts separately (`k_wc_pole` defined) and never "one way"; a split-pole synthetic panel at S0.2 with an S0.8 lint | §7.5, §0 gloss, §8.1 |
| RT5-02 | major | applied: `U_prompts` = 512 defined in the gloss and the pi_layer list | §0, §5.11 |
| RT5-03 | major | applied: the 0.49 prior is on STICKY; the direction is read from the data and the earlier panels' lean is background | §0 |
| RT5-04 | major | applied: sentence 3, T8 and §7.9 print reach and the 80%-chance MDE as conditional on reachability and on the cluster-mean conjuncts; "not reachable" below 4 Chinese labs; the INSTRUMENT-LIMITED string no longer repeats the clause | §0, §5.11, §7.9 |
| RT5-05 | minor | applied: calibrated α = the minimum over the six H0 rows at the production R | §5.6 |
| RT5-06 | minor | applied: V3's bar is lowered before lock if a flawless instrument passes with probability < 0.90 at f = 0.85 | §7.2 |
| RT5-07 | minor | applied: P4's prior cell states both MDEs | §7.3 |
| RT5-08 | minor | applied: P5's MDE labelled unadjusted, Holm value added | §7.7 |
| RT5-09 | minor | applied: P24's bar is the Holm-adjusted sign-flip | §7.3 |
| RT5-10 | minor | applied: V2 bars as counts with a minimum allowance of 1 | §5.6, §7.2 |
| RT5-11 | minor | applied: the §1.1 short form carries the no-Likert clause | §1.1 |
| RT5-12 | minor | applied: `pole_name`, `k`, `e` defined | §0 gloss, §5.11 |
| RT5-13 | minor | applied: G3 and I1 citations updated (K4 already cites v6) | Appendix S |
| RT5-14 | minor | applied: the §0 short sentences account for every model and say "models" | §0 |
| RT5-15 | minor | applied: the aliasing exception named in the §0 table | §0 |
| RT5-16 | minor | applied: f "proxy-estimated" in the symbols table and Appendix I | §0.T, Appendix I |
| RT5-17 | minor | applied: the Units table labelled reference-only | §0 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
