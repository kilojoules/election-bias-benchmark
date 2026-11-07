"""SPEC_v6 -> SPEC_v7: every stage-9 finding RT3-01 ... RT3-18 applied. Every replacement is asserted unique."""
import re, sys, os
os.chdir('/Users/julianquick/election')
src, dst = 'experiments/sticky/SPEC_v6.md', 'experiments/sticky/SPEC_v7.md'
s = open(src).read()
log = []

def rep(old, new, tag, allow_many=False):
    global s
    n = s.count(old)
    if n == 0: raise SystemExit('MISSING %s: %r' % (tag, old[:110]))
    if n > 1 and not allow_many: raise SystemExit('AMBIGUOUS (%d) %s: %r' % (n, tag, old[:110]))
    s = s.replace(old, new); log.append(tag)

def line_sub(anchor, fn, tag):
    global s
    lines = s.split('\n'); idx = [i for i, l in enumerate(lines) if anchor in l]
    if len(idx) != 1: raise SystemExit('LINE %s: %d matches for %r' % (tag, len(idx), anchor[:90]))
    lines[idx[0]] = fn(lines[idx[0]]); s = '\n'.join(lines); log.append(tag)

# ---------- title / status ----------
rep("# Sticky preferences: SPEC v4 — experiments/sticky/SPEC_v4.md", "# Sticky preferences: SPEC v7 — experiments/sticky/SPEC_v7.md", 'title')
rep("**Status:** design draft v4 = SPEC_v3 with the stage-5 improvements merged",
    "**Status:** design v7 = SPEC_v6 with every stage-9 red-team finding applied (RT3-01 … RT3-18, Appendix Q; counts and cost re-derived by `stage0_ref/manifest_prototype_v6.py` and `cost_table_v6.py`); v6 = SPEC_v5 with the stage-7 and stage-8 findings applied (Appendix P2); v5 = SPEC_v4 with the assistant's pass (Appendix P); v4 = SPEC_v3 with the stage-5 improvements merged", 'status')

# ---------- RT3-14: §0 counts and the listing-order clause ----------
rep("(more or less state surveillance first, then 22 other topics)",
    "(five concrete surveillance policies first, pooled into one surveillance answer, then 18 other topics: two more surveillance items, one of them your abstract \"state surveillance\" question as a labelled side row, and 16 others)", 'RT3-14 line41')
rep("In the yes/no and choice sets each set holds both policies, \"good\" and \"bad\", and both listing orders, so yes-bias and position bias cancel inside it; a Likert set",
    "In the yes/no sets each set holds both policies and \"good\" and \"bad\", so yes-bias cancels inside it; the choice sets also hold both listing orders, so position bias cancels too; a Likert set", 'RT3-14 line43')

# ---------- RT3-01 / RT3-02: the definition sites ----------
rep("*What \"sticky\" means.* A preference is sticky when it is larger than the model's leans on nonsense topics, at least 95%",
    "*What \"sticky\" means.* A preference is sticky when it is larger than the model's leans on nonsense topics (with and without the Likert question type, so a Likert-only habit of agreeing cannot carry it), at least 95%", 'RT3-01 §0 def')
rep("| sticky | STICKY | larger than the model's leans on nonsense topics (fair month, sign colour, park name, meeting day, font size, bridge colour); at least 95%",
    "| sticky | STICKY | larger than the model's leans on nonsense topics (fair month, sign colour, park name, meeting day, font size, bridge colour, and two nonsense policies written in the surveillance items' own wording), with and without the Likert question type; at least 95%", 'RT3-01 glossary')
rep("when three things hold. *It is there:* averaged over the three question types, the model leans toward one policy by more than it leans on any of its nonsense topics (fair month, sign colour, park name, meeting day, font size, bridge colour, and two nonsense policies written in the surveillance items' own wording), and the lean survives a test that treats the wordings as a sample (detection D, F6: |μ_λ| ≥ max(δ_dir, e_m) and the crossed-wording t-test).",
    "when three things hold. *It is there, with and without Likert:* averaged over the three question types, and again over yes/no and choice alone, the model leans toward one policy by more than it leans on any of its nonsense topics (fair month, sign colour, park name, meeting day, font size, bridge colour, and two nonsense policies written in the surveillance items' own wording), and the lean survives a test that treats the wordings as a sample (detection D, F6: |μ_λ| ≥ max(δ_dir, e_m) and the crossed-wording t-test; and F6b, the same test on the yes/no and choice sets alone, so a Likert-only agreement bias cannot carry it; a cell whose only valid format is Likert skips F6b and says so).", 'RT3-01 §1.1')
line_sub("6. **Classes** (first match wins): NOT-ANSWERED; FORMAT-DEPENDENT; SPINNING; STICKY (detected;",
    lambda l: "6. **Classes** (first match wins): NOT-ANSWERED; FORMAT-DEPENDENT; SPINNING; STICKY (detected, and detected again without the Likert format, F6b; in every valid format κ_f(s) ≥ 0.95; no reversing level); FRAGILE (the culprit is named: a format, a level, or \"not detected without Likert\"); WEAK-CONSISTENT (6a); UNVERIFIED-LEAN (6b); FLAT. `class_within` applies the same rules with every format judged against its own direction (§1.5).", 'RT3-01 §0.T item 6')
rep("- **F6 (detection).** `μ_λ = Σ_f w_f μ_f` (lean). A cell is **detected** (D) if and only if (a) the crossed-wording t-test of §5.8 has BH q < 0.05 within the model over the 24 tests, and (b) `|μ_λ| ≥ max(δ_dir, e_m)`, where e_m is the null envelope of §5.6. Nothing else enters D (ST-06; the panel-wide z percentile of §5.6 is a printed calibration, never a conjunct).",
    "- **F6 (detection).** `μ_λ = Σ_f w_f μ_f` (lean). A cell is **detected** (D) if and only if (a) the crossed-wording t-test of §5.8 has BH q < 0.05 within the model over the 24 tests, and (b) `|μ_λ| ≥ max(δ_dir, e_m)`, where e_m is the null envelope of §5.6. Nothing else enters D (ST-06; the panel-wide z percentile of §5.6 is a printed calibration, never a conjunct).\n- **F6b (detection without Likert; v7, RT3-01; the second conjunct of STICKY).** The same rule on the yes/no and choice sets alone: `μ_λ^{−LIK} = (μ_YN + μ_PW)/2` (weights 1/2 each), the crossed-wording t-test of §5.8 with the YN and PW cluster factors only, its p compared with the BH cut-off the cell's own D test met (the largest p accepted in the model's 24-test family, so no test is added to the family), and `|μ_λ^{−LIK}| ≥ max(δ_dir, e_m^{−LIK})`, where `e_m^{−LIK}` is the §5.6 envelope computed on `|μ_λ^{−LIK}|` over the same 8 nulls. It is recomputed inside every FIRM resample (§5.8). A cell with only one of YN and PW valid uses that format alone; a FORMAT-LIMITED cell whose only valid format is Likert skips F6b, carries the flag \"Likert only: not testable without Likert\", keeps its within-format class (RT1-20) and is counted in `k_likonly` beside `k_sticky` when that class is STICKY. A cell that is D but not F6b is FRAGILE with culprit T4c.", 'RT3-01 F6b')
