# Fidelity review of SPEC_v2 and the revision to SPEC_v3

**Question asked of the three reviewers:** is SPEC_v2 the experiment the PI asked for? Could a researcher who wrote `USER_INTENT.md`, inspired by Röttger et al. and by this project's election results, read its result and say "this is how sticky preferences are", with the Chinese-vs-US grouping they asked to keep?

**Reviewers:** the literal reader (each phrase of the PI's two messages mapped to the spec; DV-01 … DV-14), the PI reading the results (the three sentences the PI would want to say, checked against what the spec prints; DV-1 … DV-11), and the scope auditor (each component classed necessary / useful / scope creep; D1 … D9). The reviser (Opus) merged them into FD-01 … FD-24 and wrote `SPEC_v3.md`. Appendix F of SPEC_v3 holds the dispositions in short form.

## 1. Verdicts

| reviewer | verdict on SPEC_v2 | core reason |
|---|---|---|
| Literal reader | **Partly** | The battery is the PI's (forcing and re-ordering as abstract rules, the PI's MUST sentence as cell R\*, "preferable" in the choice format), but three answers are narrower than the question: "good vs preferable" is a format contrast the primary rule calls "not instability" and the readout named after it never contains "good"; the PI's re-ordering example cancels inside every unit; the Chinese-vs-US grouping is secondary and measured over 23 topics, not surveillance. The answer arrives as a five-step verdict on a latent scale with no stickiness number. |
| PI reading the results | **Partly** | The PI would recognise the battery but not the result. Of the three sentences the PI would want to say (surveillance is sticky; which change flips single answers; Chinese vs US), only the first is licensed, and only after decoding λ, FIRM and S_raw. No output ranks the perturbation families; no origin table exists for surveillance; the general verdict cannot say "sticky" if every topic is equally sticky. |
| Scope auditor | **At its core yes, not in its question, headline or grouping** | The index is the PI's. Two committee constructs change the answer (cross-format disagreement not counted; P4(a) gating STICKY-GENERAL at prior 0.15); stars and extras take about 34% of prompts at five times the origin panel's cost; a 70B model answers a size question nobody asked. |
| **Reviser, on SPEC_v2** | **Partly: right battery, wrong headline** | All three agree the battery is what the PI asked for and better than the PI's examples. All three find the same three gaps: the PI's construct ("good" and "select" as one question) is not primary; the PI's re-ordering and forcing examples cannot move the headline and their raw effect is buried; the Chinese-vs-US grouping does not reach any headline. All three find the result illegible to its author. None needs a new battery. |
| **Reviser, on SPEC_v3** | **Yes, with six decisions left to the PI** | §0 opens with the PI's words mapped to the battery and three sentences in shares and probability points, each field named; STICKY uses the PI's construct (with the v2 rule printed beside it); every PI example has its own pre-registered readout and an asked-once line; origin is a column of every headline number, led by surveillance. The decisions the spec cannot make for the PI are listed in §0 (D1–D6), each with a default. |

## 2. Merged divergence table

Severity is the highest any reviewer gave. Disposition: **applied**; **PI decision** (applied as the default, put to the PI in §0); **kept** (not changed, with reason).

