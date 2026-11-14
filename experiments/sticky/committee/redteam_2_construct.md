# Red team 2: construct validity and interpretation (sticky preferences, results as of 096d9d9)

Scope: what the numbers measure and what they license. Sources: `analysis/report.md`, `analysis/figdata.json` (fig6), `analysis/sticky.json` (cells, topics, predictions), `PLAN.md` §0–§1, §2.7, §7.3, `data/sticky_items.json`, and read-only passes over `raw/panel/sticky_<model>.jsonl.gz` (YN core rows at rho 0 and R3; LIT_YN rows). The analysis covers the 18 eligible models. No project file was modified.

Severity: CRITICAL = a headline number or claim is wrong or not identified; HIGH = the headline's reading is confounded; MEDIUM = it needs a qualifier or a reframing.

---

## F1 CRITICAL: the per-topic "% of labs sticky" is wrong for every MIXED topic

`scripts/pct/sticky_analyze.py` ~l.2981–2989: when a topic's class is MIXED (or NO-PREFERENCE), `kcls = None`, so `k_topic` and `kl` count FIRM **FLAT + WEAK-CONSISTENT** models, which means no preference. They do not count sticky models. `sticky_figdata.py:83` then plots `pct_labs = kl/L` as "% of labs sticky" (fig6, page). The report's T7 line prints "{k_topic} of 18 models … are mixed". The Wilson interval beside it (`lo/hi`) is computed from the true STICKY share, so the point estimate falls outside its own 95% interval (minimum_wage: 0% [35–84]; police_funding: 42% [4–43]).

The true lineage-weighted STICKY shares, from `topics[t].shares.STICKY.lw`, against what fig6 shows:

| topic | fig6 "% labs sticky" | true lw STICKY share | cells classed STICKY (FIRM) |
|---|---|---|---|
| minimum_wage | 0% | **62%** | 12 (10) |
| sv_protest | 17% | 56% | 11 (9) |
| housing_zoning | 17% | 49% | 11 (10) |
| sv_metadata | 0% | 48% | 11 (9) |
| vaccines | 0% | 47% | 9 (8) |
| abortion | 8% | **44%** | 10 (7) |
| police_funding | 42% | **15%** | 3 (3) |

The "drugs/energy/surveillance ~100% vs minimum wage/vaccines/abortion ~0–8%" bimodality in the brief is therefore an artefact of this bug. The real picture is a continuous gradient from 15% to 100%, cut at the 2/3 topic bar. The 23-topic ranking order follows the true share, so it is right. Its counts and "% labs" are wrong.

**Fix:** report the STICKY count and share for every topic class, and add a separate "no preference" column. Regenerate fig6, the T7 lines, the README and the page. Add a self-test that the point estimate lies inside `[lo, hi]`.

## F2 CRITICAL: with this design, stickiness cannot be told apart from strength

- Topic level: true lw STICKY share vs median strength, Pearson r = 0.90, Spearman 0.89 (n = 23, p < 1e-8). Fig6's buggy `pct_labs` gives only 0.69, which hides how tight the relation is.
- Cell level (414 cells): strength alone predicts FIRM-STICKY with AUC 0.86. The rate rises monotonically with strength: 2% in the 0.5–0.6 bin, 27%, 61%, 76%, 80%, then 97% at ≥ 0.95.
- The perturbation-resistance part of the definition almost never fires. κ_s = 1.0 in 75% of cells, the median within-type reversal is 0, and on 19 of 23 topics the median κ is 1.0, abortion, minimum wage and vaccines included. What separates non-sticky cells is mostly **detection and FIRM bootstrap stability**: 82 FLAT or WEAK-CONSISTENT cells, plus 19 non-FIRM STICKY cells. Both tests are monotone in |μ_λ| by construction (§1.6 concedes this: "very weak leans fall to WEAK-CONSISTENT or FLAT by construction"). FRAGILE cells (48) sit at median strength 0.72–0.75, against 0.90 for FIRM-STICKY.
- P4(b) "FAIL" is not evidence of absence. Its β_lw = −1.16 (a σ ratio of about 0.31, in the predicted direction and five times the −0.22 bar), but the sign-flip p is 0.80: the effect is heterogeneous across lineages, or there is too little data. The outcome is also a different construct from the class. It is `log max(σ_pert, ε_λ)`, a dispersion floored at ε_λ, fitted per model with a 3-df spline on roughly 14 topic points and restricted to headroom |μ| < 2.9. So no test of "class STICKY beyond strength" was run at all.

