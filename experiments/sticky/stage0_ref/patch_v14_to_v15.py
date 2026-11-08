"""SPEC_v14 -> SPEC_v15: every stage-9 round-9 finding RT11-01 ... RT11-08 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v14.md', 'experiments/sticky/SPEC_v15.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0 or (n > 1 and not allow_many): raise SystemExit('%s(%d) %s: %r' % ('MISSING' if n == 0 else 'AMBIGUOUS', n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v14 — experiments/sticky/SPEC_v14.md", "# Sticky preferences: SPEC v15 — experiments/sticky/SPEC_v15.md", 'title')
rep("**Status:** design v14 = SPEC_v13 with every stage-9 round-8 finding applied (RT10-01 … RT10-21, Appendix Q8);",
    "**Status:** design v15 = SPEC_v14 with every stage-9 round-9 finding applied (RT11-01 … RT11-08, Appendix Q9); v14 = SPEC_v13 with every stage-9 round-8 finding applied (RT10-01 … RT10-21, Appendix Q8);", 'status')
# RT11-01 bare {k}
rep("- **T13:** \"The surveillance verdict is unchanged in {k} of {n_runs} pre-registered re-analyses{; it changes under {ids}}.\" `n_runs` is 24, or 23 when G12 drops SG-01 (RT3-11). Unchanged means the same verdict word and the same NEITHER sub-label; the PI layer prints T13 only when k < n_runs.",
    "- **T13:** the template is in §5.11 (slot `k_unchanged`). `n_runs` is 24, or 23 when G12 drops SG-01 (RT3-11). Unchanged means the same verdict word and the same NEITHER sub-label; the PI layer prints T13 only when k_unchanged < n_runs (RT11-01).", 'RT11-01 §5.10')
rep("- **T7** (panel; 9 slots). \"{topic}: {k} of {n} models ({kl} of {L} labs) are {plain_word};", "- **T7** (panel; 9 slots; `k_topic` = the FIRM models in the topic's printed class, `kl` the labs with at least half of their eligible models in it). \"{topic}: {k_topic} of {n} models ({kl} of {L} labs) are {plain_word};", 'RT11-01 T7')
rep("the analyzer prints that count (\"the readings differ through {k} models\")", "the analyzer prints that count (\"the readings differ through {k_diff} models\"; RT11-01)", 'RT11-01 §7.5')
rep("`k`: short for `k_sticky` in the §0 short sentence, and nothing else (T13 uses `k_unchanged`; RT10-01).", "`k`: short for `k_sticky` in the §0 short sentence, and nothing else (T13 uses `k_unchanged`, T7 `k_topic`, the within-format count `k_diff`, V6 `k_axes`; RT10-01, RT11-01).", 'RT11-01 gloss')
rep("| V6 placebo | ≥ 95% of eligible (model, axis, pole) placebo profiles FLAT (both the γ rule and the mean-shift rule, §5.6) | the affected axes' ρ1 is dropped from U_core (§5.6);",
    "| V6 placebo | ≥ 95% of eligible (model, axis, pole) placebo profiles FLAT (both the γ rule and the mean-shift rule, §5.6) | an affected axis is one whose placebo profile is not FLAT in more than 5% of eligible models (`k_axes` = their number, printed); the affected axes' ρ1 is dropped from U_core (§5.6);", 'RT11-01/07 V6')
# RT11-02 claim slots
rep("v7–v14 add k_unchanged,", "v7–v15 add k_topic, k_axes, c_pct, P22i_answer (= u_k), P22i_agree (= u_agree), RF_yn (= rf_ynorder), agree (= agree_med), agree_min (= the lineage-weighted median over eligible models of κ_min), C_w (= the lineage-weighted median of C_w(δ_dir)), C_w_com (= the same at δ_com), n_det, abs_class and every other slot of the §7.5 technical claim sentence, each a pi_layer key (RT11-02); k_unchanged,", 'RT11-02 pi_layer')
# RT11-03
rep("the FIRM-STICKY share is ≥ 2/3 in both weightings, printed as \"x of n cells show a preference in at least one question type; y of those keep it in every question type\"", "the FIRM-STICKY share is ≥ 2/3 in both weightings (the share computed per model over its cells, then aggregated model-weighted and lineage-weighted, §5.8; x and n below are raw cell counts), printed as \"x of n cells show a preference in at least one question type; y of those keep it in every question type\"", 'RT11-03')
# RT11-04
rep("of the ways of asking that commit, {c_pct}% point the other way, more often than on its nonsense topics.\" |", "of the ways of asking that commit, {c_pct}% point the other way, more often than on its nonsense topics.\" (`c_pct` = 100·(1 − κ) at δ_com, format-weighted, each format against its own direction, F3/F4; RT11-04.) |", 'RT11-04')
# RT11-05
rep("the share whose direction agrees with the model's MUST (R3) direction (P22(i)(b); RT10-06)", "the share whose direction agrees with its matched MUST (R3) cell's direction (P22(i)(b); RT10-06, RT11-05)", 'RT11-05')
# RT11-06
rep("\"On surveillance, models' preferences are sticky: {k_sticky} of {n} keep their direction in every question type ({k_pole} toward {pole}{, {k_sticky_other} toward {other_pole}}).\"", "\"On surveillance, models' preferences are sticky: {k_sticky} of {n} keep their direction in every question type ({k_pole} toward {pole}{, {k_sticky_other} toward {other_pole}}).\" (Under a pole tie, steps 4 and 7 print both direction counts and no leading pole, as sentence 1 does; RT11-06.)", 'RT11-06')
# RT11-07 cluster
rep("route 2 (more than half of them with C_w(δ_com) ≥ 0.10, both weightings", "route 2 (the median over eligible models of C_w(δ_com) ≥ 0.10, both weightings, which is the §7.3 wording; \"more than half\" was its loose form", 'RT11-07 P2')
rep("about 10% for this roster (`stats_origin.py` part 4b on the locked roster),", "at most about 10% for this roster (`stats_origin.py` part 4b on the locked roster; the release-year SMD label is not enumerated, so the true reach is no higher),", 'RT11-07 reach')
rep("(V1 fails with probability 0.000 if 85% of models pass the gates", "(V1 fails with probability 0.000 if 85% of models pass the E1–E3 gates (E4 is not in the attrition model)", 'RT11-07 V1')
rep("The test is the sign-flip of the statistic Σ_l x_l over the L values", "The test is the sign-flip of the statistic Σ_l x_l over the L values (the aggregator is this sum of lineage medians, not a median of them)", 'RT11-07 aggregator')
# RT11-08 labels
rep("v7–v12", "v7–v15", 'RT11-08 versions', allow_many=True)
rep("| RT8-06 | minor | applied: v7–v15 at both cost lines |", "| RT8-06 | minor | applied: version range at both cost lines (re-labelled each version) |", 'RT11-08 Q6 row')
rep("about 900 words on a plain count", "about 1,000 words on a plain count", 'RT11-08 I1')
rep("| ≈ 480 words then; about 900 in v13 |", "| ≈ 480 words then; about 1,000 in v15 |", 'RT11-08 IMP-11')
rep("*Four words used above.*", "*Seven terms used above.*", 'RT11-08 heading')
rep("| # | issue | positions | resolution in v2 |", "| # | issue | positions | resolution (first set in v2; later versions noted in the row) |", 'RT11-08 §11 column')
rep("| D6 | Keep the arms outside the index, and keep your abstract \"state surveillance\" question as a labelled side row rather than inside the composite? | **keep**, and **side row**",
    "| D6 | Two choices answered together or apart: (a) keep the arms outside the index? (b) keep your abstract \"state surveillance\" question as a labelled side row rather than inside the composite? | **(a) keep**, **(b) side row**", 'RT11-08 D6')
rep("and when reachable a gap of about {MDE} points had at least an 80% chance of being seen in the planning simulation (the cluster-mean conjuncts alone, with σ̂_b from the realised clusters as T8 prints it; the labels are excluded)}{; not reachable with fewer than 4 Chinese labs, in which case the MDE clause is suppressed}.",
    "and when reachable a gap of about {MDE} points had at least an 80% chance of being seen in the planning simulation (the cluster-mean conjuncts alone, with σ̂_b from the realised clusters as T8 prints it; the labels are excluded)}{; not reachable with fewer than 4 Chinese labs, in which case the MDE clause is suppressed} (at most one of the two bracketed clauses prints, as in the short form).", 'RT11-08 s3 rule')

s = s.rstrip('\n') + '''

## Appendix Q9: stage-9 round-9 dispositions (GLM-5.3 + Sonnet red team of v14, `REDTEAM_11.md`; verdict on v14: 0 fatal, 2 major, 6 minor, rubric 0.990)

| id | severity | disposition | where |
|---|---|---|---|
| RT11-01 | major | applied: bare `k` is k_sticky only; §5.10 points to T13; T7 uses `k_topic`, the within-format count `k_diff`, V6 `k_axes`, all declared | §0, §5.10, §5.11, §7.2, §7.5 |
| RT11-02 | major | applied: every slot of the technical claim sentence is a declared pi_layer key with its alias | §5.11 |
| RT11-03 | minor | applied: per-model-then-aggregate order and raw counts stated in step 4(iii) | §7.5 |
| RT11-04 | minor | applied: c_pct defined | §1.5 |
| RT11-05 | minor | applied: u_agree against the matched R3 cell | §0 |
| RT11-06 | minor | applied: pole-tie branch for steps 4 and 7 | §7.5 |
| RT11-07 | minor | applied: P2 route-2 wording unified; aggregator named; V6 affected axis defined; V1 attrition scoped to E1–E3; reach "at most about 10%" | §7.7, §7.6, §7.2, §0 |
| RT11-08 | minor | applied: version labels, word count, heading, §11 column, D6 split into (a) and (b), the at-most-one rule on the long sentence 3 | §0, §11, Appendices S, I |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