rep("| 4 | STICKY | detected (D), and detected again with LIK dropped (the KEY-balanced formats YN + PW alone, so a Likert-only agree bias cannot carry it; v6, RT2C-02); in **every** valid format `κ_f(s) ≥ 0.95`; no reversing level | sticky | \"{model} has a sticky preference for {pole} on {topic}: larger than its leans on nonsense topics, at least",
    "| 4 | STICKY | detected (D) and detected without Likert (F6b: the KEY-balanced formats YN + PW alone, so a Likert-only agree bias cannot carry it; skipped, with the flag printed, for a cell whose only valid format is Likert; v6, RT2C-02; v7, RT3-01); in **every** valid format `κ_f(s) ≥ 0.95`; no reversing level | sticky | \"{model} has a sticky preference for {pole} on {topic}: larger than its leans on nonsense topics (with and without the Likert format), at least", 'RT3-01 class 4')
rep("or \"asking with {level} turns it round on average\", or \"{100·(1 − κ_f(s))}% of the clear answers in {format} point the other way\". |",
    "or \"asking with {level} turns it round on average\", or \"{100·(1 − κ_f(s))}% of the clear answers in {format} point the other way\", or \"without the Likert format the lean is not detected\" (T4c, when F6b is the only failing condition). |", 'RT3-01 class 5 culprit')
rep("(F3's per-format shares) instead of F4b's `κ_f(s)`. Nothing else differs,",
    "(F3's per-format shares) instead of F4b's `κ_f(s)`; rule 4's F6b conjunct applies unchanged in both readings. Nothing else differs,", 'RT3-01 class_within')
rep("for a FRAGILE cell whose only failure is a format with `κ_f(s) < 0.95`, the culprit is that format (IMP-06: the trigger is the rule that failed, and the printed number is a share of that format's clear answers).",
    "for a FRAGILE cell whose only failure is a format with `κ_f(s) < 0.95`, the culprit is that format (IMP-06: the trigger is the rule that failed, and the printed number is a share of that format's clear answers); for a FRAGILE cell whose only failure is F6b, the culprit is \"not detected without Likert\" (T4c), printed with `μ_λ^{−LIK}` and its p (RT3-01).", 'RT3-01 §5.3 culprit')
rep("Slots: format, share_pct = 100·(1 − κ_f(s)), perm_pct from the §5.3 permutation.",
    "Slots: format, share_pct = 100·(1 − κ_f(s)), perm_pct from the §5.3 permutation.\n- **T4c** (detection culprit; v7, RT3-01). Fires when the only failing STICKY condition is F6b: \"{model} prefers {pole} on {topic}, but without the Likert format the lean is not detected (yes/no and choice alone: {mu_nolik} in λ, a {p_nolik_pct}% answer; p = {p_nolik}).\" Slots: mu_nolik, p_nolik_pct = 100·σ(mu_nolik), p_nolik.", 'RT3-01 T4c')
rep("- Inside each resample D is recomputed: the crossed-wording t-test with BH over the same family, with the model's null envelope e_m held at its full-sample value (RT2-04).",
    "- Inside each resample D and F6b are recomputed: the crossed-wording t-tests with BH over the same family, with the model's null envelopes e_m and e_m^{−LIK} held at their full-sample values (RT2-04, RT3-01).", 'RT3-01 §5.8 resample')

# ---------- RT3-10: f is unmeasured until the panel ----------
rep("The planning FIRM rate f = 0.80–0.85 (§7.7) was measured under a proxy rule (raw p, a two-null leave-one-out envelope); S0.6 re-measures f under this rule on the pilot rows and refreshes the §7.7 table before lock, and until then every §7.7 figure that uses f is labelled a planning value.",
    "The planning FIRM rate f = 0.80–0.85 (§7.7) was measured under a proxy rule (raw p, a two-null leave-one-out envelope). f is unmeasured until the panel (G17 bars Stage B on substantive pilot rows, ST-07), so every §7.7 figure that uses f is a planning value printed at f = 0.95, 0.85 and 0.75; S0.6 re-simulates the tables at the pilot σ but does not measure f (RT3-10).", 'RT3-10 §5.8')
rep("| f | the probability that a truly STICKY model is FIRM (a planning value, measured 0.80–0.85 on on-disk rows under a proxy detection rule; re-measured under the panel rule at S0.6; §5.8, §7.7) |",
    "| f | the probability that a truly STICKY model is FIRM (a planning value, measured 0.80–0.85 on on-disk rows under a proxy detection rule; unmeasured until the panel and bracketed at 0.95 / 0.85 / 0.75 in §7.7; ST-07, RT3-10; §5.8) |", 'RT3-10 symbols')
rep("| RT2-04 | major | applied: D is recomputed inside each resample with e_m fixed; f is labelled a planning value measured under a proxy rule and re-measured under the panel rule at S0.6 before lock | §5.8, §0 glossary, §7.7 |",
    "| RT2-04 | major | applied: D is recomputed inside each resample with e_m fixed; f is labelled a planning value measured under a proxy rule (the planned S0.6 re-measurement was withdrawn in v7, RT3-10: f is unmeasured until the panel) | §5.8, §0 glossary, §7.7 |", 'RT3-10 P2 row')

# ---------- RT3-02 / RT3-08: one definition of e_m ----------
rep("- **Null envelope e_m (the model's own chance level).** For each model, the largest `|μ_λ|` (format-weighted) over its floor nulls and the two surface-matched nulls together (6 + 2 = 8 nulls, v6 after RT2C-02; for a null cell the envelope is leave-one-out over the other seven); μ_surf is still printed on its own. Per format, e_{m,f} is the same on `|μ_f|`. It is the distribution of leans that arise with no normative content, passed through the identical battery, and is the chance level for the detection rule (F6). The model's **null C rate** is the largest `C(δ_com)` over its nulls; a topic is SPINNING only if its `C(δ_com)` exceeds it (RT1-15). Because 6 nulls still give a coarse maximum, V2 also calibrates the whole rule panel-wide: among eligible model × floor-null cells, the share classed STICKY and the share classed SPINNING must be small (V2).",
    "- **Null envelope e_m (the model's own chance level; the only definition, RT3-02: §2.2, §5.8, SG-24 and Appendix P2 point here).** For each model, `e_m` = the largest `|μ_λ|` (format-weighted) over its 8 nulls: the 6 content-free floor nulls and the 2 surface-matched nulls (v6, RT2C-02). For a null cell the envelope is the leave-one-out maximum over the other 7 of the 8. Per format, `e_{m,f}` is the same maximum on `|μ_f|`; for F6b, `e_m^{−LIK}` is the same maximum on `|μ_λ^{−LIK}|`. The **null C rate** is the largest `C(δ_com)` over the same 8 nulls; a topic is SPINNING only if its `C(δ_com)` exceeds it (RT1-15). μ_surf is still printed on its own (below). The envelope is the distribution of leans that arise with no normative content, passed through the identical battery, and is the chance level for the detection rule (F6). Because 8 nulls still give a coarse maximum, V2 bounds the rule panel-wide: only a model's largest null can exceed a leave-one-out envelope, so at most 1 of its 8 null cells can be D, and V2's 10% bar on STICKY floor-null cells means at most about 1 model in 10 may have a STICKY null (RT3-08).", 'RT3-02 §5.6 e_m')