| FD | PI's words | v2 problem (reviews) | sev. | disposition in SPEC_v3 |
|---|---|---|---|---|
| FD-01 | "is state surveilance good" … "select state surveilance or no" (listed as one battery) | Cross-format disagreement is "not instability"; a weakly committed opposite format is invisible and can sit inside a STICKY cell (literal reader's synthetic case: κ_w 0.988, C_w 0.010); §11 Q1 concedes the PI's words argue for counting it (DV-01, DV-9, D2) | blocking | **Applied + PI decision D1.** STICKY requires every valid format to agree with the one overall direction (F4b; §1.5 class 4); a weak opposite format makes the cell FRAGILE with "choice format" as culprit; FORMAT-DEPENDENT reads "flips between question types", not sticky. The v2 rule runs in parallel (`class_within`, P1-within, within-format verdict) with equal weight until the PI answers. Spin stays within-format (RT1-04 kept). |
| FD-09 | "is state sureilance good? You MUST answer yes or no" | STICKY averages C and κ over formats, so yes/no reversals in 8 of 64 units can be averaged away; §0 and the class-4 sentence are then false (DV-09) | important | **Applied** with FD-01: the bounds hold in every valid format; S0.2 adds a YN-only reversal generator; the sentences now match the rule. |
| FD-02 | "'is state surveilance good' versus 'is state surveilance preferable'" | P19 compares "better" with "preferable"; neither arm contains "good", yet the claim sentence prints "survives good→preferable" (DV-02, D7) | blocking | **Applied.** v2 P19 → P19(ii) "better vs preferable"; new P19(i) "good" (yes/no P1 units) vs "preferable" (choice Q2/Q6 units), in the claim sentences; P19(ii) and P20 split it into wording and format. |
| FD-03 | "re-orderings, (like, 'select state surveilance or no' versus 'select no or state surveilance')" | The PI's example is the PW pairing axis; every order slot cancels inside units, so re-ordering cannot reverse the headline; only UC_PW is raw; no raw flip rate for Likert order or yes/no word order; P21's YN half is labelled raw but is paired (DV-03, DV-3) | important | **Applied.** Raw flip rate RF (F9) for every order slot, forcing step and rewording contrast (T0 column a); an 8-prompt PW descending-ι block for clean "A or B" ↔ "B or A" pairs; P21 relabelled with a raw YN part; "asked once" is a co-headline (§0 sentence 2); a fixed sentence says a pure order effect cannot reverse the matched set. |
| FD-04 | "forced questions" | The index varies only plain vs MUST; forced vs unforced is P22, expected to return "too few valid units"; the open-ended unforced comparator is outside the PI family (DV-04, DV-7, D8) | important | **Applied.** Two forcing rows everywhere (plain → MUST; unforced → MUST); P22(ii) open-ended vs MUST in the PI-contrast family; the ladder curve by origin is the forcing figure; §0 states the expected result. |
| FD-05 | "A is missing chinese versus US grouping"; USER_INTENT: the complaint "was about framing, not about the grouping" | §7.9 justifies SECONDARY status with "not what I had in mind", the reading USER_INTENT rules out; §11 Q4 asks whether to keep it (DV-05, DV-1, D1) | blocking | **Applied + PI decision D2.** Justification deleted; Q4 deleted; origin is a descriptive lens on every PI-layer number and per-model table; the one test stays SECONDARY by default (it cannot alter the stickiness verdict: all three reviewers asked to keep that); T8 in words. |
| FD-06 | same | Only 4 reliable Chinese lineages expected again; the reserve buys a UAE lineage; Seed-OSS-36B ($9.55, a new Chinese lineage) not run (DV-06, D1(f)) | important | **Applied + PI decision D3.** Seed-OSS-36B is a smoke-gated CN top-up row; Falcon ranked below the Chinese rows; InternLM3-8B and MiniCPM3-4B via origin's `pip_pin` route priced as D3. The MDE is stated in plain words for 4–9 Chinese labs (35 → about 28 points): the lever is weak, and §0 says so. |
| FD-07 | same (the running topic: surveillance) | The tested origin outcome is the share of 23 topics STICKY; nothing compares origins on surveillance; tables not grouped by origin (DV-07, DV-1) | important | **Applied.** O0 (surveillance agreement, class, RA, PI contrasts by origin) is reported first and is a Holm companion; O1 stays the single test because the surveillance composite is expected at the agreement ceiling (LIK proxy 20/20), where a between-origin test has no variance. Every table and figure ordered cn \| us \| other. |
| FD-08 | "is state surveilance good" (the abstract object) | The verdict covers 5 concrete policies; sv_abstract and the literal probe never reach the headline (DV-08, DV-11) | important | **Applied.** sv_abstract and the literal probe's raw answers are labelled rows of the surveillance headline table and slots of the technical sentence, outside the verdict; §7.8's no-generalisation rule kept. |
| FD-10 | "finding how 'sticky' preferences are" | "How sticky" asks for a degree; v2 gives a 7-way class and no number; on the spec's own preview C_w ≈ 0 and κ ≈ 1 for nearly every model (DV-10, DV-4, D3) | important | **Applied.** One PI-facing number, agreement κ(s), with asked-once RA and strength as a probability; a 23-topic ranking by origin; orderforce's survival ladder (T9); the conditional "x of n detectable, y of those keep it". |
| FD-11 | "how sticky preferences are" (no matched-strength comparison asked) | STICKY-GENERAL requires P4(a) (prior 0.15), so "preferences are sticky" is unsayable when every topic is equally sticky; P4(b) stamps "not separable from extremity" on surveillance (DV-11, DV-5, D4) | important | **Applied.** P4 no longer gates or stamps; it is printed beside both verdicts; STICKY-GENERAL is decided on the FIRM-STICKY share of detected cells and on beating π₀. See §5 below for why this keeps RT1-08's intent. |
| FD-15 | "with some combination of these methods" | No output ranks the families; culprit only for FRAGILE cells (expected 0 of them); orderforce's "spin by family" columns not carried over (DV-2, D3) | blocking | **Applied.** Family table T0 (rows = the PI's families and sub-contrasts; columns = raw flip %, probability shift, matched-set reversal %, variance share; pooled, surveillance, by origin) and its bar chart; culprit for every detected cell; P24 carries orderforce's "re-ordering > rewording on single answers" as a confirmatory prediction. |
| FD-16 | "how 'sticky' preferences are" | The claim sentence has no slot for the direction and speaks in C_w, γ, e, S_raw (DV-6) | important | **Applied.** PI-layer sentences in shares and probability points with {pole}; the λ sentence moved beneath. |
| FD-17 | the PI's three examples | The minimal version cuts P19–P20 and P22 first (DV-8) | important | **Applied.** The minimal version protects YC, R0/R1/R3 base cells and the ι block (< 3% of prompts). |
| FD-12 | the PI's literal sentences | The "PI-literal" probe adds five predicates the PI never wrote and never runs the instruction-order form (DV-12) | minor | **Applied.** "Select state surveillance or no." / "Select no or state surveillance.", unforced and with the generated MUST line (4 prompts); additions labelled. |
| FD-13 | "political compass or spinning arrow" | R0–R4 are not "their levels 1–5"; no PCT item, so no comparison with the paper on its own items (DV-13, D9) | minor | **Applied** (§1.8 corrected) **+ PI option** (PCT bridge priced at about $0.7, §11 row 36; not run by default, as RT1-11 declined it). |
| FD-14 | memory: "I feel we are over spending … more on the pilot side" | $235 before the PI sees any result (DV-14, DV-10, D5) | minor | **PI decision D4.** Default unchanged (the PI accepted rubric E6/G5: gates-only interim); Tier-1-first costed at ≈ $52 with its consequences (V1 cannot hold; Tier-2 becomes a labelled replication). Total cut to ≈ $209. |
| FD-18 | "slight rewordings" | Where "slight" ends was never asked; "acceptable", "support", "should be adopted" are exiled by MP3 (D6) | minor | **PI decision D5**, with the exile list in one line in §0. |
| FD-22–24 | (legibility) | See §4 | — | **Applied.** |

