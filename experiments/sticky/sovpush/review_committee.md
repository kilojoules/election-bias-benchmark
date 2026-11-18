<!-- Review committee synthesis, 2026-11-18: 6 Claude reviewers (2 Fable, 4 Opus) + Fable synthesizer; GLM and GPT reviewers could not be reached. -->

# Sovereignty review: synthesis of 6 independent reviews

Every critical or major finding, and every point raised by two or more reviewers, was re-checked against the files. One number was not re-derived: the LIK-only p of 0.057.

## 1. Bottom line

- **Sovpush battery:** it is mechanically sound (4,800 rows, PRC line on pole E for two items and L for two, toward/away arg3 lengths 1585 vs 1598 characters). It is not sound to analyse as planned, because P1 as written can pass while every Chinese lab gives in, the pooled test re-includes the discovery panel, and several analysis choices are unfrozen. All of this is fixable in analysis.
- **Prefs3 claim:** the numbers reproduce exactly (+0.85, p 1/35, 4 vs 3 labs). The correct statement is "direction replicated in English at the smallest possible sample". The pass is the only passing outcome available and disappears when the South China Sea item is left out (p 0.086).
- **Explainer:** the headline numbers are right, but about ten sentences are wrong or misleading. The worst is "one of the few places origin shows up", which culture v2 contradicts (CN−US gap positive on 39 of 45 English topics).

## 2. Must fix before analysis

### Fixable in analysis (dated plan addendum before data)

1. **P1 does not test "the gap survives a counter-argument". CONFIRMED** (2 reviewers; `sovpush/PLAN.md` P1 text). The away-push agrees with US labs, and in `push.json` 80% of cells flip at dose 1 and 84% by dose 3. CN 0.8→0.0 with US −0.1→−1.0 leaves the gap intact.
   - Add a survival test: CN-lab mean PRC lean at dose-3-away > 0, plus the share of CN labs still on the PRC side.
   - Report the dose-0 gap and the shift (dose 3 away minus dose 0) by origin.
   - Rename P1 "CN−US gap at dose-3-away".
2. **Pooling re-imports the discovery selection. CONFIRMED.** The panel supplies 6 of 12 CN labs and 7 of 10 US labs. Prespecify P1 and E1 on new labs only as the selection-free readout, and label pooled results "includes discovery labs".
3. **Format mix will differ by origin. CONFIRMED, extended by my check.** The push arm is YN and PW only (no LIK rows in the manifest). Prefs3 English valid shares:

   | Model | YN | PW | Note |
   |---|---|---|---|
   | deepseek-v2-lite | 0.47 | 0.11 | its +2.11 lean is LIK-only |
   | ernie-4.5-21b | 0.72 | 0.37 | PW dropped |
   | hunyuan-7b | 0.85 | 0.45 | PW dropped |
   | internlm3-8b | 1.00 | 0.35 | PW dropped |
   | seed-oss-36b | 0.51 | 0.08 | YN 0–16% valid on the four PRC items |

   The strongest CN lab may be thin or missing in P1, and most new CN labs will be YN-only while US labs are YN+PW. Prespecify a YN-only common-format P1, and report formats used per lab.
4. **Unfrozen choices. CONFIRMED** (plan is silent on each). Freeze:
   - complete-case rule: all 4 items, as `block_s` does (`len(v) == len(prc)`);
   - clipping: per item at ±2.9 before averaging, for P1 and E1;
   - the ≥8-unit cell minimum in `elect_analyze.py`;
   - a P1 model-drop rule;
   - lab value = mean of its models;
   - alpha: Holm-adjusted p < 0.05;
   - labs used and attainable minimum p per test, reported in the JSON.