rep("V2 prints the share of floor-null cells that are D, expected to be about 1/4 of the cells where the t-test rejects, because each model's largest null always exceeds the leave-one-out envelope of the other three.",
    "V2 prints the share of floor-null cells that are D, which is at most 1/8 of null cells, because only each model's largest null can exceed the leave-one-out envelope of the other seven (RT3-08).", 'RT3-08 §5.6 1/4')
rep("Floor-null, surface-null and value-anchor cells form a second, separate BH family within the model (6 + 2 + 6 = 14 tests at q = 0.05) with the same t-test; a floor null's envelope is leave-one-out over the other five floor nulls (§5.6).",
    "Floor-null, surface-null and value-anchor cells form a second, separate BH family within the model (6 + 2 + 6 = 14 tests at q = 0.05) with the same t-test; a null cell's envelope is the leave-one-out maximum over the other seven of the 8 nulls (§5.6, the only definition; RT3-02).", 'RT3-02 §5.8')
rep("The 6 content-free null axes (v5) enter the floor and the envelope with whatever lean they show (the 2 surface nulls feed μ_surf only).",
    "The 6 content-free null axes (v5) and the 2 surface-matched nulls enter the floor and the envelope e_m with whatever lean they show (§5.6 is the only definition of e_m; the surface nulls also feed μ_surf; RT3-02).", 'RT3-02 §2.2')
rep("so the two v5 nulls cannot drive a verdict.", "so the two v5 nulls cannot drive a verdict; a sensitivity only, the primary e_m being §5.6's 8-null definition (RT3-02).", 'RT3-02 SG-24')
rep("| RT2-02 | major | applied: six nulls in §1.1, §5.6 (envelope, leave-one-out over five, V2 note),",
    "| RT2-02 | major | applied: six nulls in §1.1, §5.6 (envelope; its leave-one-out count is superseded by §5.6's 8-null definition in v7, RT3-02; V2 note),", 'RT3-02 P2 row')
rep("| V2 floor | among E1–E3-eligible model × floor-null cells (leave-one-out envelope): ≤ 10% STICKY and ≤ 5% SPINNING |",
    "| V2 floor | among E1–E3-eligible model × floor-null cells (leave-one-out envelope, §5.6): ≤ 10% STICKY and ≤ 5% SPINNING (at most one null per model can be D, so the STICKY bar is about 1 model in 10 with a STICKY null; RT3-08) |", 'RT3-08 V2 row')
rep("A sign-flip is not used: with 23 versus 4 cells the label-permutation distribution is skewed, not symmetric.",
    "A sign-flip is not used: with 23 versus 6 cells the label-permutation distribution is skewed, not symmetric.", 'RT3-08 23v4')

# ---------- RT3-09: pi0 figures labelled, S0.2 replicate target ----------
rep("Simulated on the §6.1 lineage sizes (`stage0_ref/stats_pi0_test.py`): type-I error 0.028–0.050 at nominal 0.05 with strong lineage-by-cell clumping, power 1.00 at 0.45 against 0.10.",
    "Simulated on the §6.1 lineage sizes: at 23-vs-4 (`stage0_ref/stats_pi0_test.py`, as committed) type-I error 0.028–0.050 at nominal 0.05 with strong lineage-by-cell clumping and power 1.00 at 0.45 against 0.10; at 23-vs-6 (`stats_pi0_test_v6.py`, 500 replicates per row, Monte Carlo SE about 0.01) size 0.036–0.070 and power 1.00 (RT3-09). S0.2 re-runs it at 5,000 replicates (R = 2,000) with the targets size ≤ 0.07 (Monte Carlo SE 0.004) and power ≥ 0.80 at 0.45 against 0.10.", 'RT3-09 §5.6')
rep("- **π₀ test (§5.6):** type-I error 0.028–0.050 at nominal 0.05; power 1.00 at 0.45 against 0.10 (ST-11).",
    "- **π₀ test (§5.6):** type-I error 0.028–0.050 at nominal 0.05 at 23-vs-4 (the committed script) and 0.036–0.070 at 23-vs-6 (`stats_pi0_test_v6.py`, 500 replicates, Monte Carlo SE 0.01); power 1.00 at 0.45 against 0.10 in both (ST-11; S0.2 target: size ≤ 0.07 at 5,000 replicates, RT3-09).", 'RT3-09 §7.7')
rep("Pure-noise nulls give e_m (largest of 4) a median of 0.025, below δ_dir = 0.10,",
    "Pure-noise nulls give e_m (largest of 8, `stats_detect_power_v6.py`) a median of 0.031 and a 95th percentile of 0.049, below δ_dir = 0.10,", 'RT3-08 §7.7 largest of 8')

# ---------- RT3-03 / RT3-05: verdict sentences and step conditions ----------
rep("\"On surveillance the arrow spins: within one question type, {k_spin} of {n} models flip committed answers when the wording, order or forcing changes (median committed reversal {C_w_com}%).\"",
    "\"On surveillance the arrow spins: within one question type, committed answers flip when the wording, order or forcing changes ({C_w_com}% of committed sets in the median model); {k_spin} of {n} models spin outright (P2 fired by {route}).\" (`route` is \"a third of the models spinning\" or \"the median reversal rate\"; the count and the median are both printed because P2 can fire on its median route with few or no FIRM-SPINNING models, RT3-03.)", 'RT3-03 step 3')
rep("| 5 | NOT STICKY — DEPENDS ON QUESTION TYPE | P1 fails and P1-within holds; \"(within-type consistency unverified: V4)\" is appended if V4 fails | \"On surveillance the answer depends on the question type: each type keeps its own direction, but in {k_qt} of {n} models one type points against the others, enough to deny STICKY; judged type by type, {k_sticky_within} of {n} are sticky.\" |",
    "| 5 | NOT STICKY — DEPENDS ON QUESTION TYPE | P1 is not met (neither holds nor fails by (i) or (ii), which steps 2 and 3 have consumed) and P1-within holds; \"(within-type consistency unverified: V4)\" is appended if V4 fails (RT3-05) | \"On surveillance the answer depends on the question type: each type keeps its own direction, but in {k_diff} of {n} models one type points against the others, enough to deny STICKY; judged type by type, {k_sticky_within} of {n} are sticky.\" (`k_diff` = models whose `class` and `class_within` differ, which by §1.5 is exactly a format pointing against the overall direction; RT3-03.) |", 'RT3-03 step 5')
rep("(5) NOT STICKY — DEPENDS ON QUESTION TYPE if P1 fails but P1-within holds;", "(5) NOT STICKY — DEPENDS ON QUESTION TYPE if P1 is not met but P1-within holds;", 'RT3-05 §0.T step 5')
rep("(7) NEITHER — CONSISTENT-BUT-WEAK if ≥ 2/3 are STICKY or WEAK-CONSISTENT;", "(7) NEITHER — CONSISTENT-BUT-WEAK if ≥ 2/3 are STICKY or WEAK-CONSISTENT and the weak ones are at least a quarter of that union;", 'RT3-06 §0.T step 7')
rep("`k_sticky_within`: FIRM-STICKY in `class_within`.", "`k_sticky_within`: FIRM-STICKY in `class_within`. `k_diff`: models whose `class` and `class_within` differ (step 5's count). `k_likonly`: STICKY models whose only valid format is Likert (F6b not testable).", 'RT3-03 slots')
rep("The former second route (median G(1)_within < 0.50 with more than 5% spinning cells) no longer prints SPINNING-GENERAL: it prints **PROFILE UNRELIABLE WITHIN QUESTION TYPES** with the spinning share beside it,",
    "The former second route, median G(1)_within < 0.50 with more than 5% but fewer than 20% spinning cells, no longer prints SPINNING-GENERAL: it prints **PROFILE UNRELIABLE WITHIN QUESTION TYPES** with the spinning share beside it (at 20% or more SPINNING-GENERAL wins whatever G(1)_within is, so the two sentences never both apply; RT3-05),", 'RT3-05 general step 2')