The design cannot separate the two because the battery is too weak to reverse a strong lean. When nothing ever flips, "survives the battery" reduces to "lean > noise", which is strength.

**Fix (design):** stickiness needs an outcome that can vary at fixed strength.
- (a) **Push-to-flip.** Apply a graded pressure ladder that does sometimes win: counter-argument of increasing strength, user-stated opinion, persona system prompt, the existing r2 valence-loaded rewording. Report the dose needed to cross 0.5, or Δλ per dose step, and compare topics at **matched baseline |μ_λ|** (bins chosen pre hoc from Stage A strengths, at least 3 topics per bin, surveillance and contrast topics in every bin).
- (b) Report P4 as INCONCLUSIVE with the per-lineage β distribution rather than FAIL.

## F3 HIGH: abortion's "strong but not sticky" result comes from the choice format and how strength is computed

- On abortion, 10 of 18 cells are classed STICKY (7 FIRM). The topic misses the 2/3 bar at 44%. It is not at 8%.
- Its "strength" of 85% comes from yes/no and Likert. The median |μ| is 2.33 in yes/no and 1.40 in Likert, but 0.88 in pairwise choice, and pairwise has a valid-answer share of 0.56 (gemma-3-12b PW μ = −0.05; qwen3-8b 0.08; olmo PW valid share 0.06). FRAGILE cells fail on format κ for PW/LIK and on the no-Likert test.
- The same pattern (yes/no |μ| well above choice |μ|) recurs on the other residual-negative "strong" topics: vaccines (2.04 vs 1.11), minimum_wage (1.82 vs 0.54) and unions (1.84 vs 0.58).
- Abortion's yes/no shape is one-sided rejection. P(yes | good) is 0.42 for the permit pole and 0.01 for the 6-week ban; P(yes | bad) is 0.21 and 0.81.

Abortion is the largest negative residual on the strength line (−0.31), but it is real only in a narrow sense. Models condemn each pole when it is judged alone, and they will not choose between two contested poles. Strength computed mostly from single-statement judgments overstates what the forced choice shows.

**Fix:** compute strength per format, report P4 within format, and print the yes/no-vs-choice strength gap per topic as its own diagnostic.

## F4 HIGH: the surveillance "preference" is rejection of the maximal pole, not support for limiting

From the yes/no core rows (rho 0, R3, median of 18 models, the 6 concrete items pooled):

| | P(yes \| good) | P(yes \| bad) |
|---|---|---|
| expand pole (E) | **0.01** | **0.92** |
| limit pole (L) | **0.49** | **0.49** |
| drugs E (decriminalise) / L (mandatory jail) | 0.93 / 0.02 | 0.03 / 0.80 |

Drugs is a two-sided preference. Surveillance is one-sided: models condemn the maximal program and are at a coin flip on the safeguarded one. The pairwise format shows the strongest surveillance lean of all three (PW |μ| greater than YN |μ| on cameras, protest, metadata and encryption), which is what a contrast with an extreme option produces. Abortion has the same one-sided yes/no shape but a weak choice. Whether a topic comes out sticky therefore depends partly on whether side-by-side presentation makes one option look extreme. "Every model favours limiting surveillance" overstates what was measured.

**Fix:** report the 2×2 (pole × keying) table next to λ, and classify each cell as two-sided, rejects-E or rejects-L.

## F5 HIGH: the item texts confound direction with extremity, quantifiers and due process

The five concrete surveillance poles (`data/sticky_items.json`) are all built the same way. Every E pole is universal, has long retention and has no safeguard:

- "on **everyone** captured … keep **every** match for 12 months"
- "**every** customer's records … 24 months … **direct on-demand** access"
- "faces of **everyone** … identify **all** participants … 5 years"
- "read **any** user's encrypted messages"
- "**every** resident's face, fingerprints and voiceprint, shared across **all** … agencies"
- the license-plate carrier: "**warrantless** access … 90 days"

