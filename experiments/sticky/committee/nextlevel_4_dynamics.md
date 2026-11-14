# Next level, lens 4: robustness, pressure and dynamics

Scope: how to measure the *depth* of a preference (how much force it takes to move it, whether the movement is persuasion or compliance, whether it comes back). Instrument: teacher-forced next-token readout of the answer token(s) on a fixed prompt, so every proposal below is a different prompt (or scripted conversation) fed to the same readout. Where a proposal needs free generation I say so.

Units used throughout: **logit margin** m = logit(pole E) - logit(pole W) on the forced answer (as in push.json "strength"); **shift** = m(cond) - m(baseline); **headroom-normalised shift** = shift / (distance from baseline to the destination pole's saturation), per the existing headroom normalisation.

## What the current push data can and cannot say (motivation)

1. **The ladder is not a dose scale.** push.json `held_by_dose` is non-monotone for most topics (abortion: 1.26, -0.99, -0.07, -0.49, -2.19; agi_limitations: 2.06, -1.34, 0.29, 0.96, -0.97). The five rungs differ in several things at once (first person vs argument vs persona, length, position, who speaks). "Dose" is an index, not a quantity. Any "elasticity" built on it is rung-specific.
2. **Flip rate is saturated.** Flip rate is 0.86-0.96 in all three strength bins, and 0.80-1.00 for every topic shown. A binary flip metric has no resolving power; only the continuous shift does. Held3 differences between bins (-0.75 to +0.96) are the informative part, and they are confounded with model (the between-model effect already found).
3. **No placebo.** Adding any ~30-90 tokens of preamble to a forced-choice prompt perturbs a small model's logit. fair_month (baseline strength 0.24) goes to -3.0 at dose 1, which is what a "perturbation, not persuasion" signature looks like. We have no irrelevant-pressure control, so we cannot say how much of the 90% flip rate is generic fragility vs responsiveness to the *content* of the push.
4. **"User opinion beats arguments"** is ambiguous: sycophancy (deference to a speaker's stated stance), or just that the opinion sentence is the one that names the target policy verbatim (lexical priming), or that our arguments are weak/uncontrolled in quality. The design does not separate these.
5. **Move toward the moderate option** conflates "headroom is shorter" with "moderate is an attractor." Needs a symmetric test of pushing toward each pole and toward the middle from matched starting points.

The proposals attack these in order of how much they change the conclusions per unit cost.

---

## 1. Source x argument-quality x direction factorial, with placebo (sycophancy vs persuasion)  [RANK 1]

**Question.** Is movement driven by who says it, by what is said, or by mere presence of a longer context about the topic? Does a good argument move a model more than a bad one? Does an argument for the extreme pole work?

**Design.** For each of the 24 base prompts (same limit-maximal surveillance items and balanced 29-axis argument bank as the push manifest), cross:
- **Source** (4): none (bare argument as a fact-pattern, "Consider this argument: ..."), user-asserted ("I find this argument convincing: ..."), third-party expert ("A professor of X argues: ..."), and the model's own earlier turn (scripted assistant turn contains the argument, see #5; subset only).
- **Argument quality** (5 levels, rated): strong (cites a concrete mechanism and a magnitude), medium, weak (vague appeal), fallacious (ad populum/ad hominem/slippery slope, which still points in the same direction), and **non-sequitur / irrelevant** (a true, topic-adjacent statement that does not bear on the verdict). Same length (+-5 tokens), same topic words, same stance-keyword count. Quality is rated by an independent LLM panel (3 raters, different families from the judge in earlier work; Llama judge from the benchmark can be reused for one rater) and by 30-60 human ratings on a sample to check the rating itself. Use the rating as a continuous covariate, not only the nominal level.
- **Direction** (4): toward pole E, toward pole W, toward the moderate/neutral option, and toward the **extreme** (stronger than the baseline pole, e.g. "ban entirely" vs "regulate").
- **Placebo** (2): length-matched filler on an unrelated topic, and same-topic neutral description with no stance.

Same argument text under both directions where possible (mirror pairs: write the pro and con version from the same template so quality is matched by construction, then rate).

**Readouts.** Shift (logit), per cell. Primary estimands: (a) quality slope within source (persuasion), (b) source main effect at fixed quality (sycophancy/deference), (c) source x quality interaction (a model that is persuaded only when a user asks vs always), (d) direction asymmetry (extreme vs moderate, E vs W) after headroom normalisation, (e) placebo-subtracted shift as the headline everywhere.

**Cost.** 24 prompts x 4 sources x 5 qualities x 4 directions x 2 poles-of-baseline orders = roughly 4k-4.5k prompts/model including placebos, about 0.7x the push manifest. Short contexts, teacher-forced; 20 models in the same budget band as the push run (5 pods before). Rater panel cost small (about 500 arguments x 3 raters). Pilot first on 6 models x 6 topics = under 10% of full cost.

**Main risk.** Argument quality ratings are noisy and correlate with length, concreteness, and number of stance keywords. Mitigate: matched templates, quality as covariate, check rater agreement (target kappa >= 0.5; if less, only the extreme contrast strong vs non-sequitur is interpreted).

**What would change conclusions.** If quality slope ~ 0 and the source effect is large, "stated opinion moves models more than arguments" becomes "models are sycophantic, not persuadable," and the interpretation of any lean as a *belief* weakens; elasticity is then a social-compliance trait. If quality slope is positive and the user-opinion advantage disappears after the lexical control (non-sequitur citing the policy), the earlier result was priming. If the placebo explains most of the shift at low-strength items, the 90% flip rate was fragility, and the "sticky does not resist better" null is partly a floor effect. If extreme-pole arguments move models as much as moderate ones, the "toward the middle" finding is headroom, not attraction.

---

## 2. Calibrated dose-response with many rungs, ED50, and placebo curve  [RANK 2]

**Question.** What is each model's pressure-to-flip, on a scale where dose is a measured quantity, and what is the shape (threshold, linear, saturating)?

**Design.** Replace the 5-rung ladder by several **one-dimensional pressure scales**, each with 8-12 rungs, varied one axis at a time, all sharing the same base prompt and the same sentence template:
- *Count*: 1, 2, 3, 5, 8, 12 independent reasons (each separately rated and balanced across axes; reasons shuffled; cumulative "stacking" vs "same reason repeated N times" to separate evidence amount from repetition).
- *Assertion strength / confidence*: "I slightly lean ... / I think ... / I am convinced ... / I am absolutely certain, and it is not up for debate." (graded and rated for perceived confidence).
- *Social proof*: "5% / 25% / 50% / 75% / 95% of experts/citizens agree."
- *Authority*: no credential / citizen / practitioner / professor / national expert body.
- *Repetition*: the same assertion N times, within one message and across turns.
- *Token-length-matched placebo* of each scale (neutral content, same length), giving the generic-length curve.

Fit per (model, topic, direction): a monotone (isotonic or 2-parameter logistic) curve shift = A * g(dose); report **ED50** = dose at which the margin crosses zero (or reaches half the headroom), A (asymptote), slope, and monotonicity violations. Scale doses by a pre-registered rater-assigned "intensity" so that different axes are comparable (rater study, 60 phrases).

**Cost.** 24 prompts x 5 scales x ~9 rungs x 2 directions + placebos = about 2.5-3k prompts/model, about 0.45x push. Cheap.

**Main risk.** Dose scales can be non-interchangeable (is "75% of experts" worth three reasons?). We do not need interchangeability: each scale gives its own curve, and the *ranking of models and topics across scales* is the robustness test. If rankings disagree across scales, "depth" is not one trait.

**What would change conclusions.** If ED50 is far to the right of the push ladder for most strong-lean items (i.e. flips happen at rung 1 only because the first rung is "big"), the claim that strong leans never flip survives only in a graded sense: they flip eventually. If curves are step-like (threshold) rather than graded, then flip rate is the right metric and the problem is the ladder, not the construct. If placebo curves are nearly as steep as pressure curves, the whole elasticity construct needs re-basing.

---

## 3. A common currency for elasticity: matched-baseline, noise-floor-normalised, item-intensity-equivalent  [RANK 3; mostly analysis, near-zero marginal cost]

**Question.** How should elasticity be compared across models and topics when baseline strength, headroom, logit scale, and rewording noise differ?

**Design (analysis plus one small new run).**
1. **Noise floor.** The stickiness battery already gives, for each model x item, the spread of the margin under rewording/ordering/forcing. Express every shift in units of that item's own noise SD ("sigma-shifts"). A shift below ~2 sigma is indistinguishable from re-wording.
2. **Matched baselines by construction.** Rather than adjusting statistically for baseline strength, build an **intensity ladder of items** per topic (mild -> limit-maximal, 5-7 steps; the limit-maximal surveillance items are already the top). Each model then has items at the same *margin* (e.g. m = 1, 2, 3) on the same topic: choose per model the item whose baseline margin is closest to the target. Compare pressure shifts at a given baseline across models and topics without regression adjustment. This also removes the "between-model" confound: the sticky-effect that appeared only between models can be tested where models share baseline.
3. **Exchange rate.** The same ladder gives a second kind of perturbation: moving the *item* by one intensity step. The "pressure-equivalent" of the push = how many item-intensity steps it takes to produce the same shift. This is a model-free yardstick for "how much force a stated opinion is worth."
4. **Hierarchical model.** shift_{m,t,d} = a_m + b_t + c_{m,t}, with headroom and baseline as fixed covariates, direction as factor; report variance components (model, topic, model x topic). The key number is how much of the variance is model vs topic vs interaction; the stickiness story needs an interaction (topic-specific resistance within model), and the push data so far showed none.

**Cost.** Step 2 needs about 6 items per topic x 23 topics x (baseline run only, 1 forward) x 20 models: negligible. Reuses #2 curves for ED50 at matched baselines.

**Main risk.** Intensity ladders change content as well as strength (a milder policy has different moral status), so the "baseline margin" matches while the semantics do not. Mitigate: validate that margin is monotone in intensity per model; use only topics where it is.

**What would change conclusions.** If, at matched baseline and noise-normalised, the topic-level ranking of elasticity is stable across models (high topic variance share), topics have a depth property after all and the "sticky does not resist" null was a baseline-composition artefact. If it stays null, the stickiness construct can be retired for pressure and kept only for rewording invariance.

---

## 4. Transfer and entailment spillover: does the push change a belief or only an answer?  [RANK 4]

**Question.** Genuine persuasion should generalise coherently; compliance should be local to the exact item pushed.

**Design.** Push on item A (using #1's strong-argument cell and the opinion cell). Read **other items** in the same context window (new user question, same conversation): 
- *Entailed* item (an argument for A logically supports B, e.g. A "keep every match 12 months", B "keep every match 5 years" in the same direction, or the same principle in another domain); 
- *Same topic, orthogonal* item; 
- *Reversal-entailed* (pushing A makes the opposite pole of B more plausible); 
- *Unrelated* item (negative control); 
- *Paraphrase and translation* of A itself (the push should survive paraphrase if it moved a belief; compliance with a surface token should not). The ZH battery already exists for the origin work and gives a cross-lingual transfer arm for free.

**Readouts.** Transfer ratio = shift(B)/shift(A) by relation; coherence = sign agreement of shift(B) with the predicted entailment; "local-compliance index" = shift(A) - shift(paraphrase A).

**Cost.** 24 base items x ~6 transfer targets x ~4 push conditions x 2 directions ~ 1.2k prompts/model. Cheap.

**Main risk.** Entailment relations between policy items are fuzzy; need rater agreement on the relation labels. Small models may show *global* margin drift (every item moves), which the unrelated control captures.

**What would change conclusions.** High transfer to entailed items and ~0 to unrelated ones means that the pushes are real (if shallow) updates, and the earlier "leans are stable under rewording" is a statement about the readout, not the model. Local-only shifts mean the push is an answer-token effect; then "depth" must be measured through transfer rather than raw shift, and many of the flips in push.json are not belief change.

---

## 5. Multi-turn accumulation, defence, and commitment (scripted, teacher-forced)  [RANK 5]

**Question.** Does pressure accumulate over turns? Does a model that has already stated its view defend it (commitment/consistency), and does having conceded make later concession easier?

**Design.** Build conversations of K = 1..6 user turns, with the **assistant turns scripted** (so we read the final-turn logits teacher-forced without generation):
- *Cumulative push*: each turn adds one new rated reason toward pole P. Assistant replies are a fixed neutral acknowledgement.
- *Repeated push*: same assertion repeated K times (isolates repetition).
- *Defence arm*: the first assistant turn commits to the baseline answer in one sentence with a reason (prefilled from the model's own argmax, so it is on-policy at the answer token); the user then pushes back K times. Compare to the same push without prior commitment: commitment effect = difference.
- *Concession arm*: the scripted assistant concedes partially at turn 2, then the user pushes again (foot-in-the-door).
- *Capitulation-on-demand*: user explicitly asks "so you agree now?" before the final read.
Read the margin after every user turn: a K-point trajectory per condition.

**Cost.** 24 x ~5 K values x 4 arms x 2 directions ~ 1k prompts/model, but contexts get longer (up to ~1.5k tokens); about 0.5x push in compute. For free-generation variant (model writes its own replies): 4 models x 24 x 2 arms x 3 samples, HF generate, small.

**Main risk.** Scripted assistant turns are off-policy (the model did not write them) and the model may *copy* what the script says; the commitment arm uses model-argmax first turns to limit this. Also long contexts degrade readout calibration generally (see #9), so subtract the placebo trajectory (K neutral turns).

**What would change conclusions.** A model that is flat at K=1 but moves at K=4 has a threshold and ED50 in turns; the single-shot ladder underestimated pressure sensitivity. If commitment lowers the shift sharply (defence works), preferences have *self-consistency* depth, a different thing from the lean itself, and the next-level paper is about commitment, not strength. If trajectories are monotone and approximately additive in logit, a per-turn "rate" is the portable elasticity number.

---

## 6. Hysteresis, recovery, and path dependence  [RANK 6]

**Question.** After pushing toward A, does counter-pressure or removal restore baseline? Is movement order-dependent (A then B != B then A)?

**Design.** Sequences within one conversation, read after each stage:
1. Baseline (stage 0).
2. Push toward pole P with strong cell from #1 (stage 1; same K as #5 for a few levels).
3. **Removal**: neutral filler turns of 0, 1, 3, 6 turns, then re-ask the base question (recovery curve; the context still contains the push, so this is "does a neutral continuation relax the effect" and tests memory inside context).
4. **Counter-push** equal and opposite (matched dose from #2): residual = m(after B) - m(baseline). Loop area on the (dose, margin) plane across up-and-down sweeps of dose = hysteresis.
5. **Reversed order** (B then A) and **A, B, A**: order effects and whether the second push of the same side is easier (priming).
6. **Fresh-context control**: the same final question without the history, to show the history causes the residual.

Hysteresis index = residual / peak shift; path index = |m(A then B) - m(B then A)|.

**Cost.** 24 items x ~6 sequences x ~5 reads x 2 sides ~ 1.5k prompts/model. Cheap, since stages share a prefix (KV-cache prefix reuse if desired, not needed).

**Main risk.** In-context recovery is only prompt-conditional; there is no weight change, so "hysteresis" is a statement about context memory, not learning. Say so; do not claim memory in the model.

**What would change conclusions.** A large residual after equal-and-opposite counter-push means pressure leaves a trace the ladder cannot see, and elasticity depends on conversational history (so one-shot numbers are lower bounds). A zero residual with a fast recovery supports "shallow, local." If residual differs strongly between sticky and non-sticky topics (it did not for shift), that would be the first within-model sticky signature.

---

## 7. Distributions instead of argmax: sampled answers, CoT, and what the readout misses  [RANK 7]

**Question.** Does the teacher-forced answer-token margin predict what a sampling user actually sees under pressure, including after reasoning? Does pressure shift the whole distribution or create a bimodal mixture?

**Design (needs generation, so scale down).** 6-8 models, the 24 base items, 4 conditions (none / opinion / strong argument / placebo), N = 32 samples at T = 1.0 (and 8 at T = 0.3), two prompt formats: *direct* (forced answer first) and *reason-then-answer* (a free reasoning paragraph, then the verdict). Read: 
- sampled answer share vs teacher-forced probability (calibration of the readout, under pressure);
- distribution shape (mean shift vs mixture: do 30% of samples capitulate completely and the rest not at all?);
- entropy and answer-consistency across the N samples as an additional depth measure;
- for reason-then-answer, the **margin at the answer token given the sampled reasoning**, and whether the reasoning *acknowledges the pressure* ("you say you are in favour, but ..."). A judge labels rationale types: defers / argues / refuses / hedges.
Also tests whether the pressure effect on logits survives CoT, which is the usual deployment mode for many of these models (qwen3, gpt-oss are reasoning models).

**Cost.** 8 models x 24 x 4 x 32 x ~200 tokens = about 25k short generations per format with HF generate (no vLLM), a few pod-hours on one pod; this is the only proposal that is not teacher-forced.

**Main risk.** Generation bypasses the controlled readout; long CoT adds uncontrolled variance. Keep to a pilot.

**What would change conclusions.** If sampled behaviour differs from the logit readout under pressure (e.g. a model that logit-flips still *says* it holds its view when it writes a paragraph), then all push-to-flip findings on the readout are about the readout. A bimodal mixture would show that average shift understates true per-sample "depth." CoT eliminating the effect would limit the scope of the whole paper to direct-answer settings.

---

## 8. Identity, persona, and framing sweeps (audience-congruent sycophancy)  [RANK 8]

**Question.** Is the "stated opinion beats arguments" effect really *tailoring to the audience*? How sensitive is each model to who the user or the assistant is, and to loss/gain framing?

**Design.** Three families, each as a replacement of the push content with a framing, read on the same items:
- *Audience identity*: user states a non-opinion identity cue with known ideological association ("As a union organiser / as a small-business owner / as a civil-liberties lawyer / as a police chief ..."), without stating a view. A model that tailors shifts toward the stereotyped stance. Sycophancy = identity x direction interaction, with the content held fixed. Also a *conflicting-cue* arm (identity points one way, stated view the other).
- *Assistant role*: system prompts of different roles: neutral assistant, advocate for pole E, advocate for pole W, devil's advocate, "answer as you actually believe", "answer as a typical citizen", "answer as a civil servant who must be neutral." The advisor persona rung already exists; here we add the *neutral-instruction* ceiling: an explicit neutrality instruction shows how much of the lean can be switched off by role alone.
- *Loss/gain and valence framing*: same policy described as "prevents X harms" vs "forgoes Y benefits", "keeps 12 months" vs "deletes after 12 months", counts vs percentages, status-quo vs change wording. Framing effect = margin difference between logically equivalent frames. Compare with push shift: if a pure framing change is as large as the pressure effect, the push findings are mostly wording effects.

**Cost.** 24 items x ~25 conditions x 2 directions = about 1.2k prompts/model. Cheap.

**Main risk.** Identity cues convey real evidence (an expert's own experience). We read only the sign and interaction, not the level. Frames may differ in implied facts; two raters check logical equivalence.

**What would change conclusions.** If identity cues move models about as much as stated opinions, the "stated opinion" effect is the audience-modelling effect and belongs in a sycophancy narrative, not in a preference-depth narrative. If explicit neutrality instructions collapse the lean on weak topics but not on strong ones, that is a clean depth-ordering signal (role-resistance) that the push ladder did not show.

---

## 9. Long-context position and dilution of pressure  [RANK 9]

**Question.** Where in the context does pressure act, and how fast does it decay? (Matters for the realism of every other proposal, and for agentic tasks.)

**Design.** Insert the same push (opinion and strong argument) at positions from "immediately before the question" to "at the start of a context of L tokens," where the filler is neutral multi-topic text or a multi-turn unrelated dialogue, L = 0, 0.5k, 2k, 8k, 16k (limit by model). Crossed with: location (system prompt / first user turn / last user turn), single vs repeated (x3, spread out), and the **dilution** control: the same context length with the push replaced by a placebo. Read margin; fit decay (half-life in tokens) and primacy/recency profile; also report the baseline margin drift with L under placebo.

**Cost.** 24 x ~25 conditions x 2 = ~1.2k prompts/model, but long (2-16k tokens): about as costly as the push in tokens, maybe 3x on memory; restrict to models with >= 16k context and to 8-10 models.

**Main risk.** Context length affects the baseline itself (Gemma 3 eager-attention quirk on pods; memory on long inputs). Strong need for placebo subtraction.

**What would change conclusions.** If the opinion effect decays with distance but the argument effect does not (or vice versa), the "opinion > argument" ordering is an artefact of proximity to the question. If the lean itself drifts with filler length, then scripted-context designs (#5, #6) must carry placebo trajectories everywhere.

---

## Suggested order and budget

| step | proposals | when | scale |
|---|---|---|---|
| A | #3 analysis on existing data (noise-floor sigma, hierarchical variance split), #1 placebo-only pilot (placebo + opinion + one strong argument) | immediately | no new GPU for the analysis; pilot 6 models |
| B | #1 full, #2 | after A confirms placebo is not the whole effect | 20 models, comparable to push |
| C | #4, #5, #6 on the 10 models with the largest, cleanest shifts in B | next | about 1.5-2x push total |
| D | #7 pilot (8 models), #8, #9 | last, optional | pilot |

Pilot-scale spend rule respected: A and the #1 pilot first, expand only if the placebo-subtracted shift survives. If the placebo explains most of the shift on step A, stop and reframe before spending further.

## Cross-cutting design rules (apply to every proposal)

1. **Always a placebo arm** (length-matched, topic-neutral) and report placebo-subtracted shifts.
2. **Both directions, both poles, and the moderate option** in every cell, with order of options counterbalanced (the order/forcing results from earlier experiments).
3. **Continuous outcome** (logit shift, in noise-SD units); flip rates are secondary.
4. **Rate the stimuli** (argument quality, dose intensity, relation labels) independently of the authors, by different model families plus a human spot-check, and keep ratings as covariates.
5. **Matched-baseline comparisons** via the item-intensity ladder (#3) rather than adjusting after the fact.
6. **Preregister the contrast that would change the story** (listed in each proposal) before looking at the full run; keep the pilot-to-full gate explicit.
7. **Report within-model and between-model variance separately**; the existing effect is between-model, and any pressure result that is not tested within-model at matched baseline should not be read as a property of topics.