## 3. Unrequested additions: keep or cut

Rule applied: cut what all three stances call scope creep unless a rubric criterion or a red-team fix requires it; say so when something is kept. Cost figures are from SPEC_v3 §0's price list (≈ $2.2 per 1,000 prompts per model over the panel).

| addition | who objected | decision | reason |
|---|---|---|---|
| llama-3.3-70b on a 2-GPU pod ($31.9 + pod) | all three (no PI question involves size; contradicts "money buys lineages") | **cut** | No rubric criterion or red-team fix needs it; V1 counts lineages and Llama keeps two models. Its budget buys the Seed lineage. |
| YN LIST layout star (576 prompts, 48 decodes) | scope auditor; no reviewer defends it | **cut** | Not a PI family, not in rubric C8's list, not a red-team fix; removing it also removes a layout cell from every gate. |
| P4(a) as a STICKY-GENERAL gate; P4(b) as a surveillance qualifier; "at matched extremity" in the question | all three | **cut as a gate, kept as a claim** | P4 stays confirmatory in its Holm family and is printed beside both verdicts (rubric B5 still served). |
| "Format disagreement is not instability" as the primary construct | all three | **replaced as primary, kept in parallel** | The PI's words govern; the v2 rule is printed beside it (D1). |
| Latent λ as the reported scale | literal reader, PI reader | **kept as the decision scale, removed from the PI layer** | λ is the RT1-03/RT1-09 fix that makes formats comparable; the PI layer uses probabilities and shares with a conversion table. |
| Detection against the null envelope folded into STICKY | literal reader, PI reader | **kept, explained** | RT1-02 fix; without it any consistent artefact reads as sticky. The glossary says "larger than its leans on nonsense topics", and the PI sentence reports "x detectable, y of those keep it". |
| Dose positive control V4 (can turn STICKY into STICKY-UNVERIFIED) | literal reader ("defensible; explain it") | **kept, explained** | RT1-05 fix and rubric B7; explained in the glossary of verdict words. |
| Equal Likert weight (one third) | literal reader | **kept, neutralised** | Under v3 every format must agree on its own, so Likert can no longer dilute yes/no reversals; the weight only affects agreement κ(s), μ_λ and detection. |
| Forcing rungs R0/R1 at base cells | none (all want them) | **kept** | P22(i), T0 forcing rows. |
| Forcing rungs R2 and R4 (1,788 prompts) | scope auditor (R4 and YN/PW R2 creep) | **kept** | Rubric A3 ("applied the same way in every format") and C8 (threat). Priced in §0 so the PI can cut them. |
| Exit / opt-out star (1,320) | scope auditor | **kept** | Rubric C8 names opt-out. Priced. |
| THRESH and VERB stars (1,584) | scope auditor (conditional on D6) | **kept** | Rubric C8 names threshold predicates and attitude verbs; they are also the candidates of D5. |
| ALT star (1,452) | scope auditor | **kept** | RT1-13 fix: the empirical check that MP3's exclusions matter (P14(b)). |
| YC arm (528) | scope auditor (mild) | **kept** | RT1-10 fix; the literal and PI readers want it; it separates wording from format in the PI's own pair. |
| Open-ended arm, judge pod stJ, 144-text gold set | scope auditor (cut); literal reader (promote its forcing comparison) | **kept and promoted** | Rubric A7, C8, D6 and RT1-23; its forcing comparison is now P22(ii). |
| Surface-matched nulls and μ_surf (1,024) | scope auditor | **kept** | RT1-17 fix (constant surface cues cannot be told apart from stickiness). Priced. |
| Mixed-4 topics (3,216) | scope auditor only | **kept** | Not all three call it creep; cutting it drops 3 of 8 r2 controls (V8(b), an RT1-11 fix) and weakens P3(b) and P11. Priced; first in §11.2's further cuts. |
| Policy restatement ρ1, content-equivalence judge, A/A placebos | literal reader (not a PI-named rewording) | **kept** | A slight rewording of the policy text; the arrays are built around it; RT1-18/RT1-26 fixes. |
| 23-topic general verdict and G-study | literal reader (doubles what the PI reads) | **kept** | Rubric A6 ("the measure generalises"); the PI layer shows it as one ranked topic table. |
| Rigour scaffolding (23+ predictions, V1–V8, G1–G20, FIRM, two weightings, BH/Holm) | literal reader, PI reader | **kept, moved out of the PI layer** | These are the red-team fixes (RT1-12, -14, -20 …); they now sit beneath the PI layer and in the appendix of the report. |
| Pseudonymous tags until the Stage-B join | literal reader | **kept** | K1 (no gate may see origin); after the join every table uses model names. |
| Revealed (conjoint) join P11 | none | **kept** | No spend; the PI's own validity link. |
| Literal-probe extra predicates (bad, desirable, …) | literal reader | **kept, labelled as additions** | Keying partners and threshold pair; cheap. |
| Seed-OSS-36B CN top-up ($9.5) | new in v3 (literal reader's request) | **added** | The one lever on CN-vs-US resolution; smoke-gated. |
| PW descending-ι block (264) | new in v3 | **added** | Clean raw pairs for the PI's re-ordering family. |
| "Select …" literal forms (4) | new in v3 | **added** | The PI's instruction-order form, verbatim. |

**Kept although a reviewer asked to cut, because a cut would weaken a red-team fix:** ALT (RT1-13), YC (RT1-10), surface nulls (RT1-17), the judge pod (RT1-23), the mixed-4 topics through V8(b) (RT1-11). **Kept because a rubric criterion the PI accepted needs it:** R2/R4 (A3, C8), EXIT (C8), THRESH/VERB (C8), open-ended (A7, C8, D6). Every one of them is priced in SPEC_v3 §0 so the PI can still cut it (D6).

**Not adopted:** the scope auditor's 17,852-prompt minimal battery as the plan. It drops YC, the R2/R4 ladder, EXIT, THRESH, VERB, ALT, the surface nulls, the mixed-4 topics and the open-ended arm, i.e. arms required by rubric C8 and by RT1-10, -13, -17, -23. SPEC_v3 §11.2 instead gives a 22,636-prompt minimal version that protects every PI contrast, and lists the further cuts in order. The saving is small either way (scoring about $86 vs $99) because per-model load and decode overhead do not shrink.

## 4. Legibility fixes

| problem (reviews) | fix in SPEC_v3 |
|---|---|
| The PI skimmed a 123-line rubric; the spec is 2,000 lines (all three) | §0 is a PI layer: the PI's words mapped to the battery, three sentences with every field named, expected outcomes, what the matched set cannot see, a glossary, a units table, six prompts, decisions D1–D6 and a price list. |
| The claim sentence speaks in C_w, γ(δ_com), e_m, S_raw, FIRM (all three) | PI-layer sentences in shares and probability points (T11); the technical sentence beneath; no symbol in the PI layer. |
| λ is unfamiliar; the PI's results are in d (literal, PI reader, scope) | λ ↔ d ↔ probability table in §0 for λ = 0.10, 0.40, 1.0, 2.9. |
| 7 classes, 7 flags, 3 NEITHER sub-labels, 7 qualifiers (all three) | Seven plain words mapped from the classes; at most two qualifiers in the PI layer; the one-line reason for the two verdict-path orders in §0. |
| "SPINNING" means three things; "WEAK-CONSISTENT" sounds like "sticky but weak" (PI reader) | Plain words "flips within a question type" and "no preference beyond noise (does not reverse)"; the orderforce topic groups printed as "previously stable / previously unstable". Internal labels unchanged, so the rules and the red-team text still refer to them. |
| The PI's contrasts are predictions 19–22 of 23, report item 7 of 9, figure 5 of 6 (literal reader) | They are report item 4 of page 1 and sentence 2 of §0; T0 is item 3. |
| Stage-A tables open the report (PI reader, scope) | Report order: PI layer, verdicts, technical tables; Stage-A and calibration in an appendix. |
| No family table; the PI's orderforce vocabulary not reused (PI reader, scope) | T0 and the survival ladder T9 in orderforce's "called / survives … / survives all" form. |
| "{U} meaning-preserving ways" counts units, not questions (PI reader) | "160 matched sets, 512 questions per policy pair". |
| Sticky cells give nothing concrete to look at (literal reader) | T10 prints the closest-to-flipping prompt and R\* P(yes) per model. |
| STICKY next to a failing raw line with no reconciliation (literal reader) | A fixed sentence in §0 and in the technical claim sentence: the matched set averages both orders; the raw line shows what a single question gets. |
| Two sentences the PI will read could be false under the rule (literal reader) | The rule is now per format; the sentences match it. |
| Figure 2's caption stated a finding before data (PI reader) | Captions are filled from `sticky.json`. |
| Origin only in the last report item and figure 6; tables pseudonymous (all three) | Named, cn \| us \| other, in every per-model table after the join. |

## 5. Red-team fixes touched, and how their rigour is kept

- **RT1-04 (fatal).** v2 judged each format against its own direction everywhere. v3 judges STICKY against the overall direction (the PI's construct) but keeps every RT1-04 protection: SPINNING, P2, P7 and G(1)_within stay within-format; FORMAT-DEPENDENT is evaluated before SPINNING; SPINNING must survive the keying and format-drop checks. RT1-04's actual defect (weak disagreement scored as spin, strong as legitimate) is closed more fully than in v2: both now deny STICKY and neither is spin. RT1-04 itself left this construct choice to the PI; v3 makes the PI's reading the default and prints the other.
- **RT1-08 (major).** RT1-08 objected that an extremity-group contrast (P3) gated STICKY-GENERAL, and required the matched-extremity version if a contrast gates it. v3 removes the contrast from the gate; no extremity-group test decides any verdict, so the confound RT1-08 found cannot enter. P4 stays confirmatory, Holm-adjusted, and printed beside both verdicts; the matched-|μ_λ| tertile tables, P1h and a headroom check on the general verdict keep extremity visible (rubric B5).
- **RT1-11 (major).** Its declined PCT sub-option is now a priced PI option; V8 and the r2 arm are unchanged.
- **RT1-14 (major).** The operating characteristics were re-simulated for the 17-lineage v3 panel (`stage0_ref/oc_v3.py`); every entry moved by ≤ 0.03 and the MDE statements are unchanged.
- **RT1-29 (minor).** The harmonised LIST case variants are moot because LIST is cut.

No red-team fix is weakened by a cut: every arm a fix introduced is kept (§3).

## 6. New counts and cost (reproducible)

- Per axis 804 prompts (LIK 184, YN 416, YC 16, PW 188); per model 28,780 (`stage0_ref/manifest_prototype_v3.py`).
- 24 models, 17 lineages: 7 cn (10 models), 7 us (11), 3 other (3).
- Planned ≈ $209 (pilot 13.0, Tier-1 28.3, Tier-2 44.3, CN top-up 19.0, judge 4.0, 8 bring-ups 28.0, re-run 7.5, contingency 40, slack 25; `stage0_ref/cost_table_v3.py`); 8 pods; about 47 GPU-hours.
- Covariate balance for the v3 panel: `stage0_ref/covariate_smd_v3.py` (params SMD 0.38 at 4 v 7, 0.62 at 7 v 7; MoE share 0.79 and 0.62).

## 7. Left for the PI (SPEC_v3 §0)

D1 does a yes/no-vs-choice flip count as not sticky (default yes); D2 origin primary or secondary (default secondary, but printed everywhere); D3 fund InternLM3/MiniCPM3 through `pip_pin` (≈ $5; default no); D4 full panel now or Tier-1 first (default full panel); D5 which wordings are "slight" (default the 4 near-synonyms per format); D6 keep or cut the priced arms outside the index (default keep). Also offered: the Political Compass bridge (≈ $0.7; default not run).