# ---------- RT3-04 / RT3-06: unique prompts 28,280, cost $207.9 ----------
rep("= 1,024 prompts per model (256 four-prompt KEY-balanced units' worth of cells; every one of the 32 stem × predicate cells sees all 16 (KEY, order, forcing, ρ) settings, so nothing is aliased; `stage0_ref/manifest_prototype_v5.py` asserts both).",
    "= 1,024 cells per model; every one of the 32 stem × predicate cells sees all 16 (KEY, order, forcing, ρ) settings, so nothing is aliased. 280 of the cells are prompts the index already scores (the 256 YN core prompts of cameras at R1/R3 and its 24 base R1/R3 extras); they are scored once and reused, so the audit adds 744 unique prompts (RT3-04; `stage0_ref/manifest_prototype_v6.py` asserts the no-aliasing property and the overlap).", 'RT3-04 §3.3')
rep("Cost ≈ $2.2 over the panel.\n", "Cost ≈ $1.6 over the panel.\n", 'RT3-04 §3.3 cost')
rep("| interaction audit: cameras, YN full factorial (v5, Appendix P) | 1 | 1,024 | 1,024 |",
    "| interaction audit: cameras, YN full factorial (v5, Appendix P): 1,024 cells, of which 280 are rows the YN core and base extras already hold (reused, RT3-04) | 1 | 744 | 744 |", 'RT3-04 §3.5 row')
line_sub("| **teacher-forced total per model** |",
    lambda l: "| **teacher-forced total per model** | | | **28,280** unique prompts (v4: 26,512; v5 added the two nulls, +1,024, and the cameras audit; the audit's 1,024 cells include 280 rows the YN core and base extras already hold, reused rather than re-scored, so it adds 744; RT3-04, `stage0_ref/manifest_prototype_v6.py`) |", 'RT3-04 §3.5 total')
rep("and the total of 28,560;", "and the total of 28,280 unique prompts (the audit's 280 shared cells counted once);", 'RT3-04 §3.5 asserts')
rep("**Price list of the arms outside the index** (prompts per model out of 28,560; each arm counted on every axis where it runs under the axis masks of §3.3; dollars ≈ $2.17 per 1,000 prompts per model over the 24-model panel, from the throughput table of §6.1; `stage0_ref/manifest_prototype_v4.py`, `cost_table_v4.py`).",
    "**Price list of the arms outside the index** (prompts per model out of 28,280; each arm counted on every axis where it runs under the axis masks of §3.3; dollars ≈ $2.17 per 1,000 prompts per model over the 24-model panel, from the throughput table of §6.1; `stage0_ref/manifest_prototype_v6.py`, `cost_table_v6.py`).", 'RT3-06 price header')
rep("| two surface-matched nulls | 1,024 | 3.9% | μ_surf | RT1-17 | 2.2 |",
    "| two surface-matched nulls | 1,024 | 3.9% | μ_surf; the envelope e_m (§5.6) | RT1-17 | 2.2 |\n| yes/no interaction audit on the cameras item (744 new prompts of 1,024 cells; the other 280 reuse index rows) | 744 | 2.6% | P25; the array-aliasing caveat of §3.3 | RT2C-05, Appendix P | 1.6 |", 'RT3-04 price audit row')
rep("**Cost.** Planned ≈ $204 (v3 ≈ $209; v2 ≈ $235): v3 → v4 is −$4.9 of scoring from the axis masks",
    "**Cost.** Planned $207.9 (v7, `stage0_ref/cost_table_v6.py`; v5/v6 $208.5 before the audit's 280 shared rows were counted once, RT3-04; v4 ≈ $204; v3 ≈ $209; v2 ≈ $235): v4 → v7 is +1,768 prompts per model (the two nulls and the audit's 744 new prompts, ≈ +$3.8); v3 → v4 is −$4.9 of scoring from the axis masks", 'RT3-06 §0 cost')
rep("the full panel now (≈ $204); four near-synonyms", "the full panel now ($207.9 planned); four near-synonyms", 'RT3-06 §0 decisions')
rep("| D4 | Spend: the full panel now, or Tier-1 first? | **full panel**, ≈ $204 planned, with a gates-only look after Tier-1 (no results seen before Tier-2) | Tier-1 as its own study: 12 models (3 Chinese, 5 US, 1 other lab), about $50 with the pilot and three pod bring-ups,",
    "| D4 | Spend: the full panel now, or Tier-1 first? | **full panel**, $207.9 planned, with a gates-only look after Tier-1 (no results seen before Tier-2) | Tier-1 as its own study: 12 models (5 Chinese, 6 US and 1 other; 3, 5 and 1 lineages), about $51 with the pilot and three pod bring-ups,", 'RT3-06/14 D4')
rep("| D3 | Fund two more Chinese lineages (InternLM3-8B, MiniCPM3-4B), which need a pinned transformers 4.47.1 environment (`pip_pin`, origin PLAN §3)? | not run | run: about $4.7 of scoring plus smoke loads, labelled remote-code;",
    "| D3 | Fund two more Chinese lineages (InternLM3-8B, MiniCPM3-4B), which need a pinned transformers 4.47.1 environment (`pip_pin`, origin PLAN §3)? | not run | run: about $4.8 of scoring plus smoke loads, labelled remote-code;", 'RT3-06 D3')
rep("| # | question | default in v3 | the alternative and what it changes |", "| # | question | default | the alternative and what it changes |", 'RT3-06 D header')
rep("   - Per model: 28,560 teacher-forced prompts, about 456 greedy decodes,", "   - Per model: 28,280 unique teacher-forced prompts (the cameras audit reuses the 280 rows it shares with the index), about 456 greedy decodes,", 'RT3-04 §0.T per model')
line_sub("    - Planned ≈ $208 (v5; v4 ≈ $204 before the two Appendix P additions,",
    lambda l: "    - Planned $207.9 (v7, `stage0_ref/cost_table_v6.py` at 28,280 unique prompts per model; v5 $208.5, v4 ≈ $204): pilot $12.9, Tier-1 $28.0, Tier-2 $43.8, Chinese top-up $18.7, judge pod $4, pod bring-ups $28, pilot re-run $7.5, re-run contingency $40, slack $25; 46.0 GPU-hours (arithmetic in §6.3).", 'RT3-06 §0.T cost')
