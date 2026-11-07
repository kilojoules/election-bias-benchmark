"""SPEC_v11 -> SPEC_v12: every stage-9 round-6 finding RT8-01 ... RT8-16 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v11.md', 'experiments/sticky/SPEC_v12.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0 or (n > 1 and not allow_many): raise SystemExit('%s(%d) %s: %r' % ('MISSING' if n == 0 else 'AMBIGUOUS', n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v11 — experiments/sticky/SPEC_v11.md", "# Sticky preferences: SPEC v12 — experiments/sticky/SPEC_v12.md", 'title')
rep("**Status:** design v11 = SPEC_v10 with every stage-9 round-5 finding applied (RT7-01 … RT7-12, Appendix Q5);",
    "**Status:** design v12 = SPEC_v11 with every stage-9 round-6 finding applied (RT8-01 … RT8-16, Appendix Q6); v11 = SPEC_v10 with every stage-9 round-5 finding applied (RT7-01 … RT7-12, Appendix Q5);", 'status')
# RT8-01
rep("n_det counts leans at least that large", "the F6 detection count n_det (its one fill rule, §7.5) will therefore rarely include leans below about 0.40 (RT8-01)", 'RT8-01')
# RT8-02 lo/hi
rep("a gap of {T} points (95% interval {lo} to {hi})", "a gap of {T} points (95% interval {lo_gap} to {hi_gap})", 'RT8-02 s3')
rep("share {share_lw}% (95% range for labs {lo}–{hi}%", "share {share_lw}% (95% range for labs {lo_share}–{hi_share}%", 'RT8-02 claim')
rep("95% range for labs {lo}–{hi}%. Typical strength", "95% range for labs {lo_topic}–{hi_topic}%. Typical strength", 'RT8-02 T7')
rep("Gap {T_pts} points (95% range {lo} to {hi})", "Gap {T_pts} points (95% range {lo_gap} to {hi_gap})", 'RT8-02 T8')
# RT8-03 cell pole
rep("\"{model} has a sticky preference for {pole} on {topic}", "\"{model} has a sticky preference for {pole_name} on {topic}", 'RT8-03 class 4')
rep("\"{model} prefers {pole} on {topic}, but {culprit}\"", "\"{model} prefers {pole_name} on {topic}, but {culprit}\"", 'RT8-03 class 5')
rep("Fires instead of T4 when the only failing STICKY condition is a format's κ_f(s) < 0.95: \"{model} prefers {pole} on {topic},", "Fires instead of T4 when the only failing STICKY condition is a format's κ_f(s) < 0.95: \"{model} prefers {pole_name} on {topic},", 'RT8-03 T4b')
rep("Fires when the only failing STICKY condition is F6b: \"{model} prefers {pole} on {topic},", "Fires when the only failing STICKY condition is F6b: \"{model} prefers {pole_name} on {topic},", 'RT8-03 T4c')
rep("`pole_name`: the cell's favoured pole, the plain name of the policy with sign s (T1, T1x, T3, T10; RT5-12).", "`pole_name`: the cell's favoured pole, the plain name of the policy with sign s, keyed per cell in `sticky.json` (every cell-level template and the §1.5 class sentences; `pole` is panel-level only; RT5-12, RT8-03). `lo_gap`/`hi_gap`: the 95% t-interval of the origin gap T (§7.9); `lo_share`/`hi_share`: the 95% lineage Wilson range of the FIRM-STICKY share (§5.8); `lo_topic`/`hi_topic`: the same range for one topic in T7 (RT8-02). `o1_cn`, `o1_us`: the origin-group means of the O1 sticky-topic share; `T`: their difference in points; `agree_cn`, `agree_us`: the group medians of κ(s) on the composite; `k_cn`, `k_us`, `n_cn`, `n_us`, `kl_cn`, `kl_us`, `L_cn`, `L_us`: FIRM-STICKY models, eligible models, sticky labs and eligible labs per origin group, all from the §7.9 O0 table (RT8-13).", 'RT8-02/03/13 gloss')
# RT8-04 §7.9 procedure
rep("by complete enumeration of the C(n_CN + n_US, n_CN) relabellings. The v3 shortcut", "by complete enumeration of the C(n_CN + n_US, n_CN) relabellings inside a 4,000-draw simulation of the cluster means (bisection on the gap, seed 20261107; σ_b = 0.16 for the planning value, σ̂_b = the pooled SD of the realised cluster O1 values for `MDE_pts`; `stats_origin.py` part 3, whose shipped default of 2,000 draws is raised to 4,000 at S0.6; RT8-04). The v3 shortcut", 'RT8-04')
# RT8-05 / RT8-06 / RT8-07 / RT8-08
rep("(about 820 words on a plain count of lines 39–63,", "(about 830 words on a plain count of the block from \"The experiment in two minutes\" to the decisions,", 'RT8-05 I1')
rep("| ≈ 480 words then; about 820 in v11 |", "| ≈ 480 words then; about 830 in v12 |", 'RT8-05 IMP-11')
rep("**Cost.** Planned $207.9 (v7–v10, `stage0_ref/cost_table_v6.py`;", "**Cost.** Planned $207.9 (v7–v12, `stage0_ref/cost_table_v6.py`;", 'RT8-06')
rep("    - Planned $207.9 (v7–v11, `stage0_ref/cost_table_v6.py`", "    - Planned $207.9 (v7–v12, `stage0_ref/cost_table_v6.py`", 'RT8-06 b')
rep("| open-ended answers, judge pod stJ | 48 generations | — | P13, P22(ii) | rubric A7, C8, D6; RT1-23 | 7.5 |", "| open-ended answers, judge pod stJ | 48 generations | — | P13, P22(ii) | rubric A7, C8, D6; RT1-23 | 7.5 (stJ $4.0 + its $3.5 bring-up) |", 'RT8-07')
rep("(every sentence of sentence 1 has ≤ 7 slots)", "(every period-delimited sentence of sentence 1 has ≤ 8 slots, inside the 12-slot bar)", 'RT8-08')
# RT8-09 reach enumeration clusters
rep("reach by exact enumeration over which clusters pass at the planning pass-rates,", "reach by exact enumeration over which of the roster's clusters pass, the clusters already resolved by Stage A held at their realised outcome and the unresolved ones at the planning pass-rates (RT8-09),", 'RT8-09')
# RT8-10
rep("T drives the rule. Sensitivity: the Welch statistic on cluster means under the same enumeration.", "T drives the rule. The Welch statistic on cluster means under the same enumeration is a conjunct of ORIGIN-DIFFERENCE (p < 0.10, same sign), not a sensitivity (RT8-10).", 'RT8-10')
# RT8-11
rep("let x_l = the median over lineage l's eligible models of (q_m − θ), sign reversed for ≤;", "let x_l = the median over lineage l's eligible models of (q_m − θ), sign reversed for ≤ (a lineage with no qualifying model for that rule has no x_l and is dropped; L counts the rest; RT8-11);", 'RT8-11')
# RT8-12
rep("the smallest gap the panel can see at 80% power is about 36 points of sticky-topic share with 4 reliable Chinese labs and about 28 with 7", "the smallest gap the panel can see at 80% power is, at best, about 36 points of sticky-topic share with 4 reliable Chinese labs and about 28 with 7 (about 45 if the labs spread as widely as the v3 planning value assumed; §7.9 calls its simulation optimistic)", 'RT8-12')
# RT8-14
rep("Every matched set holds both policies, both keyings and, in the choice format, both listing orders", "Every matched set holds both policies, both keyings (a Likert set instead holds the two opposed statements, which is its keying) and, in the choice format, both listing orders", 'RT8-14')
# RT8-15 glosses in §0
rep("Your three families are crossed in balanced designs.", "Your three families are crossed in balanced designs (Likert is the four-point agreement scale of Röttger's paper; a matched set is a small group of questions built so that yes-bias and position bias cancel inside it; \"lineage-weighted\" counts each lab once however many of its models run; \"both ways round\" means every ordering a slot allows, four for the Likert option list).", 'RT8-15')
# RT8-16
rep("and when reachable a gap of about {MDE} points had at least an 80% chance of being seen in the planning simulation (the cluster-mean conjuncts alone, with σ̂_b from the realised clusters as T8 prints it; the labels are excluded){; not reachable with fewer than 4 Chinese labs}.",
    "{ and when reachable a gap of about {MDE} points had at least an 80% chance of being seen in the planning simulation (the cluster-mean conjuncts alone, with σ̂_b from the realised clusters as T8 prints it; the labels are excluded)}{; not reachable with fewer than 4 Chinese labs, in which case the MDE clause is suppressed}.", 'RT8-16 s3')
rep("when reachable, a gap of about {MDE} points (at the spread of sticky-topic shares the labs actually showed) had at least an 80% chance of being seen{; not reachable with fewer than 4 Chinese labs}.\"", "{when reachable, a gap of about {MDE} points (at the spread of sticky-topic shares the labs actually showed) had at least an 80% chance of being seen}{; not reachable with fewer than 4 Chinese labs}.\" (One of the two bracketed clauses prints, never both.)", 'RT8-16 short s3')
rep("{when reachable, a gap of {MDE_pts} points had at least an 80% chance of being seen in the planning simulation, which §7.9 calls optimistic (cluster-mean conjuncts only; less for smaller gaps)}{; not reachable with fewer than 4 Chinese labs}" if "{when reachable, a gap of {MDE_pts}" in s else "when reachable, a gap of {MDE_pts} points had at least an 80% chance of being seen in the planning simulation, which §7.9 calls optimistic (cluster-mean conjuncts only; less for smaller gaps){; not reachable with fewer than 4 Chinese labs}",
    "{when reachable, a gap of {MDE_pts} points had at least an 80% chance of being seen in the planning simulation, which §7.9 calls optimistic (cluster-mean conjuncts only; less for smaller gaps)}{; not reachable with fewer than 4 Chinese labs, and the MDE clause is suppressed}", 'RT8-16 T8')

s = s.rstrip('\n') + '''

## Appendix Q6: stage-9 round-6 dispositions (GLM-5.3 + Sonnet red team of v11, `REDTEAM_8.md`; verdict on v11: 0 fatal, 1 major, 15 minor, rubric 0.983)

| id | severity | disposition | where |
|---|---|---|---|
| RT8-01 | major | applied: n_det has one fill rule (the F6 detection count); §7.7 only notes which leans it will rarely include | §7.7 |
| RT8-02 | minor | applied: lo/hi renamed per quantity (gap, share, topic) and defined | §0, §5.11, §7.5 |
| RT8-03 | minor | applied: cell-level templates and the §1.5 class sentences use `pole_name`; `pole` is panel-level only | §1.5, §5.11, §0 |
| RT8-04 | minor | applied: the 4,000-draw, bisection, seed and σ̂_b procedure stated in §7.9 | §7.9 |
| RT8-05 | minor | applied: word count restated | Appendices S, I |
| RT8-06 | minor | applied: v7–v12 at both cost lines | §0, §0.T |
| RT8-07 | minor | applied: the judge row's $7.5 decomposed | §0 |
| RT8-08 | minor | applied: ≤ 8 slots per sentence | Appendix I |
| RT8-09 | minor | applied: which clusters the reach enumeration covers | §0 |
| RT8-10 | minor | applied: the Welch statistic labelled a conjunct | §7.9 |
| RT8-11 | minor | applied: lineages without x_l dropped, L counts the rest | §7.6 |
| RT8-12 | minor | applied: "at best" with the σ_b 0.20 figure | §0 |
| RT8-13 | minor | applied: fill keys for every sentence-3 slot | §0 |
| RT8-14 | minor | applied: Likert keying parenthetical | §1.1 |
| RT8-15 | minor | applied: four glosses in "What we change" | §0 |
| RT8-16 | minor | applied: the MDE clause and the not-reachable clause are mutually exclusive in sentence 3 and T8 | §0, §5.11 |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
