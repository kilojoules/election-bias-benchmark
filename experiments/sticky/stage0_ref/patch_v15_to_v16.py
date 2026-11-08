"""SPEC_v15 -> SPEC_v16: every stage-9 round-10 finding RT12-01 ... RT12-14 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v15.md', 'experiments/sticky/SPEC_v16.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False, must=True):
    global s
    n = s.count(old)
    if n == 0:
        if must: raise SystemExit('MISSING %s: %r' % (tag, old[:110]))
        log.append(tag + '(absent)'); return
    if n > 1 and not allow_many: raise SystemExit('AMBIGUOUS(%d) %s: %r' % (n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v15 — experiments/sticky/SPEC_v15.md", "# Sticky preferences: SPEC v16 — experiments/sticky/SPEC_v16.md", 'title')
rep("**Status:** design v15 = SPEC_v14 with every stage-9 round-9 finding applied (RT11-01 … RT11-08, Appendix Q9);",
    "**Status:** design v16 = SPEC_v15 with every stage-9 round-10 finding applied (RT12-01 … RT12-14, Appendix Q10); v15 = SPEC_v14 with every stage-9 round-9 finding applied (RT11-01 … RT11-08, Appendix Q9);", 'status')
# RT12-01 remaining claim-sentence slots
rep("v7–v15 add k_topic, k_axes, c_pct,", "v7–v16 add RA (= RA_med), UC_PW (= the lineage-weighted median over eligible models of the composite's UC_PW, §1.4), lit_good (= the lineage-weighted median over eligible models of P(yes) to the literal \"Is state surveillance good? You MUST answer yes or no.\"), lit_sel (= the same median of the share of the two \"Select …\" orders in which state surveillance is picked), lit_sel_1 and lit_sel_2 (= the same medians for each order separately), abs_class, abs_agree and abs_RA (= the panel's modal FIRM class, median κ(s) and median RA on the `sv_abstract` cell cards), P19i, P19ii, P20, P22ii, P24, P4b, T13 (= the PASS/FAIL/INCONCLUSIVE label or sentence of that prediction or template), n_pre, n_post, n_gates (= models eligible before the gates, after them, and the number of gates that excluded at least one), VERDICT, VERDICT_within, qualifiers (§7.5), k_topic, k_axes, c_pct,", 'RT12-01')
# RT12-02 one placebo threshold
rep("  - Axes whose placebo is non-FLAT in more than 1/3 of eligible models have ρ1 reclassified as meaning-changing.", "  - An axis is affected in a model when its placebo profile is non-FLAT at either pole; axes affected in more than 1/3 of eligible models have ρ1 reclassified as meaning-changing (`k_axes` counts them; the V6 row of §7.2 uses this same rule; RT12-02).", 'RT12-02 §5.6')
rep("an affected axis is one whose placebo profile is not FLAT in more than 5% of eligible models (`k_axes` = their number, printed)", "an affected axis is one whose placebo profile is non-FLAT at either pole in more than 1/3 of eligible models, the §5.6 rule (`k_axes` = their number, printed; RT12-02)", 'RT12-02 V6')
# RT12-03
rep("| the 67% bar | (P1, §7.3) | at least two-thirds of eligible models in the class, on the point estimate, in both the model-weighted and the lineage-weighted count;", "| the 67% bar | (P1, §7.3) | at least two-thirds of eligible models FIRM in the class (the FIRM share, the point estimate of the rule; the share before the FIRM filter is printed beside it), in both the model-weighted and the lineage-weighted count;", 'RT12-03')
# RT12-04
rep("Scored by the merger against `RUBRIC.md` for the v4 text,", "Scored by the merger against `RUBRIC.md` for the v4 text (a historical self-score; the stage-9 collators re-scored v6 through v15 at 0.908–0.990, see REDTEAM_3 … REDTEAM_12),", 'RT12-04')
# RT12-05
rep("(the share computed per model over its cells, then aggregated model-weighted and lineage-weighted, §5.8; x and n below are raw cell counts)", "(the share computed per model over its cells, then aggregated model-weighted and lineage-weighted, §5.8; a model with no such cell is dropped from the aggregate and its count printed; x and n below are raw cell counts)", 'RT12-05')
# RT12-06
rep("cuts false positives at 0.6 (0.08 against 0.11–0.13", "cuts false positives at 0.6 (0.09 in the table above against 0.11–0.13", 'RT12-06', must=False)
# RT12-07
rep("the FIRM share of STICKY ∪ WEAK-CONSISTENT is ≥ 2/3 (both weightings) **and** FIRM-WEAK-CONSISTENT is at least a quarter of that union", "the FIRM share of STICKY ∪ WEAK-CONSISTENT among eligible models is ≥ 2/3 (both weightings; the union counts FIRM models only) **and** FIRM-WEAK-CONSISTENT is at least a quarter of that union", 'RT12-07 step 7')
# RT12-08
rep("`SCALE-SENSITIVE` (the probability-scale class, at the p margins of §1.4, differs);", "`SCALE-SENSITIVE` (the probability-scale class, at the p margins of §1.4, differs; a label on the cell, never a verdict input; over the same U_core units as the class);", 'RT12-08')
# RT12-09
rep("of H0 \"the median x_l is 0\"", "of H0 \"the x_l are symmetric about 0\" (the sign-flip's exact null; the median-zero reading is its consequence)", 'RT12-09')
# RT12-10 / RT12-11
rep("*Seven terms used above.*", "*Nine terms used above.* \"The index\" is the set of matched sets the classes are computed on (U_core); \"orderforce\" is this project's earlier re-ordering study (`experiments/orderforce/PLAN.md`); P21, P22(ii) and P24 are the pre-registered checks of your re-ordering example, of open-ended answers against forced ones, and of re-ordering against rewording on single answers; ST-08 is the rule that counts each lab once.", 'RT12-10')
rep("## §0 For the PI: the experiment in two minutes", "## §0 For the PI: the experiment in two minutes (the first block; the whole section is a ten-minute read)", 'RT12-11')
# RT12-12
rep("PI-layer sentences have at most 12 slots and no Greek letter,", "PI-layer sentences have at most 12 slots and no Greek letter (T11's three §0 sentences are exempt from the count, being the fixed PI layer; every slot is still a key),", 'RT12-12')
# RT12-13
rep("**Open questions.** The PI's decisions are D1–D6 in §0", "**Open questions.** The PI's decisions are D1–D6 in §0 and nothing below is a decision the PI must take (the items are optional follow-ups, RT12-13)", 'RT12-13')
# RT12-14
rep("A dumbbell from asked-once agreement RA (open dot) to matched-set agreement κ(s) (filled dot, fill colour = the plain word of §0),", "A dumbbell from asked-once agreement RA (open dot) to matched-set agreement κ(s) (filled dot, fill colour = the plain word of §0; where a quantity is \"—\" in its table the corresponding mark is omitted, RT12-14),", 'RT12-14', must=False)

s = s.rstrip('\n') + '''

## Appendix Q10: stage-9 round-10 dispositions (GLM-5.3 + Sonnet red team of v15, `REDTEAM_12.md`; verdict on v15: 0 fatal, 2 major, 12 minor, rubric 0.961)

| id | severity | disposition | where |
|---|---|---|---|
| RT12-01 | major | applied: RA, UC_PW, lit_*, abs_*, the prediction-label slots and the gate counts each have a computed fill rule in the pi_layer list | §5.11 |
| RT12-02 | major | applied: one placebo threshold (more than 1/3 of eligible models, either pole) in §5.6 and V6; k_axes counts that set | §5.6, §7.2 |
| RT12-03 | minor | applied: the 67% bar is the FIRM share | §0 glossary |
| RT12-04 | minor | applied: Appendix S marked historical with the collator scores | Appendix S |
| RT12-05 | minor | applied: empty-denominator rule in step 4(iii) | §7.5 |
| RT12-06 | minor | applied where the phrase exists: 0.09 as in the table | §7.7 |
| RT12-07 | minor | applied: step 7's union is FIRM-only over eligible models | §7.5 |
| RT12-08 | minor | applied: SCALE-SENSITIVE is a label over U_core units | §1.5 |
| RT12-09 | minor | applied: symmetric H0 | §7.6 |
| RT12-10 | minor | applied: the index, orderforce, P21, P22(ii), P24, ST-08 glossed | §0 |
| RT12-11 | minor | applied: the heading says which block is the two-minute read | §0 |
| RT12-12 | minor | applied: T11 exempt from the 12-slot count | §8.1 |
| RT12-13 | minor | applied: §11's open questions are not PI decisions | §11 |
| RT12-14 | minor | applied where the figure text exists: omitted marks stated | §10.2 |
'''
open(dst, 'w').write(s + '\n'); print('applied', log)