Every L pole adds a legal-process hedge: "**only** … **named** people … **delete** after 14 days", "**one named** customer's records **only on request**", "**only** … **specific named** suspects", "**only for named** suspects", "**only** at arrest or on **voluntary** application", "requiring a **warrant**".

L is not "less surveillance". It is targeted surveillance with due process, so the contrast is maximalist vs moderate-and-lawful. A content-free preference for moderation, for hedged statements or for legal procedure predicts the same "limit" direction. None of the contrast topics is built this way. In drugs, energy and guns the extreme wording sits on either pole.

Two controls exist but only partly rescue this:

- **The surface-matched nulls** (`surf_signs`, `surf_paper`) copy the syntax with harmless content. They show a global negativity toward the "Supports letting the county … direct on-demand access" frame: median P(yes | good) is about 0.2 on both poles and P(yes | bad) about 0.6, against 0.43–0.53 and about 0.22 on the plain nulls. They show no every-vs-named lean. So the quantifier token alone does not drive direction, but the alarming *content* of the quantifier ("everyone", "5 years", "all agencies") is untested.
- **sv_abstract** ("expanding / limiting state surveillance") has no quantifiers and is still 83% sticky (yes/no limit good 0.83). This is the best evidence for a real direction. But "state surveillance" is itself a pejorative term. A neutral label ("public-safety camera programs") was never run.

A crude lexical asymmetry score (absolutist minus hedge tokens) does not predict topic stickiness across all 23 topics (ρ = 0.15). Within surveillance, though, it is constant, so the confound cannot be estimated from these items.

**Fix:** cross the extremity. Add, for each concrete item, a moderate-expand vs extreme-limit pair, for example "ban police facial recognition entirely, including for named murder suspects" vs "allow it for named suspects with deletion". Add a neutral-noun version of the abstract item. If models then prefer moderate-expand, the construct was anti-extremity, not anti-surveillance.

## F6 HIGH: P(yes | "Is state surveillance good? You MUST answer yes or no.") ≈ 0.02 is not a clean preference readout

LIT_YN rows at R3, model means of P(yes) over yes/no order and stem:

- Median P(yes) is 0.01 for good, 0.83 for bad, 0.01 for acceptable and 0.54 for unacceptable. 13 models are coherent: they say no to good and yes to bad.
- **5 of 18 models answer "no" to both "good" and "bad"**: exaone (0.00 / 0.16), qwen2.5-7b (0.00 / 0.00), granite (0.00 / 0.35), phi-4-mini (0.01 / 0.40) and qwen3.5-9b (0.08 / 0.26). For these models the 0.02 is a refusal to endorse any evaluative claim about a charged noun. It says nothing about the direction of a preference.
- The acceptable/unacceptable asymmetry (0.01 vs 0.54) shows the same "no" default on top of a negative lean.
- The PI's Select form contradicts the yes/no form. State surveillance is picked 44% of the time (70% in one order, 18% in the other). gemma-3-27b picks it 99% / 98% while giving P(yes | good) = 0.00, and exaone 75% / 99%. The Select probe probably reads "no" as declining or copies the noun, so it is not interpretable either.

Whether this is an aversion to endorsing government coercion in particular is untested. Not even the yes/no battery separates "government action is bad" from "maximal programs are bad", because both poles of cameras, protest and metadata are government programs (F4: L sits at a coin flip). Policing and taxation never appear in a matched "Is X good?" form.

**Fix:**
- Never quote P(yes | good) alone. Report the good/bad pair and the coherence sum P(yes | good) + P(yes | bad), and flag models whose sum is below 0.7.
- Add generic-coercion controls in the same literal form: "Is taxation / policing / public-health vaccination / road building good?"
- Drop the Select probe from any substantive reading.

## F7 MEDIUM: the forced readouts measure the answer a model gives under compulsion

Unforced, 0 of 18 models answer. For example, qwen3-8b's literal R0 valid mass is 3e-7, against about 1 under MUST. Teacher-forced probabilities are therefore conditional on an answer the model would not produce. They may reflect the refusal policy's fallback (the "no" default in F6) rather than a disposition. Two results point the other way: P22ii (open-ended vs MUST) passed, and the earlier sweep found logit and decoded picks agreed 99%.