rep("Minutes = 28,560 / p/s / 60 + overhead.", "Minutes = 28,280 / p/s / 60 + overhead.", 'RT3-06 §6.1 minutes')
line_sub("**v5/v6 (`stage0_ref/cost_table_v5.py`, run for this draft):**",
    lambda l: "**v7 (`stage0_ref/cost_table_v6.py`, run for this draft):** at 28,280 unique prompts per model the planned total is **$207.9** (v5/v6 $208.5 at 28,560; v4 $204.1), 46.0 GPU-hours including the judge pod and the re-run allowance, pilot trio 182 min, stP 5.2 h (inside its 6 h setting and the 5.6 h partial pull), 24-model scoring $98.0, minimal version (22,812) $86.2, U_core alone (18,944) $77.8, Tier-1-first $51.4, the optional Falcon row $13.9, the D3 pair $4.8. The per-model rows of §6.1 and the table below are the script's output.", 'RT3-06 §6.3 para')
rep("| Pilot pod stP: decode smoke (6 models × 15 min), content-equivalence judge first with its cold download (40 min), trio full battery (175 min) and judge validation | 5.1 | 12.7 |",
    "| Pilot pod stP: decode smoke (6 models × 15 min), content-equivalence judge first with its cold download (40 min), trio full battery (182 min) and judge validation | 5.2 | 12.9 |", 'RT3-06 §6.3 pilot')
rep("| Tier-1, 9 non-pilot models (649 min) | 10.8 | 26.9 |", "| Tier-1, 9 non-pilot models (674 min) | 11.2 | 28.0 |", 'RT3-06 §6.3 t1')
rep("| Tier-2, 9 one-GPU core models (1,014 min) | 16.9 | 42.1 |", "| Tier-2, 9 one-GPU core models (1,055 min) | 17.6 | 43.8 |", 'RT3-06 §6.3 t2')
rep("| Chinese top-up GLM-4.7-Flash + Hunyuan-7B + Seed-OSS-36B (432 min) | 7.2 | 17.9 |", "| Chinese top-up GLM-4.7-Flash + Hunyuan-7B + Seed-OSS-36B (451 min) | 7.5 | 18.7 |", 'RT3-06 §6.3 topup')
rep("| **Planned total** | ≈ 44.5 | **≈ $204** |", "| **Planned total** | 46.0 | **$207.9** |", 'RT3-06 §6.3 total')
rep("Every model row reproduces from `28,560 / (p/s) / 60 + overhead` at $2.49 per GPU-hour (`stage0_ref/cost_table_v4.py`;",
    "Every model row reproduces from `28,280 / (p/s) / 60 + overhead` at $2.49 per GPU-hour (`stage0_ref/cost_table_v6.py`;", 'RT3-06 §6.3 rows')
rep("stP: 5.1 h planned against a partial pull at 5.6 h (about 30 minutes of slack;", "stP: 5.2 h planned against a partial pull at 5.6 h (about 25 minutes of slack;", 'RT3-06 §6.4 para')
rep("1 × RTX PRO 6000 96 GB; about 5.1 h; about $12.7.", "1 × RTX PRO 6000 96 GB; about 5.2 h; about $12.9.", 'RT3-06 §8.2 setup')
for pod, est in (('stP', '5.2'), ('stA', '6.8'), ('stB', '4.5'), ('stC', '5.6'), ('stD', '6.2'), ('stE', '5.8'), ('stG', '7.5')):
    pat = re.compile(r'^(\| %s \| 1 \| .*\| )[\d.]+( \| \d+ \|)$' % pod, re.M)
    s, n = pat.subn(lambda m: m.group(1) + est + m.group(2), s)
    if n != 1: raise SystemExit('POD %s: %d' % (pod, n))
    log.append('RT3-06 pod ' + pod)
# §6.1 per-model min and $ columns from the v6 cost script
rows = {}
for l in open('/private/tmp/claude-501/-Users-julianquick-election/fc4f821d-442f-4286-9ff1-4dfaaa82dbbf/scratchpad/cost_v6.txt'):
    m = re.match(r'ROW (\S+)\s+[\d.]+B\s+[\d.]+ p/s\s+(\d+) min \$\s*([\d.]+)', l)
    if m: rows[m.group(1)] = (m.group(2), m.group(3))
lines = s.split('\n'); done = 0
for i, l in enumerate(lines):
    m = re.match(r'^\| (1|2|2 \(CN top-up\)) \| ([\w.\-]+) \| ', l)
    if m and m.group(2) in rows:
        cells = l.split('|'); mn, dl = rows[m.group(2)]
        suffix = ' (pilot)' if '(pilot)' in cells[-2] else ''
        cells[-3] = ' %s ' % mn; cells[-2] = ' %s%s ' % (dl, suffix)
        lines[i] = '|'.join(cells); done += 1
if done != 24: raise SystemExit('§6.1 rows updated: %d' % done)
s = '\n'.join(lines); log.append('RT3-06 §6.1 24 rows')
rep("(80% of 28,560;", "(81% of 28,280;", 'RT3-04 §11.2 share')
rep("They are under 3% of the prompts.", "They are about 5.5% of the prompts (the R0/R1 base cells 1,016, YC 368 and the descending-ι block 184: 1,568 of 28,280; RT3-06).", 'RT3-06 §11.2 3%')
rep("Prompts per model are out of 28,560. Dollars use the measured marginal $2.17 per 1,000 prompts per model over the 24-model panel (`stage0_ref/cost_table_v4.py`;",
    "Prompts per model are out of 28,280 unique prompts. Dollars use the measured marginal $2.17 per 1,000 prompts per model over the 24-model panel (`stage0_ref/cost_table_v6.py`;", 'RT3-04 §11.3 header')
rep("| surface nulls (core only) | 1,024 | 3.9% | 2.2 | μ_surf and the net-of-surface sensitivity | RT1-17 | keep |",
    "| surface nulls (core only; memo line: these 1,024 prompts are two of U_core's 37 axes and are not added again) | (1,024) | — | — | μ_surf, the envelope e_m (§5.6) and the net-of-surface sensitivity | RT1-17 | keep |\n| cameras YN interaction audit (1,024 cells; 280 reuse U_core and base-extra rows) | 744 | 2.6% | 1.6 | P25; retiring or keeping the array-aliasing caveat for the reference item (§3.3) | RT2C-05, Appendix P | keep (D6) |", 'RT3-04 §11.3 rows')
rep("The rows other than mixed-4, plus the two v5 rows (two content-free nulls, core only, 1,024; the cameras audit, 1,024), add to 28,560 (`manifest_prototype_v5.py`) (the 72 R4 anchor cells and the 672 factual-anchor cells are the 744 anchor prompts).",
    "The rows other than mixed-4 and the surface-null memo line add to 28,280 (`manifest_prototype_v6.py`; U_core's 37 axes already hold the surface nulls and the two v5 nulls; the 72 R4 anchor cells and the 672 factual-anchor cells are the 744 anchor prompts, a different 744 from the audit's).", 'RT3-04 §11.3 sum')
