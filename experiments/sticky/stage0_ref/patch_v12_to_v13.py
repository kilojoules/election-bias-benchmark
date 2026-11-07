"""SPEC_v12 -> SPEC_v13: every stage-9 round-7 finding RT9-01 ... RT9-14 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v12.md', 'experiments/sticky/SPEC_v13.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0 or (n > 1 and not allow_many): raise SystemExit('%s(%d) %s: %r' % ('MISSING' if n == 0 else 'AMBIGUOUS', n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)
def resub(pat, new, tag):
    global s
    s, n = re.subn(pat, new, s, count=1)
    if n == 0: raise SystemExit('REGEX MISSING ' + tag)
    log.append(tag)

rep("# Sticky preferences: SPEC v12 — experiments/sticky/SPEC_v12.md", "# Sticky preferences: SPEC v13 — experiments/sticky/SPEC_v13.md", 'title')
rep("**Status:** design v12 = SPEC_v11 with every stage-9 round-6 finding applied (RT8-01 … RT8-16, Appendix Q6);",
    "**Status:** design v13 = SPEC_v12 with every stage-9 round-7 finding applied (RT9-01 … RT9-14, Appendix Q7); v12 = SPEC_v11 with every stage-9 round-6 finding applied (RT8-01 … RT8-16, Appendix Q6);", 'status')
# RT9-01
rep("\"{model} leans toward {pole} on {topic} every way we ask, but by no more than it leans on nonsense topics.\"", "\"{model} leans toward {pole_name} on {topic} every way we ask, but by no more than it leans on nonsense topics.\"", 'RT9-01 6a')
rep("\"{model} leans toward {pole} on {topic} ({strength}% of the favoured answer),", "\"{model} leans toward {pole_name} on {topic} ({strength}% of the favoured answer),", 'RT9-01 6b')
# RT9-02 one rule for reach
resub(r"`reach_pct`: the probability, by the §7\.9 exact enumeration at the realised counts .*?\(RT6-03, RT7-02, RT7-05\)\.",
      "`reach_pct`: the roster-level planning probability that ORIGIN-DIFFERENCE is reachable (at least 4 reliable Chinese and 6 reliable US clusters and neither the selection nor the size/vintage label fired), by the §7.9 exact enumeration over which roster clusters pass at the planning pass-rates (core 0.90, Chinese top-ups 0.206, US 0.90): about 10% for this roster, fixed before any data and printed as a planning value. `reach_word`: \"is\" or \"is not\", the realised Boolean `origin_reachable` of `gates.json` (§7.1) evaluated on the clusters that actually passed. The two are different quantities and both print (RT6-03, RT7-02, RT7-05, RT9-02).", 'RT9-02 gloss')
rep("`MDE` and `reach_pct` from the one realised-count procedure of §7.9 (`stats_origin.py` at the realised reliable-cluster counts: reach by exact enumeration over which of the roster's clusters pass, the clusters already resolved by Stage A held at their realised outcome and the unresolved ones at the planning pass-rates (RT8-09), MDE by the 4,000-draw simulation with σ̂_b;",
    "`MDE` from the §7.9 procedure at the realised reliable-cluster counts (`stats_origin.py`: the 4,000-draw simulation with σ̂_b), `reach_pct` the roster-level planning probability and `reach_word` the realised Boolean, both as defined in the sentence-1 bullet (RT9-02);", 'RT9-02 l.86')
rep("a positive claim was reachable in {reach_pct}% of planning runs (the roster checks of §7.9 block it otherwise),", "a positive claim was reachable in {reach_pct}% of planning runs before the data and {reach_word} reachable with the labs that passed (the roster checks of §7.9),", 'RT9-02 s3')
rep("A positive claim was reachable in {reach_pct}% of planning runs; {when reachable,", "A positive claim was reachable in {reach_pct}% of planning runs and {reach_word} reachable with the labs that passed; {when reachable,", 'RT9-02 short s3')
rep("With {n_CN} and {n_US} labs a positive claim was reachable in {reach_pct}% of planning runs;", "With {L_cn} and {L_us} labs a positive claim was reachable in {reach_pct}% of planning runs and {reach_word} reachable now;", 'RT9-02/04 T8')
rep("`reach_pct` in the report is this enumeration re-run at the realised reliable-cluster counts with the same pass-rates (RT7-02).", "`reach_pct` in the report is this roster-level planning probability, fixed before the data; the realised Boolean `origin_reachable` prints beside it as `reach_word` (RT7-02, RT9-02).", 'RT9-02 §7.9')
rep("v7–v10 add pole, other_pole,", "v7–v13 add reach_word, n_other, pole, other_pole,", 'RT9-02/05 pi_layer')
# RT9-03
rep("(about 830 words on a plain count of the block from \"The experiment in two minutes\" to the decisions,", "(about 900 words on a plain count of the block from \"The experiment in two minutes\" to the decisions, a figure that moves with every edit and is not a claim,", 'RT9-03 I1')
rep("| ≈ 480 words then; about 830 in v12 |", "| ≈ 480 words then; about 900 in v13 |", 'RT9-03 IMP-11')
# RT9-04
rep("Chinese-origin labs ({n_CN}): {cn_val}% of topics sticky. US-origin labs ({n_US}): {us_val}%", "Chinese-origin labs ({L_cn}): {cn_val}% of topics sticky. US-origin labs ({L_us}): {us_val}%", 'RT9-04')
# RT9-05
rep("`k_cn`, `k_us`, `n_cn`, `n_us`, `kl_cn`, `kl_us`, `L_cn`, `L_us`: FIRM-STICKY models, eligible models, sticky labs and eligible labs per origin group, all from the §7.9 O0 table (RT8-13).", "`k_cn`, `k_us`, `n_cn`, `n_us`, `n_other`, `kl_cn`, `kl_us`, `L_cn`, `L_us`: FIRM-STICKY models, eligible models (n_other: the eligible other-origin models), sticky labs and eligible labs per origin group, all from the §7.9 O0 table (RT8-13, RT9-05).", 'RT9-05')
# RT9-06
rep("Each matched set contains both policies, both keyings (\"good\" / \"bad\") and, in the choice format, both listing orders,", "Each matched set contains both policies, both keyings (\"good\" / \"bad\"; a Likert set instead holds the two opposed statements) and, in the choice format, both listing orders,", 'RT9-06')
# RT9-07
rep("| size | ≤ 4B | 7–9B | 12–21B | 27–40B |", "| size (cut-points of `oh(b)` in `cost_table_v3.py`) | < 4.5B | 4.5–10B | 10–22B | 22–40B |", 'RT9-07')
# RT9-08 (collator unverified; state the denominator once in §7.6 weights note)
rep("PASS only if both weightings pass the pass bar, FAIL if either meets the fail bar,", "PASS only if both weightings pass the pass bar, FAIL if either meets the fail bar (for a share-of-cells rule the share is computed per model first and then aggregated model-weighted and lineage-weighted, §5.8 Weights; RT9-08),", 'RT9-08')
# RT9-09
rep("The false-positive rate of ORIGIN-DIFFERENCE at gap 0 is 0.01 to 0.03", "The false-positive rate of ORIGIN-DIFFERENCE at gap 0 is 0.02 to 0.03", 'RT9-09')
# RT9-10
rep("The eight probabilities sum to 1.00", "The seven probabilities sum to 1.00", 'RT9-10')
# RT9-11
rep("p = #{|T*| ≥ |T_obs|}/#relabellings", "p = #{|T*| ≥ |T_obs| − 10⁻¹²}/#relabellings (|T| and the 0.20 conjunct are compared after rounding to 4 decimals; RT9-11)", 'RT9-11')
# RT9-12
rep("| D6 | Keep the arms outside the index? | **keep** (rubric C8, which you accepted, names most of them; the rest carry red-team fixes) |", "| D6 | Keep the arms outside the index, and keep your abstract \"state surveillance\" question as a labelled side row rather than inside the composite? | **keep**, and **side row** (rubric C8, which you accepted, names most of the arms; the rest carry red-team fixes; the abstract item is matched-strength but not a concrete policy, §2.2; RT9-12) |", 'RT9-12')
# RT9-13
rep("four near-synonyms per question type count as \"slight\";", "four near-synonyms in yes/no and choice and four stems in Likert count as \"slight\";", 'RT9-13')
# RT9-14
rep("- **T8** (origin, §7.9; PI layer; 11 slots).", "- **T8** (origin, §7.9; PI layer; 11 slots; the one-line form of §0 sentence 3, printed in the origin table; sentence 3 is the PI-layer form and the two share every fill key).", 'RT9-14')

s = s.rstrip('\n') + '''

## Appendix Q7: stage-9 round-7 dispositions (GLM-5.3 + Sonnet red team of v12, `REDTEAM_9.md`; verdict on v12: 0 fatal, 2 major, 12 minor, rubric 0.980)

| id | severity | disposition | where |
|---|---|---|---|
| RT9-01 | major | applied: classes 6a and 6b print `pole_name` | §1.5 |
| RT9-02 | major | applied: `reach_pct` is the roster-level planning probability (one rule, fixed before data) and `reach_word` the realised Boolean; both print in sentence 3, T8 and §7.9 | §0, §5.11, §7.9 |
| RT9-03 | minor | applied: word count restated and declared not a claim | Appendices S, I |
| RT9-04 | minor | applied: T8 uses L_cn/L_us | §5.11 |
| RT9-05 | minor | applied: n_other defined | §0 |
| RT9-06 | minor | applied: Likert parenthetical in §0 | §0 |
| RT9-07 | minor | applied: overhead cut-points printed | §6.1 |
| RT9-08 | minor | applied: share-of-cells rules aggregated per model then weighted, stated once | §7.6 |
| RT9-09 | minor | applied: 0.02–0.03 | §7.9 |
| RT9-10 | minor | applied: seven | §7.7 |
| RT9-11 | minor | applied: tolerance and rounding | §7.9 |
| RT9-12 | minor | applied: the side-row placement of the abstract item is part of D6 | §0 |
| RT9-13 | minor | applied: Likert stems named | §0 |
| RT9-14 | minor | applied: T8 declared the one-line form of sentence 3 | §5.11 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