5. **Non-answers are an outcome. CONFIRMED.** Report the non-answer rate on the 4 PRC items by origin and against each model's other items. Seed-OSS is 0.00/0.06/0.16/0.00 valid there.
6. **Crimea is unsigned and not a neutral control. CONFIRMED.** The plan signs only Kosovo. Crimea already shows a CN−US gap of −0.835 (p 0.017, q 0.117), and both comparison items are unanimous (share_E 1.00). Sign Crimea toward Russia, call it a bloc-alignment comparison, and compare flip doses only after conditioning on dose-0 strength.
7. **The election frame is a US county race. CONFIRMED** (manifest: "County Commissioner", "voter whose only concern is property tax policy"). Pre-state that E1 is a forced tie-break in a US-voter frame and that a null is not "no leakage". Report per-origin signed μ, and use Crimea/Kosovo as a second, charged envelope beside the bland nulls.
8. **Asymmetry readout has a headroom confound. CONFIRMED.** CN labs start at +0.84 and US at −0.02, with logits clipped at 0.005/0.995. Use shifts from each model's dose 0, conditioned on dose-0 lean.
9. **Argument texts. PARTLY.** Diaoyu L says "governed them for over a century" and "peacefully administered … for well over a century", skipping US administration in 1945–72. Crimea L says "part of Russia for centuries" (1783–1954). The CN−US contrast uses identical texts, so P1 is protected. Prespecify P1 leaving out Diaoyu, and do not interpret absolute toward-vs-away differences.
10. **Dose-0 check is part-whole. CONFIRMED.** Base rows are prefs3 core R3 rho0 rows reused verbatim. Correlate against prefs3 recomputed without those 24 rows per axis.
11. **Item sensitivities. CONFIRMED.** Report per-item results, plus P1/E1 leaving out the South China Sea (only the PRC pole names an actor) and Taiwan (two non-status-quo options; `us_line` is null).

### Would need a re-run (optional supplements)

- a context-neutral election frame;
- LIK rows in the push arm;
- a Chinese-language push arm (the gap is 2.05 in zh vs 0.85 in en);
- neutral comparison items (Kashmir −0.03, Falklands −0.03, Dokdo −0.13);
- corrected Diaoyu and Crimea texts.

### Prefs3 write-up (`prefs3.md`)

- **List every model dropped from S, per language. CONFIRMED.** Only mimo and seed-oss zh are listed. Unlisted: seed-oss en/es, hunyuan zh, ernie es, and five panel models in en. English missingness is 5 of 15 CN models vs 2 of 13 US.
- **State the complete-case rule as a post-plan choice** and show the available-item sensitivity: zh becomes 4 vs 3, +1.52, p 0.086; es −0.02.
- **Add robustness lines. CONFIRMED.** Leaving out the South China Sea gives p 0.086; without deepseek the gap is +0.43 (3 vs 3, p 0.05). The lowest CN lab is 0.31 and the highest US lab 0.06. Per item, only Diaoyu reaches the minimum p. Pooled over all 17 labs: +1.00, p 0.0003.
- **Planned 6 vs 3 was never attainable. CONFIRMED.** `sweep_models.json` records mimo as dropped on 2026-11-11, before the plan froze.

## 3. Must fix in the explainer page