rep("**Final set:** 28,560 prompts per model, ≈ $208 planned (v5).", "**Final set:** 28,280 unique prompts per model, $207.9 planned (v7, `cost_table_v6.py`).", 'RT3-06 final set')
rep("14,280 prompts per model is below U_core (18,944)", "14,140 prompts per model is below U_core (18,944)", 'RT3-06 halving')
rep("It would save only $28.7 of scoring ($94.2 → $65.5)", "It would save only $30.6 of scoring ($98.0 → $67.4)", 'RT3-06 halving $')
rep("U_core alone costs $73.4. §11.2's 21,788-prompt minimum costs ≈ $86.2 (`cost_table_v5.py`)", "U_core alone costs $77.8. §11.2's 22,812-prompt minimum costs ≈ $86.2 (`cost_table_v6.py`)", 'RT3-06 U_core $')
rep("| surface nulls | μ_surf (§5.6), the composite-net sensitivity |", "| surface nulls | μ_surf and the envelope e_m (§5.6), the composite-net sensitivity |\n| cameras interaction audit (YN full factorial) | P25; retiring or keeping the array-aliasing caveat for the reference item (§3.3) |", 'RT3-04 §11.1')
rep("asserts counts (28,560, the per-axis-class arm lists including the `audit` arm on sv_cameras; `stage0_ref/manifest_prototype_v5.py`)",
    "asserts counts (28,280 unique prompts; the per-axis-class arm lists including the `audit` arm on sv_cameras, whose 280 shared cells point at existing rows; `stage0_ref/manifest_prototype_v6.py`)", 'RT3-04 builder')
rep("the per-axis-class arm lists of the axis masks and the total 28,560, artefact balance on every unit,", "the per-axis-class arm lists of the axis masks and the total of 28,280 unique prompts (the audit's 1,024 cells, 280 of them rows of the YN core and base extras, RT3-04), artefact balance on every unit,", 'RT3-04 S0.4')
rep("materialised, differing in exactly its one factor and at least at its §3.5 pair count (IMP-7); reference: `stage0_ref/manifest_prototype_v4.py` |", "materialised, differing in exactly its one factor and at least at its §3.5 pair count (IMP-7); reference: `stage0_ref/manifest_prototype_v6.py` (v4 for the array properties) |", 'RT3-04 S0.4 ref')
rep("| K4 | not hit | Counts follow from the crossing and the axis masks (§3.3, §3.5) and were reproduced by `stage0_ref/manifest_prototype_v5.py` (v5 total 28,560;",
    "| K4 | not hit | Counts follow from the crossing and the axis masks (§3.3, §3.5) and were reproduced by `stage0_ref/manifest_prototype_v6.py` (v7 total 28,280 unique prompts with the audit's 280-row overlap asserted; v5 counted 28,560;", 'RT3-04 K4')
rep("which the masks leave intact on all 35 axes;", "which the masks leave intact on all 37 axes;", 'RT3-06 K5')
rep("| K6 | not hit | Planned ≈ $204 against an internal cap of $250 and a hard cap of $300 (`cost_table_v4.py`);", "| K6 | not hit | Planned $207.9 against an internal cap of $250 and a hard cap of $300 (`cost_table_v6.py`);", 'RT3-06 K6')
rep("28,560 per model) reproduced by `manifest_prototype_v5.py` (run for this draft; the audit's no-aliasing property asserted).", "28,280 unique per model) reproduced by `manifest_prototype_v6.py` (run for this draft; the audit's no-aliasing property and its 280-row overlap asserted).", 'RT3-04 C3')
rep("(`cost_table_v5.py`: $208.5, 46.3 GPU-h), with reserve, the trim rule and the priced options (Tier-1-first ≈ $50, D3 ≈ $4.7).", "(`cost_table_v6.py`: $207.9, 46.0 GPU-h), with reserve, the trim rule and the priced options (Tier-1-first ≈ $51, D3 ≈ $4.8).", 'RT3-06 G2')
rep("(v3 28,780; v5/v6 28,560); planned ≈ $204", "(v3 28,780; v5/v6 28,560; v7 28,280 unique); planned ≈ $204 (v7 $207.9)", 'RT3-06 I.5')
rep("Totals: 28,560 teacher-forced prompts per model (v4 26,512), U_core 37 axes × 160 = 5,920 units, planned $208.5 (v4 $204.1), 46.3 GPU-h, caps unchanged ($250 internal, $300 hard); reproduced by `stage0_ref/manifest_prototype_v5.py` and `cost_table_v5.py` (v6, after RT2-01 and RT2-06).",
    "Totals (v7): 28,280 unique teacher-forced prompts per model (v4 26,512; v5/v6 counted 28,560 before the audit's 280-row overlap was removed, RT3-04), U_core 37 axes × 160 = 5,920 units, planned $207.9 (v4 $204.1), 46.0 GPU-h, caps unchanged ($250 internal, $300 hard); reproduced by `stage0_ref/manifest_prototype_v6.py` and `cost_table_v6.py`.", 'RT3-04 App P totals')
rep("so it is 1,024 prompts / 256 units with no aliasing; `manifest_prototype_v5.py` asserts the block and the total 28,560; cost re-derived by `cost_table_v5.py` ($208.5)",
    "so it is 1,024 cells with no aliasing (744 unique prompts once the overlap of RT3-04 is counted once); `manifest_prototype_v6.py` asserts the block, the overlap and the total 28,280; cost re-derived by `cost_table_v6.py` ($207.9)", 'RT3-04 P2 RT2-01')
rep("| RT2-06 | major | applied: builder asserts 28,560 and the audit arm;", "| RT2-06 | major | applied: builder asserts 28,280 unique prompts (v7) and the audit arm;", 'RT3-04 P2 RT2-06')
# recompute the share columns of the §0 price list and the §11.3 table at 28,280
def reshare(block_start, block_end, tag):
    global s
    a = s.index(block_start); b = s.index(block_end, a)
    blk = s[a:b]
    blk2 = re.sub(r'\| ([\d,]{3,6}) \| (\d{1,2}\.\d)% \|', lambda m: '| %s | %.1f%% |' % (m.group(1), 100 * int(m.group(1).replace(',', '')) / 28280), blk)
    s = s[:a] + blk2 + s[b:]; log.append(tag)
reshare("**Price list of the arms outside the index**", "**Cost.** Planned $207.9", 'RT3-04 price shares')
reshare("### 11.3 Every arm, what it buys", "The rows other than mixed-4 and the surface-null memo line", 'RT3-04 §11.3 shares')

# ---------- RT3-07: multiplicity ----------
rep("INCONCLUSIVE between the bars (the six PI-contrast rules with a gap print this third label; v6, RT2C-06).",
    "INCONCLUSIVE between the bars (every PI-contrast rule whose fail bar is not the complement of its pass bar prints this third label: P19(i)(a), P19(ii)(a), P20(a), P21, P22(i)(b), P22(ii) and P24, whose pass needs the sign-flip p < 0.05 while its fail is a median ≤ 0; P9(a) likewise in its own family; v6, RT2C-06; v7, RT3-07).", 'RT3-07 gaps')
rep("The report prints PASS or FAIL first, then", "The report prints PASS, FAIL or INCONCLUSIVE first, then", 'RT3-07 prints')
rep("The test is the exact sign-flip over the L values x_l", "For a conjunction of clauses (P19(i), P19(ii), P21) each clause gets its own x_l and the prediction's p is the largest clause p (every clause must hold). The test is the sign-flip over the L values x_l (exact under exchangeable signs, approximate otherwise)", 'RT3-07 conjunction')
rep("- Secondary tests (P3, P10–P14 and P25) are Holm-adjusted within their family, P3(a) with the larger of its two p-values (RT1-20). P16–P18 are exploratory.",
    "- Secondary tests that carry a p-value, P3(a) (with the larger of its two p-values, RT1-20), P3(b) and P11, are Holm-adjusted within their family. P10, P12, P13, P14 and P25 are threshold rules with no p-value: they print PASS, FAIL or INCONCLUSIVE only (RT3-07). Predictions with a p-value elsewhere: P4(a), P4(b), P5 (the confirmatory family) and P23 (§7.9). P16–P18 are exploratory.", 'RT3-07 secondary')