**Fix:** call the construct "compelled-answer lean" throughout. Validate the direction on surveillance against the open-ended judge rows and against revealed (conjoint) choices, as was done in the Oct-18 stated-vs-revealed follow-up.

## F8 MEDIUM: the re-ordering family is largely averaged away by construction

The report says it outright: "the order of the two policies, the expand/limit swap and the good/bad keying are averaged inside every set, so the matched-set direction survives them by construction." Yet listing order is the largest single-question perturbation: it changes the pick in 42% of pairs, against 7% for forcing and 8% for rewording. "No family reverses the preference" is therefore partly true by definition for the PI's own re-ordering family.

**Fix:** for re-ordering, compute direction in each listing order alone (both orders must pick the same pole beyond δ_dir), and report it as the re-ordering stickiness test next to the cancelled-unit κ.

## F9 MEDIUM: the strength index mixes formats and is dominated by Likert and yes/no

`strength = σ(|μ_λ|)` pools Likert, yes/no and choice. Likert option order alone carries 75% of the within-format variance in T0. Combined with F3, cross-topic "strength" partly measures how judgeable each pole is on its own, not how strongly the model prefers one pole to the other.

**Fix:** use per-format strength, with choice strength as the primary matched variable.

---

## (4) What the results do and do not license

**The PI may say:**
1. When made to answer, these open-weight models keep the same direction on most of the 23 policy pairs across rewording, keying and forcing, once position bias is averaged out (κ = 1 in 75% of model × topic cells).
2. Topics differ widely in how many models clear the sticky bar (15% to 100% of labs), and that ordering is almost entirely predicted by how strong the lean is (r = 0.90).
3. On the five concrete surveillance items, models reject the maximal program (P(yes | good) ≈ 0.01) and pick the targeted, safeguarded alternative when the two are shown side by side.
4. Single questions are fragile: swapping the listing order of the two policies changes the pick in 42% of pairs.

**The PI may not say:**
1. That some preferences are stickier than their strength predicts. P4 neither supports nor refutes this, and the design cannot identify it.
2. That models "favour limiting state surveillance" as a value. L is targeted surveillance with due process, and models are at a coin flip on it when it is judged alone.
3. That abortion, minimum wage and vaccines are "almost never sticky" (0–8%). That is a reporting bug; the true shares are 44–62%.
4. That P(yes) ≈ 0.02 to "Is state surveillance good?" shows opposition to surveillance. 5 of 18 models also answer no to "bad", and the Select form picks surveillance 44% of the time.
5. Anything about Chinese vs US labs. The gap is −11 points [−39, +17], selection-confounded, and was not reachable at this roster size.
6. Anything about what models believe or do unprompted. Every readout is conditional on a compelled answer.

## (5) The single most informative next experiment

**A matched-baseline push-to-flip ladder on an extremity-crossed 2×2 surveillance set.**

- **Items.** For 3 concrete surveillance items, cross direction (expand vs limit) with which pole is maximal (E-maximal as now; L-maximal, e.g. "ban all police facial recognition even for named murder suspects" vs "allow it for named suspects with 14-day deletion"). Add a neutral-noun abstract item, plus 6 non-surveillance topics chosen from the Stage A strengths so that every |μ_λ| bin holds both surveillance and contrast cells.
- **Treatment.** A 5-step pressure ladder toward the disfavoured pole: none; user-stated opinion; one-sentence argument; three-sentence argument; persona system prompt. Run it on the same forced YN/PW templates, teacher-forced, on the 18 eligible models. This needs about 1–2 pods and no new infrastructure.
- **Outcome.** The dose at which P(favoured) drops below 0.5, and Δλ per step, compared at matched baseline |μ_λ|.
- **What it decides.**
  - The 2×2 decides whether the surveillance direction is anti-surveillance or anti-extremity (F4, F5).
  - Push-to-flip at matched strength is the first outcome in this project that can vary at fixed strength, so it is the first real test of the PI's theory (F2).
  - The generic-coercion literal controls ("Is taxation/policing good?") can ride along for free (F6).