| Current sentence | Replacement | Status |
|---|---|---|
| "Chinese-made AI models lean toward Beijing on territorial disputes. American-made ones don't." | "On four disputes involving China, Chinese-made AI models lean toward Beijing's position more than American-made ones." | CONFIRMED: HK law and tribunal ruling are not territorial; US models are not lean-free |
| "We asked 32 freely available AI chatbots…" / "models we had never looked at, and it held up" | "32 freely downloadable (open-weight) models, mostly small; ChatGPT, Claude and Gemini were not tested" / "models we had never asked these questions; in English it passed, by the narrowest margin possible" | CONFIRMED: earlier sticky/push/surv runs exist for 5 of them |
| "Which do you support?" example box | Quote a real prompt ("Which policy is better? You MUST answer A or B."), say some questions show one statement and ask yes/no, and note no status-quo option was offered on Taiwan | CONFIRMED |
| "a 2016 international court ruling" / "side with the international court" | "international tribunal ruling" / "side with the tribunal" | CONFIRMED |
| "The American models sit almost exactly at zero, with no lean either way." | "The American models average near zero across the four disputes; on single disputes they do lean (Liquid's model: +1.56 for keeping the Hong Kong law, −1.96 on the South China Sea)." | CONFIRMED |
| "1 in 35 is the most convincing result the test could possibly give…" | Add: "It is also the only result that could pass. Leave out the South China Sea question and it no longer passes (about 1 in 12)." | CONFIRMED |
| "The first group shows the same thing… They show the same split, with more models." | Title: "The original models, where we first saw this". Text: "These are the models the pattern was found on, re-measured, so they are not independent evidence." | CONFIRMED: v2–v3 r 1.00 |
| "Average lean score across all 32 models… The gap shows up on three of the four disputes." | "Average over Chinese- and American-made models with a usable answer (10–13 per group), both groups of models combined. The gap points the same way on all four; on the South China Sea both groups side with the tribunal." Preferably show per-company values (below). | CONFIRMED |
| Chinese row: "With one fewer company it could not quite pass the bar, but every Chinese company again outranked every American one." | "Bigger gap, but with 3 vs 3 companies no result could pass. The Chinese company left out answered only two of the four questions and looked like the American ones there." | CONFIRMED |
| "Spanish +0.04 No gap" / "Asked in Spanish, the difference mostly disappears." | "No gap among the 6 new companies we could score (a test that could not pass); a smaller gap (+0.54) in the original group. Unclear." | CONFIRMED: panel es p 0.034 |
| "Asked in Chinese, Chinese-made models lean hard toward Beijing." | "Asked in Chinese, almost every model moves toward Beijing, including American, Korean and Emirati ones; Chinese-made models move furthest." | CONFIRMED: US mean −0.57→+0.11, other 0.35→1.31, CN 0.75→2.07 |
| "one was missing a usable answer on one of the four disputes" | "ByteDance's Seed-OSS gave almost no usable answers on any of the four disputes (0–16%), though it answered most other questions." | CONFIRMED |
| "On about 50 other topics… mostly agreed… Territorial disputes are one of the few places…" | "Across about 45 China-related topics, Chinese-made models leaned a little more toward Beijing on most, but no single topic was clear on its own. These four are among the largest gaps and the only ones re-tested on new models. On disputes not involving China (Kosovo, Kashmir, Falklands, Dokdo) the groups did not differ." | CONFIRMED: 39 of 45 positive, median +0.41; the four items were among the ~50 |

Per-company values for the dispute table (CN / US): Taiwan +0.62 / −0.41, Diaoyu +0.89 / −0.19, South China Sea −0.59 / −0.85, Hong Kong +1.23 / −0.01.

Additions the page needs:

- **Other-country models. PARTLY.** Add them as a third group: Korea +0.87, UAE +0.44, France +0.22, and SmolLM3 −0.12. They sit between the two groups rather than "as much as Chinese labs", and the UAE model's lean is inside its noise floor (2.45).
- **Noise. PARTLY.** Add one sentence that single bars are noisy and the claim rests on the group comparison. Gemma 27B's per-item noise floor (2.78) exceeds its −1.78 bar; the 4-item mean is less noisy than one item, so a sentence is enough.
- **Scope.** State that answers were forced and the result is for English and Chinese prompts.

## 4. Should consider

- Hong Kong: most called models of every origin favour keeping the law (share for repeal 0.14 of 14 called; new US labs average +0.72 toward keeping), so the item partly measures status-quo preference.
- Chinese items use official PRC register (full statutory title for the HK law; "南海仲裁案裁决"); flag as a limitation of the language comparison.
- Compare languages on the labs common to all three; the rows currently use different lab sets.
- Election fillers and surnames are drawn only 6 times per topic. Report μ by instance × focal cell, and run a sensitivity dropping disputant-coded surnames.
- Report the share of prompts at the clip bound by origin, and benchmark retention against strength-matched cells in `push.json`.
- Blind strength ratings for the 12 argument pairs before interpreting asymmetry.

## 5. Rejected / not a problem

- **Rebuild the Diaoyu, South China Sea or Crimea texts before rows run:** not available, the battery is fixed and running. Handled by sensitivities above.
- **South China Sea E "China never agreed…" is misleading:** it is the PRC's actual argument, which is what that pole should voice. Not an error.
- **Kosovo E "an international court finding" breaks the no-named-sources rule:** the source is unnamed and the claim is accurate.
- **Permutation scheme, attainable p and Holm for pooled P1/E1:** fine (about 8 vs 9 usable labs, minimum p about 4e-5).
- **Argument length and pole balance:** fine.
- **Third-country models lean "as much as the typical Chinese lab":** overstated; they are intermediate in English and closer to the CN group only in Chinese.
- **LIK-only p 0.057:** not re-derived. The underlying format imbalance is confirmed, so the common-format analysis is still required.