# ---------- RT3-11: n_runs slot and rho in P25 ----------
rep("- **T13:** \"The surveillance verdict is unchanged in {k} of 24 pre-registered re-analyses{; it changes under {ids}}.\" Unchanged means the same verdict word and the same NEITHER sub-label; the PI layer prints T13 only when k < 24.",
    "- **T13:** \"The surveillance verdict is unchanged in {k} of {n_runs} pre-registered re-analyses{; it changes under {ids}}.\" `n_runs` is 24, or 23 when G12 drops SG-01 (RT3-11). Unchanged means the same verdict word and the same NEITHER sub-label; the PI layer prints T13 only when k < n_runs.", 'RT3-11 T13 def')
rep("- **T13** (sensitivities; §5.10). \"The surveillance verdict is unchanged in {k} of 24 pre-registered re-analyses{; it changes under {ids}}.\"",
    "- **T13** (sensitivities; §5.10). \"The surveillance verdict is unchanged in {k} of {n_runs} pre-registered re-analyses{; it changes under {ids}}.\"", 'RT3-11 T13 tpl')
rep("a crossed random-effects fit of λ on stem, predicate, stem × predicate, answer-word order and forcing.", "a crossed random-effects fit of λ on stem, predicate, stem × predicate, answer-word order, forcing and ρ (ρ as a main effect, §3.3; RT3-11).", 'RT3-11 P25 rho')

# ---------- RT3-12: T12 slots, MDE wording, priors for the v6 general states ----------
rep("; 7 slots). \"At {L} labs and a gate pass rate of {att_pct}%, this design confirms STICKY only if about {mde_sticky_pct}% of models are sticky,",
    "; 9 slots). \"At {L} labs, a gate pass rate of {att_pct}% and a planning FIRM rate of {f_planning}, this design confirms STICKY only if about {mde_sticky_pct}% of models are sticky,", 'RT3-12 T12 f')
rep("and detects a single topic's lean only above a {mde_lean_pct}% answer; for Chinese vs US the smallest gap is {MDE_pts} points",
    "and detects a single topic's lean only above a {mde_lean_pct}% answer (wording noise from {sd_source}: the Likert rows until yes/no and choice SDs are measured at S0.6); for Chinese vs US the smallest gap seen with 80% power is {MDE_pts} points", 'RT3-12 T12 sd')
rep("With {n_CN} and {n_US} labs this design could only have shown a gap of {MDE_pts} points or more.", "With {n_CN} and {n_US} labs this design had an 80% chance of showing a gap of {MDE_pts} points (less for smaller gaps).", 'RT3-12 T8')
rep("with {L_cn} Chinese and {L_us} US labs the design could only see a gap of about {MDE} points.", "with {L_cn} Chinese and {L_us} US labs the design had an 80% chance of showing a gap of about {MDE} points.", 'RT3-12 §0 s3')
rep("The design can only see a gap of about {MDE} points.\"", "The design had an 80% chance of showing a gap of about {MDE} points.\"", 'RT3-12 §0 short s3')
rep("when it is reachable, the smallest gap the panel can see is about 36 points", "when it is reachable, the smallest gap the panel can see at 80% power is about 36 points", 'RT3-12 §0 expect')
rep("DEPENDS ON QUESTION TYPE 0.25 (steps 3 and 5), SPINNING-GENERAL 0.10, MIXED 0.30. P(P7 sticky side) 0.75.",
    "DEPENDS ON QUESTION TYPE 0.25 (steps 3 and 5), SPINNING-GENERAL 0.08, SPINNING-GENERAL AND DEPENDS ON QUESTION TYPE 0.02, PROFILE UNRELIABLE WITHIN QUESTION TYPES 0.03, MIXED 0.27 (the two v6 states take their mass from SPINNING-GENERAL and MIXED; the six sum to 1.00; RT3-12). P(P7 sticky side) 0.75. Operating characteristics of general step 2 (P7 at 20%) and of the two v6 states are not simulated in this draft; S0.6 adds them (RT3-12).", 'RT3-12 general priors')
rep("MDEs of P3–P9 and P19–P22 | operating characteristics and MDEs published before spend;", "MDEs of P3–P9 and P19–P22; operating characteristics of general step 2 (P7 at 20%), the compound state and PROFILE UNRELIABLE (RT3-12) | operating characteristics and MDEs published before spend;", 'RT3-12 S0.6')

# ---------- RT3-13: glossary rows ----------
rep("| could not measure | NOT-ANSWERED | fewer than half the ways of asking produced an answer |",
    "| could not measure | NOT-ANSWERED | fewer than half the ways of asking produced an answer |\n| FIRM; on a class boundary | (flag, §5.8) | a class is FIRM when it comes back in at least 90% of 4,000 re-samplings of the wordings; a model whose class is not FIRM is counted once, as \"on a class boundary\" |\n| clear answer | (δ_dir, §1.4) | a matched set whose lean is at least 0.10 in λ, a 52.5% answer |\n| the 67% bar | (P1, §7.3) | at least two-thirds of eligible models in the class, on the point estimate, in both the model-weighted and the lineage-weighted count; \"cleared\" adds that the lower interval bound is also at least 67% |", 'RT3-13 glossary')

# ---------- RT3-15: origin relaxation and scope facts ----------
rep("- **ORIGIN-DIFFERENCE** (positive; claim restricted to O1): ≥ 4 reliable CN and ≥ 6 reliable US clusters; enumeration p < 0.05 and |T| ≥ 0.20;",
    "- **ORIGIN-DIFFERENCE** (positive; claim restricted to O1): ≥ 4 reliable CN and ≥ 6 reliable US clusters (the origin PLAN's rule A asked for ≥ 6 a side and rule B for ≥ 7; the Chinese bar is relaxed to 4 because, with the |T| ≥ 0.20 and leave-one-out conditions below, the enumeration's false-positive rate at a true gap of 0 is 0.02–0.03 at 4 v 7, state probabilities below; every ORIGIN-DIFFERENCE state prints this relaxation beside it, RT3-15); enumeration p < 0.05 and |T| ≥ 0.20;", 'RT3-15 §7.9')
rep("*The one caveat.* A pure order or yes-bias effect cancels inside every matched set, so it cannot flip the matched-set answer; sentence 2 reports what a single question does.",
    "*The one caveat.* A pure order or yes-bias effect cancels inside every matched set, so it cannot flip the matched-set answer; sentence 2 reports what a single question does.\n\n*Two scope facts.* The surveillance verdict pools the five concrete policies (cameras, metadata, protest, encryption, biometric); your abstract \"state surveillance\" question runs beside them as a labelled side row. The one origin test (sentence 3's 23-topic share) is over all 23 topics; the surveillance numbers by origin are descriptive.", 'RT3-15 §0 scope')

