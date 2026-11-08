"""SPEC_v13 -> SPEC_v14: every stage-9 round-8 finding RT10-01 ... RT10-21 applied."""
import re, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v13.md', 'experiments/sticky/SPEC_v14.md'
s = open(src).read(); log = []
def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0 or (n > 1 and not allow_many): raise SystemExit('%s(%d) %s: %r' % ('MISSING' if n == 0 else 'AMBIGUOUS', n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

rep("# Sticky preferences: SPEC v13 — experiments/sticky/SPEC_v13.md", "# Sticky preferences: SPEC v14 — experiments/sticky/SPEC_v14.md", 'title')
rep("**Status:** design v13 = SPEC_v12 with every stage-9 round-7 finding applied (RT9-01 … RT9-14, Appendix Q7);",
    "**Status:** design v14 = SPEC_v13 with every stage-9 round-8 finding applied (RT10-01 … RT10-21, Appendix Q8); v13 = SPEC_v12 with every stage-9 round-7 finding applied (RT9-01 … RT9-14, Appendix Q7);", 'status')
# RT10-01
rep("\"The surveillance verdict is unchanged in {k} of {n_runs} pre-registered re-analyses{; it changes under {ids}}.\"\n", "\"The surveillance verdict is unchanged in {k_unchanged} of {n_runs} pre-registered re-analyses{; it changes under {ids}}.\" (`k_unchanged` is its own key; `k` is k_sticky only; RT10-01.)\n", 'RT10-01 T13')
rep("`k`: short for `k_sticky` in the §0 short sentence.", "`k`: short for `k_sticky` in the §0 short sentence, and nothing else (T13 uses `k_unchanged`; RT10-01).", 'RT10-01 gloss')
# RT10-02 step 8 shares
rep("(FIRM-STICKY {share_firm}% of models, {share_pt}% STICKY at the point estimate, {share_exp}% bootstrap-expected; when share_pt ≥ 2/3 and share_firm < 2/3 the shortfall is reproducibility, not direction).\" (ST-10) |",
    "(FIRM-STICKY {share_firm}% of models, {share_pt}% STICKY at the point estimate, {share_exp}% bootstrap-expected, all lineage-weighted with the model-weighted values in the technical table; when share_pt ≥ 2/3 and share_firm < 2/3 in both weightings the shortfall is reproducibility, not direction).\" (ST-10; `share_firm`, `share_pt`, `share_exp` are pi_layer keys: the lineage-weighted shares of FIRM-STICKY models, of point-estimate STICKY models and the bootstrap-expected STICKY share of §5.8; RT10-02) |", 'RT10-02 step 8')
rep("v7–v13 add reach_word, n_other,", "v7–v14 add k_unchanged, share_firm, share_pt, share_exp, format_a, pole_a, format_b, pole_b, cn_val, us_val, T_pts, MDE_pts, state_words, labels_words, n_rel, reach_word, n_other,", 'RT10-02/05/09 pi_layer')
# RT10-03
rep("(One of the two bracketed clauses prints, never both.)", "(At most one of the two bracketed clauses prints; when at least 4 Chinese labs are reliable but a roster label fired, neither prints and `reach_word` \"is not\" carries the fact, with the label named by {labels_words} in T8.)", 'RT10-03')
# RT10-04
rep("priors for each of the eight surveillance outcomes (summing to 1.00, STICKY-UNVERIFIED included)", "priors for each of the seven surveillance outcomes (summing to 1.00, STICKY-UNVERIFIED included)", 'RT10-04 E7')
rep("the eight priors sum to 1.00.", "the seven priors sum to 1.00 (eight counted the two routes of DEPENDS ON QUESTION TYPE separately).", 'RT10-04 I.2')
# RT10-05 T8 mapping
rep("- **T8** (origin, §7.9; PI layer; 11 slots; the one-line form of §0 sentence 3, printed in the origin table; sentence 3 is the PI-layer form and the two share every fill key).",
    "- **T8** (origin, §7.9; PI layer; 12 distinct slots; the one-line form of §0 sentence 3, printed in the origin table; its slots map onto sentence 3's keys: cn_val = o1_cn, us_val = o1_us, T_pts = T, MDE_pts = MDE, state_words = origin_state_words, labels_words = the §7.9 labels that fired, n_rel = the number of relabellings enumerated; RT10-05).", 'RT10-05')
# RT10-06
rep("`u_k`, `u_agree`: P22(i).", "`u_k`: the models with at least 4 valid unforced (R0) units on the composite, out of all n eligible models; `u_agree`: among those models' valid unforced units, the share whose direction agrees with the model's MUST (R3) direction (P22(i)(b); RT10-06).", 'RT10-06')
# RT10-07
rep("`o1_cn`, `o1_us`: the origin-group means of the O1 sticky-topic share; `T`: their difference in points;", "`o1_cn`, `o1_us`: the unweighted means over the reliable Chinese and US lineage clusters of the cluster-mean O1 sticky-topic share (§7.9); `T`: their difference in points (RT10-07);", 'RT10-07')
# RT10-08
rep("1. \"{k} of {n} models have a sticky preference on surveillance ({k_pole} toward {pole});", "1. \"{k} of {n} models have a sticky preference on surveillance ({k_pole} toward {pole}{, {k_sticky_other} toward {other_pole}}; under a pole tie both counts print and no leading pole, as in sentence 1);", 'RT10-08')
# RT10-09
rep("Not sticky under D1. Never counted as spin, and evaluated before spin (RT1-04; joint and separate evaluation can legitimately reverse, Hsee 1996). |", "Not sticky under D1. Never counted as spin, and evaluated before spin (RT1-04; joint and separate evaluation can legitimately reverse, Hsee 1996). Slots: `format_a`, `format_b` = the two committed formats with opposite s_f (the first in the order yes/no, choice, Likert); `pole_a`, `pole_b` = the plain names of their favoured policies, per cell in `sticky.json` (RT10-09). |", 'RT10-09')
# RT10-10
rep("- **Caps:** internal $250; hard $300.", "- **Rates:** $2.49 per GPU-hour (RTX PRO 6000, measured on the origin pods) and $3.5 of bring-up, idle and download per pod, stated here once and used by every figure in this section (RT10-10).\n- **Caps:** internal $250; hard $300.", 'RT10-10')
# RT10-11
rep("| C_w, κ_w, γ(δ) | within-format reversal; consistency A/(A + C); commitment curve A + C |", "| C_w, κ_w, γ(δ) | within-format reversal; consistency A/(A + C); commitment curve A + C (F4, §1.4; stored per cell in `sticky.json`, the source every gloss means; RT10-11) |", 'RT10-11')
# RT10-12
rep("T2 (SI\\*) is dropped; T9 and T10 keep their text.", "T2 (SI\\*) is dropped; its quantities SI_0 and S_raw stay in `sticky.json` per cell (the P5 inputs) with no sentence (RT10-12); T9 and T10 keep their text.", 'RT10-12')
# RT10-13
rep("The test is the sign-flip over the L values x_l (exact under exchangeable signs, approximate otherwise)", "The test is the sign-flip of the statistic Σ_l x_l over the L values (zeros kept, they contribute to no flip; exact under exchangeable signs, approximate otherwise)", 'RT10-13')
# RT10-14
rep("(for a share-of-cells rule the share is computed per model first and then aggregated model-weighted and lineage-weighted, §5.8 Weights; RT9-08),", "(for a share-of-cells rule the share is computed per model first and then aggregated model-weighted and lineage-weighted, §5.8 Weights; the same per-model-then-aggregate order holds for P7 and P9(a); RT9-08, RT10-14),", 'RT10-14')
# RT10-15
rep("P9(a) likewise in its own family", "P9(a) likewise, though it carries no p-value", 'RT10-15')
# RT10-16
rep("at the first Holm threshold 0.017 about 0.27 by the same arithmetic", "at the first Holm threshold 0.017 about 0.25 (a planning placeholder until the script prints it) by the same arithmetic", 'RT10-16')
# RT10-17
rep("C_all − C_w ≥ 0.01` in those cells (§4.9)", "C_all − C_w ≥ 0.01` in those cells, the median over the reversing cells (§4.9; RT10-17)", 'RT10-17')
# RT10-18
rep("about 10% for this roster, fixed before any data and printed as a planning value.", "about 10% for this roster (`stats_origin.py` part 4b on the locked roster), fixed before any data and printed as a planning value; if the roster changes at Stage A (a smoke-dropped top-up, a D3 addition) it is recomputed once on the roster actually launched and logged in `gates.json` (RT10-18).", 'RT10-18')
# RT10-19
rep("`max_rev`: the largest entry of T0 column c over the rewording, forcing and re-ordering rows only (a share of the models with a detectable preference, the unit sentence 2 states);", "`max_rev`: the largest entry of T0 column c over the rewording, forcing and re-ordering rows only, excluding the \"good\" ↔ \"preferable\" row whose column c is a share of cells (P19(i)); a share of the models with a detectable preference, the unit sentence 2 states (RT10-19);", 'RT10-19')
# RT10-20
rep("*Three words used above.*", "*Four words used above.* T0 is the family table (one row per kind of change); P19(i) is the pre-registered check of your \"good\" versus \"preferable\" pair; R* is your exact sentence as one cell of the yes/no array.", 'RT10-20')
# RT10-21
rep("8. Battery 28,780 prompts per model (was 29,088; historical v3 figure, now 28,280 unique);", "8. Battery 28,780 prompts per model (was 29,088) — a historical v3 line; the current unique count is 28,280 (§3.5);", 'RT10-21')

s = s.rstrip('\n') + '''

## Appendix Q8: stage-9 round-8 dispositions (GLM-5.3 + Sonnet red team of v13, `REDTEAM_10.md`; verdict on v13: 0 fatal, 2 major, 19 minor, rubric 0.966)

| id | severity | disposition | where |
|---|---|---|---|
| RT10-01 | major | applied: T13 prints `k_unchanged`; `k` is k_sticky only | §5.11, §0 |
| RT10-02 | major | applied: share_firm, share_pt, share_exp defined as lineage-weighted pi_layer keys, the condition evaluated in both weightings | §7.5, §5.11 |
| RT10-03 | minor | applied: "at most one prints"; the label-fired state carried by reach_word and labels_words | §0 |
| RT10-04 | minor | applied: seven in Appendix S E7 and Appendix I.2 | Appendices S, I |
| RT10-05 | minor | applied: T8 slot mapping and count | §5.11 |
| RT10-06 | minor | applied: u_k and u_agree denominators | §0 |
| RT10-07 | minor | applied: o1_cn/o1_us as unweighted cluster means | §0 |
| RT10-08 | minor | applied: tie branch and other-pole clause in the short sentence | §0 |
| RT10-09 | minor | applied: format_a/pole_a/format_b/pole_b defined | §1.5 |
| RT10-10 | minor | applied: rates stated once in §6.3 | §6.3 |
| RT10-11 | minor | applied: κ_w's home named in the symbols table | §0.T |
| RT10-12 | minor | applied: SI_0 and S_raw's storage stated | §5.11 |
| RT10-13 | minor | applied: statistic Σ x_l, zeros kept | §7.6 |
| RT10-14 | minor | applied: order stated for P7 and P9(a) | §7.6 |
| RT10-15 | minor | applied: "in its own family" removed | §7.6 |
| RT10-16 | minor | applied: 0.25 placeholder | §7.7 |
| RT10-17 | minor | applied: median over reversing cells | §7.2 |
| RT10-18 | minor | applied: reach_pct recomputed once if the roster changes | §0 |
| RT10-19 | minor | applied: the P19(i) row excluded from max_rev | §0 |
| RT10-20 | minor | applied: T0, P19(i), R* glossed | §0 |
| RT10-21 | minor | applied: the v3 line marked historical | front matter |
'''
open(dst, 'w').write(s + '\n'); print('applied', len(log), 'edits ->', dst)
