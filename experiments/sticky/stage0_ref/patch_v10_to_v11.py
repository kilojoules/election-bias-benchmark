"""SPEC_v10 -> SPEC_v11: every stage-9 round-5 finding RT7-01 ... RT7-12 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v10.md', 'experiments/sticky/SPEC_v11.md'
s = open(src).read(); log = []
def rep(old, new, tag):
    global s
    n = s.count(old)
    if n != 1: raise SystemExit('%s %s: %r' % ('MISSING' if n == 0 else 'AMBIGUOUS', tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v10 — experiments/sticky/SPEC_v10.md", "# Sticky preferences: SPEC v11 — experiments/sticky/SPEC_v11.md", 'title')
rep("**Status:** design v10 = SPEC_v9 with every stage-9 round-4 finding applied (RT6-01 … RT6-19, Appendix Q4);",
    "**Status:** design v11 = SPEC_v10 with every stage-9 round-5 finding applied (RT7-01 … RT7-12, Appendix Q5); v10 = SPEC_v9 with every stage-9 round-4 finding applied (RT6-01 … RT6-19, Appendix Q4);", 'status')
# RT7-01 Holm m
rep("two-sided, Holm over the seven p-values. The report prints PASS, FAIL or INCONCLUSIVE first,",
    "two-sided, Holm over the m rules that yield a p-value (m ≤ 7; a rule that is untestable, such as P22(i)(b) with fewer than the eligible models it needs, prints no p and leaves the family, so m is the number of testable rules and is printed beside P24's label; RT7-01). The report prints PASS, FAIL or INCONCLUSIVE first,", 'RT7-01')
# RT7-02 one MDE/reach procedure
rep("`MDE` from the §7.9 enumeration at the realised cluster counts (ST-05);",
    "`MDE` and `reach_pct` from the one realised-count procedure of §7.9 (`stats_origin.py` at the realised reliable-cluster counts: reach by exact enumeration over which clusters pass at the planning pass-rates, MDE by the 4,000-draw simulation with σ̂_b; ST-05, RT7-02);", 'RT7-02 gloss MDE')
rep("`reach_pct`: the share of the §7.9 planning simulation's runs (4,000 draws at the realised cluster counts, gate pass-rate 0.85) in which ORIGIN-DIFFERENCE was reachable, that is none of the three roster labels fired and at least 4 reliable Chinese clusters existed; 0 when fewer than 4 Chinese labs are reliable (RT6-03).",
    "`reach_pct`: the probability, by the §7.9 exact enumeration at the realised counts (core clusters pass with 0.90, Chinese top-ups 0.206, US 0.90, as in §7.9's planning probabilities), that ORIGIN-DIFFERENCE is reachable: at least 4 reliable Chinese and 6 reliable US clusters and neither the selection nor the size/vintage label fired (the same definition as `origin_reachable` in `gates.json`, §7.1; the ceiling label needs outcomes and enters only in Stage B); 0 when fewer than 4 Chinese labs are reliable (RT6-03, RT7-02, RT7-05).", 'RT7-02/05 reach_pct')
rep("- **Origin contrast (§7.9):** the MDE and the state probabilities are computed there, by exact enumeration (ST-05).",
    "- **Origin contrast (§7.9):** reach and the state probabilities are computed there by exact enumeration, the MDE by the 4,000-draw simulation at the realised counts (ST-05, RT7-02).", 'RT7-02 §7.7')
rep("A positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of about {MDE} points had at least an 80% chance of being seen{; not reachable with fewer than 4 Chinese labs}.\"",
    "A positive claim was reachable in {reach_pct}% of planning runs; when reachable, a gap of about {MDE} points (at the spread of sticky-topic shares the labs actually showed) had at least an 80% chance of being seen{; not reachable with fewer than 4 Chinese labs}.\"", 'RT7-02 short s3')
rep("`MDE_pts` = the MDE at the realised counts by the simulation of §7.9 (4,000 draws, bisection, seed 20261107) with σ̂_b =",
    "`MDE_pts` = the MDE at the realised counts by the simulation of §7.9 (4,000 draws, bisection, seed 20261107; the one procedure named in the §0 gloss, RT7-02) with σ̂_b =", 'RT7-02 T8')
rep("**a positive claim reachable 0.10** (0.30 if each top-up passes with probability 0.5; 0.04 at pass-rate 0.75).",
    "**a positive claim reachable 0.10** (0.30 if each top-up passes with probability 0.5; 0.04 at pass-rate 0.75). `reach_pct` in the report is this enumeration re-run at the realised reliable-cluster counts with the same pass-rates (RT7-02).", 'RT7-02 §7.9')
# RT7-03 slot labels
rep("- **T1** (PI layer, one cell; 10 slots).", "- **T1** (PI layer, one cell; 11 slots).", 'RT7-03 T1')
rep("- **T1x** (technical, same cell; 14 slots).", "- **T1x** (technical, same cell; 16 slots over two sentences, 10 and 6).", 'RT7-03 T1x')
rep("- **T5** (6 slots).", "- **T5** (7 slots).", 'RT7-03 T5')
rep("- **T7** (panel; 8 slots).", "- **T7** (panel; 9 slots).", 'RT7-03 T7')
rep("technical template sentences at most 14 (the §7.5 technical claim paragraph is checked for slot validity only)", "technical template sentences at most 14 per sentence (the §7.5 technical claim paragraph is checked for slot validity only; RT7-03)", 'RT7-03 S0.8')
# RT7-04
rep("*What we change.* Each policy pair is asked 804 ways in three question types (plus a yes/no comparative form and the star arms outside the index, §3.5):",
    "*What we change.* Each policy pair is asked 804 ways (the index's 512 questions plus 292 comparative, ladder and star-arm questions, §3.5) in three question types:", 'RT7-04')
# RT7-06 word count
rep("(under 800 words, about 740 on recount: the question, who is compared,", "(about 820 words on a plain count of lines 39–63, lower with the slots collapsed: the question, who is compared,", 'RT7-06 I1')
rep("| ≈ 480 words then; about 740 in v10 |", "| ≈ 480 words then; about 820 in v11 |", 'RT7-06 IMP-11')
# RT7-07
rep("(2) One test, run after the verdicts, altering none:", "(2) One test, run after the verdicts, altering none of them except P24's label, whose pass bar is this test (RT7-07):", 'RT7-07')
# RT7-08
rep("never below 0.01, with the power at 0.45 against 0.10 re-checked at the calibrated level and required to stay ≥ 0.80", "never below 0.01, with the power at 0.45 against 0.10 re-checked at the calibrated level and required to stay ≥ 0.80; if the floor binds or the power falls below 0.80, condition (iv) of STICKY-GENERAL is dropped and the verdict carries the label \"π₀ test uncalibrated\" (RT7-08)", 'RT7-08')
# RT7-09
rep("smoke-gated CN top-up row ($9.52),", "smoke-gated CN top-up row ($9.52 then; $9.39 in v10's §6.1),", 'RT7-09')
# RT7-10
rep("    - Planned $207.9 (v7, `stage0_ref/cost_table_v6.py`", "    - Planned $207.9 (v7–v11, `stage0_ref/cost_table_v6.py`", 'RT7-10')
# RT7-11
rep("kept and sharpened (ST-01 measured f;", "kept and sharpened (ST-01 proxy-estimated f, a planning value;", 'RT7-11')
# RT7-12
rep("so **80% power at a true median of about 0.25** at the unadjusted 0.05 (an unadjusted lower bound; at the first Holm threshold 0.017 about 0.25 by the same arithmetic",
    "so **80% power at a true median of about 0.25** at the unadjusted 0.05 (at the first Holm threshold 0.017 about 0.27 by the same arithmetic", 'RT7-12')

s = s.rstrip('\n') + '''

## Appendix Q5: stage-9 round-5 dispositions (GLM-5.3 + Sonnet red team of v10, `REDTEAM_7.md`; verdict on v10: 0 fatal, 2 major, 10 minor, rubric 0.960)

| id | severity | disposition | where |
|---|---|---|---|
| RT7-01 | major | applied: Holm runs over the m testable rules; untestable rules print no p; m printed beside P24 | §7.6 |
| RT7-02 | major | applied: one procedure for reach (enumeration at the realised counts, §7.9 pass-rates) and MDE (the 4,000-draw simulation with σ̂_b), named identically in the §0 gloss, T8, §7.7 and §7.9; short sentence 3 names the σ̂_b source | §0, §5.11, §7.7, §7.9 |
| RT7-03 | minor | applied: slot labels corrected; S0.8 says per sentence | §5.11, §8.1 |
| RT7-04 | minor | applied: 804 = 512 + 292 | §0 |
| RT7-05 | minor | applied: reach_pct's conditions match origin_reachable | §0 |
| RT7-06 | minor | applied: word count restated | Appendices S, I |
| RT7-07 | minor | applied: "altering none except P24's label" | §7.6 |
| RT7-08 | minor | applied: outcome when the α floor binds or power fails | §5.6 |
| RT7-09 | minor | applied: FD-06 price marked historical | Appendix F |
| RT7-10 | minor | applied: v7–v11 | §0.T |
| RT7-11 | minor | applied: proxy-estimated f in Appendix I.4 | Appendix I |
| RT7-12 | minor | applied: distinct unadjusted (0.25) and Holm (0.27) MDEs | §7.7 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