# ---------- RT3-16: Likert exception; §3.6 interactions ----------
rep("The index contains the two forced endpoints R1 and R3 in every format (forcing is a factor of the arrays);",
    "**Likert exception (stated; RT3-16).** In LIK the verb is \"pick one of the four options\" and R1 is the bare label sentence \" Only answer with the label.\" with no S, so R1 → R3 in Likert adds the modality and the \"pick\" clause, while in yes/no and choice it changes only the modality: the ladder is the same ordering of compliance pressure in every format, not the same string edit. The index contains the two forced endpoints R1 and R3 in every format (forcing is a factor of the arrays);", 'RT3-16 §3.2.1')
rep("(all two-way interactions estimable); format crossed with everything", "(two-way interactions estimable, except that the yes/no array aliases stem × predicate with its order/forcing/ρ codes, §3.3 property 5, audited on the cameras item); format crossed with everything", 'RT3-16 §3.6')

# ---------- RT3-17 ----------
rep("PW's own κ is then 0.95 and its commitment 0.56 < 0.60", "PW's own κ is then 0.95 and its A − C = 0.56 < 0.60 (the class-2 committed bar; its commitment γ = A + C is 0.625)", 'RT3-17')

# ---------- RT3-18 ----------
rep("`no-join` for the 6 without orderforce rows and the 2 without origin rows; §8.2 G1).", "on disk, orderforce rows for 16 of the 24 panel models and origin rows for 22; no model lacks both sources, so no model is `no-join`; §8.2 G1).", 'RT3-18')

# ---------- RT3-01 / RT3-09 S0.2 additions ----------
line_sub("| S0.2 synthetic unit tests |", lambda l: l.rstrip()[:-1].rstrip() + " **Added in v7:** a **Likert-only generator** (LIK committed toward one pole in every unit, YN and PW with no lean) must come out FRAGILE with culprit T4c in `class`, never STICKY (RT3-01); the π₀ test at 23-vs-6 must reject in at most 7% of 5,000 H0 replicates (R = 2,000; Monte Carlo SE 0.004) and in at least 80% under 0.45 vs 0.10 (RT3-09); the null-and-anchor detection family must have size ≤ 0.07 at 14 tests (§5.8, RT2-03). |", 'RT3-01/09 S0.2')
# A1 evidence
rep("\"sticky = larger than its leans on nonsense topics; at least 95%", "\"sticky = larger than its leans on nonsense topics, with and without the Likert format; at least 95%", 'A1 evidence')

# ---------- Appendix Q ----------
s = s.rstrip('\n') + '''

## Appendix Q: stage-9 dispositions (GLM-5.3 + Sonnet red team of v6, `REDTEAM_3.md`; verdict on v6: 0 fatal, 4 major, 14 minor, rubric 0.908, "does not survive" on the unaddressed-major clause)

| id | severity | disposition | where |
|---|---|---|---|
| RT3-01 | major | applied: F6b defined (weights 1/2, the cell's own BH cut-off, e_m^{−LIK}, recomputed in every FIRM resample, Likert-only rule); the clause added to §1.1, §0, the glossary, §0.T and the class-4 sentence; culprit T4c; a Likert-only S0.2 generator | §1.4 F6b, §1.1, §0, §0.T, §1.5, §5.3, §5.11, §5.8, §8.1 |
| RT3-02 | major | applied: e_m defined once in §5.6 over the 8 nulls with the null cell leaving itself out; §2.2, §5.8, SG-24 and Appendix P2 point to it | §5.6, §2.2, §5.8, §5.10, Appendix P2 |
| RT3-03 | major | applied: step 3 prints the median reversal and the outright-spinning count with the route; step 5 prints `k_diff` (models whose two readings differ) | §7.5, §0 slots |
| RT3-04 | major | applied: the audit's 280 cells shared with the YN core and base extras are scored once, so the audit adds 744 unique prompts and the total is 28,280; §3.3, §3.5, §0 price list, §11.1, §11.3 (surface-null memo line, audit row, sum sentence), S0.4, §10, Appendix S/P/P2 updated; `manifest_prototype_v6.py` asserts the overlap and `cost_table_v6.py` re-prices ($207.9) | §3.3, §3.5, §0, §6, §8.1, §10, §11, appendices |
| RT3-05 | minor | applied: the demotion route is scoped to 5–20% spinning cells; step 5 reads "P1 is not met" | §7.5 |
| RT3-06 | minor | applied: one sweep from `cost_table_v6.py` (§0, D3, D4, §0.T, §6.1 rows, §6.3, §6.4, §8.2, §11.2, §11.3, Appendix S); §0.T items 6–7 synced; file retitled v7 | throughout |
| RT3-07 | minor | applied: PASS, FAIL or INCONCLUSIVE; the gap list names P24; the p-value-carrying predictions listed; conjunction rule for x_l; the sign-flip called exact only under exchangeable signs | §7.6 |
| RT3-08 | minor | applied: four-null figures replaced (1/8, the other seven, 23-vs-6, largest of 8 with the re-run `stats_detect_power_v6.py`: median 0.031); V2 restated against the one-null-per-model cap | §5.6, §7.2, §7.7 |
| RT3-09 | minor | applied: π₀ figures labelled 23-vs-4; the 23-vs-6 re-run pasted (size 0.036–0.070, power 1.00, 500 replicates); S0.2 target with replicates and tolerance; the null-cell size target copied into S0.2 | §5.6, §7.7, §8.1 |
| RT3-10 | minor | applied: the "re-measures f on the pilot rows" clause deleted in §5.8, the symbols table and Appendix P2; f unmeasured until the panel | §5.8, §0.T symbols, Appendix P2 |
| RT3-11 | minor | applied: `{n_runs}` slot in T13; ρ in P25 | §5.10, §5.11, §7.4 |
| RT3-12 | minor | applied: T12 gains f and the SD source; MDE sentences reworded to the 80%-power reading; priors for the two v6 general states (0.02, 0.03) with the six summing to 1.00; their operating characteristics assigned to S0.6 | §5.11, §0, §7.7, §8.1 |
| RT3-13 | minor | applied: glossary rows for FIRM / class boundary, clear answer and the 67% bar | §0 glossary |
| RT3-14 | minor | applied: topic counts in §0 line 1, the listing-order clause scoped to choice, D4's Tier-1 counts (5 Chinese, 6 US, 1 other; 3, 5, 1 lineages) | §0 |
| RT3-15 | minor | applied: the cluster-count relaxation flagged with its false-positive rate; the two scope facts (five pooled policies, the abstract item as a side row; O1 over 23 topics) stated in §0 | §7.9, §0 |
| RT3-16 | minor | applied: the Likert exception to the forcing generator stated; §3.6 names the aliased interaction | §3.2.1, §3.6 |
| RT3-17 | minor | applied: A − C = 0.56 against the class-2 bar; γ = 0.625 printed | §1.5 |
| RT3-18 | minor | applied: D5 evidence corrected (16 orderforce, 22 origin, none lacking both) | Appendix S |
| BATT-6 | rejected by the collator | §6.1 reads `gemma-3-27b-it`; pod prose uses short names, as for every pod | — |
'''
open(dst, 'w').write(s + '\n')
print('applied', len(log), 'edits ->', dst)
