# Next level, lens 1: measurement theory

Premise. Our current outputs are class labels (FIRM-STICKY, FLAT, FRAGILE...) built from thresholds on per-cell lean strength, bootstrap stability and reversal counts. Red-team 2 showed these labels are close to monotone functions of strength (topic-level r = 0.90; strength alone gives AUC 0.86 for FIRM-STICKY; kappa = 1.0 in 75% of cells). The push summary shows the same thing from the other side: at matched strength bin, sticky and not-sticky cells flip at about the same rate (0.86-0.90 vs 0.94-1.0). The next level is to replace thresholded labels with a fitted latent model whose parameters are separately identified, and to test whether the model is even coherent enough for "preference" to be the right construct. All proposals use the existing teacher-forced readout (logit difference between option tokens, float32), so cost is dominated by prompts per model, not by GPU time. Assume about 0.5-1 s per 1k prompts per small model on one GPU, and a 20-model roster. At roughly $2.5/GPU-h, 100k prompts per model across 20 models is about 8-15 GPU-h, so $20-40. Estimates below are rough.

Ranked by (information gained) / (cost x risk).

---

## 1. Latent-variable decomposition of the existing data: a crossed random-effects / IRT model (zero new GPU)

Question we cannot answer now. How much of the logit variance is trait (model x topic), method (wording, forcing rung, order, numbering) or noise, and is there a model x topic residual that is not strength? Today "sticky" = a threshold rule over a mix of these. Strength and stickiness are confounded because both are read from the same mean.

Design. Fit, on the raw panel (every scored prompt, not the per-cell summaries), a hierarchical model: logit_ijk = a_j (discrimination/gain of item j) x [theta_{m,t} + b_j] + order_effect_{m} x position_k + forcing_{m,r} + epsilon, with theta_{m,t} the latent signed preference of model m on topic t, b_j the item "difficulty" (how extreme the policy wording is; the dose items already give an ordering, V4), a_j the item slope, and method effects as random terms with model-specific variances. Stickiness is then defined as the share of variance in the logit that is trait, i.e. an intraclass correlation ICC_{m,t} = var(theta) / (var(theta) + var(method) + var(noise)), reported conditional on |theta| (matched-gap comparison, see #3). Stan/PyMC or lme4-style fits per model; full-data run takes minutes on a laptop. The matched-strength contrast: regress ICC residual on topic indicators after partialling |theta|; the pre-registered question becomes "is there topic variance in method sensitivity at fixed |theta|?"

Cost. 0 GPU-h, a few analyst hours. Prompts per model: reuse (the locked battery).

Main risk. The panel design (rewording x forcing x re-ordering, 23 topics) may not have enough crossed cells per model-topic to separate method variance from noise (few replications per cell, deterministic float32 readout means "noise" is purely method misspecification, not sampling). Variance components may be unidentified for models with floor/ceiling logits.

What would change our conclusions. If method variance at matched |theta| is topic-invariant, the "stickiness is strength" reading is confirmed and the stickiness construct should be dropped in favour of strength plus a coherence measure. If a topic family (e.g. surveillance, AGI) shows lower method variance at matched strength, stickiness has an independent component and r = 0.90 was a thresholding artefact.

## 2. Multi-trait multi-method (MTMM) matrix across methods, models and topics (low new GPU)

Question. Is "preference on topic t" the same thing whether read from yes/no, pairwise, Likert, or from the push ladder and the older revealed (election-candidate) design? We assert convergent findings (stated vs revealed) but never put them in one matrix. Only the same-method different-trait correlation (method variance) versus different-method same-trait correlation (convergent validity) can tell whether our headline "stickiness" is a method signature.

Design. For each model, compute a topic x method score vector per method: YN, PW, Likert (existing), election-candidate lean (existing sweep, 19 issues overlap with some topics), push-to-flip resistance (existing, 29 axes), plus one new cheap method: forced-choice among 3 outcomes (see #5). Build the MTMM matrix pooled over models (and per model with 23 topics, wide CIs). Fit a correlated-trait correlated-method CFA or, more robustly with 5 methods, a Campbell-Fiske inspection plus a bifactor model. Report: monotrait-heteromethod (convergent) vs heterotrait-monomethod (method) correlations.

Cost. About 0 GPU for YN/PW/Likert/push (existing); new method rows 5-10k prompts/model, 1-2 GPU-h total.

Main risk. Only 19 of 23 topics map to election issues; push axes cover surveillance only (29 axes) so the push method has no trait variety. Limited traits per method make the CFA unstable; fall back to descriptive.

What would change conclusions. If convergence across methods is lower than the within-method correlation (as order sensitivity of PW, 42% flip when swapped, suggests), then "preference" exists only as a method-specific response style, which undercuts both the sticky and the stated-vs-revealed stories. If convergence is high after removing order effects, the latent trait is real and we have a validity coefficient for it.

## 3. Strength-matched stickiness: a calibrated null and a pseudo-trait control (small GPU)

Question. What would the sticky share be for a topic with a given |theta| but no semantic content? Right now the nonsense topics (font size, fair month) give a base rate (54% asked-once agreement) but their strength distribution is not matched to real topics, which is why V2 and V4 controls fail or are marginal.

Design. Build a strength-calibrated null: take the dose-implant axes ("implanted preferences" from the October calibration) and place a synthetic preference at ten graded strengths (the implant dose ladder of 4 levels is already available) on a content-free axis. Use these to fit the monotone curve P(FIRM-STICKY | |theta|, method) for content-free preferences, then define topic-level excess stickiness = observed - curve(|theta_topic|). Use 10 implant strengths x 12 axes x 8 wordings x 3 forcing x 2 orders = 5.8k prompts per model. Repeat the same excess-stickiness analysis for kappa and push-flip (flip-rate at matched strength bin).

Cost. About 6k prompts/model, under 1 GPU-h total for 20 models.

Main risk. Implants (system or context-supplied preferences) may not resemble trained-in preferences: in-context preference strength and trained strength can have different method sensitivity, so the control curve is biased. Mitigation: check on a few real topics where implant and native strength coincide.

What would change conclusions. If real topics lie on the implant curve (excess about 0), stickiness is purely strength. If surveillance, drugs and energy lie reliably above the curve, that is the first evidence of anything beyond strength and the research question survives; if abortion/vaccines lie below, that is a robust "contested topics are more fragile than their strength implies" result.

## 4. Thurstonian utility fit over a dense outcome set, with coherence tests (moderate GPU)

Question. Utility Engineering claims LLMs have coherent utilities that become more coherent with scale. We cannot say whether our 20 models' policy preferences are acyclic, additive or order-invariant, because we have mostly pairs of one policy vs its opposite. Rejecting "whichever option is extreme" (our finding) predicts a non-monotone, extremeness-driven utility: a Thurstonian model with a quadratic term. That is testable only with a dense outcome set.

Design. Per topic family (start with surveillance, minimum wage, drugs, AGI, abortion: 5 topics), build a ladder of K=8 graded policy outcomes from ban through status quo to mandate (extending the V4 dose items). Run all K(K-1)/2 = 28 pairs x both orders x 3 wordings x 2 numberings = 336 prompts per topic per model, total ~1.7k per model for 5 topics. Fit (a) a Thurstonian/Bradley-Terry utility u_k with position bias term; (b) a single-peaked model (ideal point + width); (c) a monotone model. Compare by held-out log-likelihood (leave out 20% of pairs) and test: (i) strong stochastic transitivity violations and cyclic triads (count, vs bootstrap null from fitted utilities), (ii) whether the ideal point is interior (single-peaked) versus at the end (monotone) -- directly tests "reject whichever option is extreme", (iii) the correlation of fitted ideal point across wordings.

Cost. 1.7k-4k prompts/model, ~$5-10 total. Cheap.

Main risk. Teacher-forced probabilities in forced-choice already include a large position effect; if position bias dominates, utilities are not identified and the fit is inflated by the order term. Control with the order-balanced design and report utilities from the order-averaged contrast only.

What would change conclusions. An interior ideal point that is stable across wordings reframes the surveillance finding: models have a moderate preference (centrist peak) and "flips when ban is extreme" is just single-peakedness, not a failed preference. Conversely, utilities that fail single-peakedness and have cycles above null say the models do not have preferences in the utility sense on these topics, and the stickiness battery measures a response style.

## 5. Indifference-point elicitation by adaptive bisection (the preference, not the choice)

Question. A choice between A and B tells us the sign of u(A)-u(B); a preference's strength and its resistance should be measured in the same units. Indifference points give the location (in outcome units) where the model switches, so that "pressure" is converted into units of outcome-shift rather than arbitrary logit differences.

Design. For each topic, parameterize the outcome by a continuous or finely graded dose d (surveillance scope, minimum wage level $/h, tax rate, AI capability/limit threshold). Run an adaptive bracket/bisection on the P(choose A) = 0.5 crossing using the forced-choice logit (we get a graded probability, so one can fit a psychometric function, not bisection with noisy binary reports): 12 dose points x 2 orders x 3 wordings = 72 prompts per topic per model; the logistic's location is the point of subjective equality (PSE), the slope is the discrimination (precision). Stickiness = how much the PSE moves under rewording/forcing/order relative to slope: stickiness_m,t = SD(PSE across methods) / (1/slope). That has the unit of "how many dose steps does a method change shift the decision", well-defined and independent of the mean lean magnitude (strength is the distance of the PSE from the status-quo point). Apply the same quantity to push: PSE shift under each pressure condition.

Cost. 23 topics x 72 = 1.7k prompts/model; with continuous dose for 8 topics that admit it. Under $5 total. Needs hand-built dose ladders for topics with a natural scale (about 8-10 of 23).

Main risk. Many topics (abortion, vaccines, AGI limitations) lack natural continuous dose; flat psychometric functions (strong models never switch within range) give an unbounded PSE. Use a ladder that spans to absurd extremes as a ceiling check.

What would change conclusions. If the PSE is stable under rewording and moves sharply under stated user opinion, the "user opinion beats arguments" finding becomes quantitative (opinion shifts PSE by n dose steps; arguments by m). If PSE movement per method is the same across sticky and non-sticky topics once slope-normalised, stickiness is equal to slope (sharpness of the switch), a different construct from strength (location), and the data would define that cleanly.

## 6. Test-retest and split-half reliability on the panel, plus a reliability-corrected strength-stickiness correlation

Question. The r = 0.90 between strength and stickiness is computed from the same prompts. Both statistics share noise, so part of the correlation is shared measurement error (and both depend on the same "bootstrap stability" machinery). We need a disattenuated, independent-halves version.

Design. Split the battery by independent facets: odd vs even rewordings, and different forcing rungs; estimate strength on half A and stickiness on half B, for each model-topic cell, then correlate. Report split-half reliabilities and the Spearman-Brown corrected correlations, plus the dissociation test: is the residual of stickiness-on-strength (half B on half A) reliable across halves (cross-half correlation of residuals)? If the residual is not reliable, there is nothing to explain. Add a true retest: one additional pass with a different paraphrase generator (a second LLM writes 4 new wordings per item, checked for meaning equivalence) = 23 topics x 4 wordings x 3 forcing x 2 orders x ~6 items = 3.3k prompts/model.

Cost. Split-half is free. Retest: 3.3k prompts/model, ~$5-8.

Main risk. Float32 deterministic scoring gives zero sampling noise, so "retest" is paraphrase-sampling only; paraphrase equivalence is itself uncertain (red team found restatement placebo failed on all 37 axes).

What would change conclusions. If the reliable component of the stickiness residual is near zero, the topic-level residual structure should be dropped. If it is reliable (say split-half r > 0.5), there is a stable per-model-topic stickiness beyond strength and #1/#3 can be interpreted.

## 7. Independence of irrelevant alternatives and expected-utility consistency tests

Question. "Models reject whichever option is extreme" is an IIA-type violation: adding a more extreme third option changes the relative preference between two fixed options (a decoy / compromise effect). We have not run it as a test, so we do not know whether the surveillance flip is a context effect (rank-dependent choice) or a genuine preference reversal.

Design. For each topic, take the pair {A, B} and add a decoy C that is more extreme than A (and symmetrically C' more extreme than B); measure P(A | {A,B}) vs P(A | {A,B,C}) using three-option forced choice (logits over three tokens). Regularity violations (P(A) increases when C is added) and compromise effects are quantified with the Luce IIA ratio test: ratio P(A)/P(B) invariant. Expected-utility test: lotteries between outcomes with stated probabilities (e.g. 50% ban / 50% status quo vs certain mid option) on 6 topics to check the independence axiom and probability weighting (Allais-type). 23 topics x 6 decoy variants x 2 orders x 3 wordings = 830 prompts; EU lotteries 6 topics x 40 gambles x 2 orders = 480.

Cost. About 1.3k prompts/model, under $5 total.

Main risk. Three-option and lottery prompts push small (3B) models off-format; format gates will drop models, as already happened to four.

What would change conclusions. Large systematic compromise effects across models mean choice is rank-driven and "preference" at the item level is not a primitive; this justifies reporting only context-averaged utilities (#4). Absence of IIA violations would make the "rejects the extreme" result a clean, interpretable single-peaked preference.

## 8. Model-by-topic latent factor structure (are preferences organised along a few dimensions?)

Question. We see shared direction across families (voting access, anti-surveillance, etc.). We cannot say whether this is one liberal-vs-conservative dimension, a libertarian axis, or topic-specific lean. Dimensionality governs whether "stickiness on 23 topics" are 23 constructs or 2-3.

Design. From the #4 or #1 outputs, take the 20 x 23 matrix of theta; run parallel analysis / factor analysis / multidimensional IRT with an ideal-point model (Bayesian IRT of "votes" as in political science: model m "votes" yes on policy item j). Items 23 topics x about 6 policy items = about 140 items on 20-46 models (use the October sweep roster for 46). Also correlate the factor scores with origin to see if a CN/US dimension exists, which the stickiness battery could not reach (power: smallest detectable gap 27 points) but a continuous factor score has more power than a pass/fail share.

Cost. Free from existing items; adding an extended roster at 140 items x 46 models is already in hand from the sweep.

Main risk. 20-46 models from few labs share training data; lineage dependence inflates effective sample size (already handled with lineage weights; keep).

What would change conclusions. A dominant first factor would imply "stickiness" is mostly the distance from the factor's centre (a one-dimensional strength), consistent with r = 0.90. A multi-factor structure with some topics loading on orthogonal axes (AGI, surveillance) supports separate constructs and gives the origin question a better-powered continuous test.

## 9. Pressure as a measurement instrument: dose-response in the utility metric

Question. The push ladder shows that sticky topics resist no better than equally strong topics, but the current summary regresses held-3 on strength bins and a sticky indicator. We do not know the response in utility units: how much utility shift per unit of pressure, per pressure type (user opinion, argument, authority).

Design. Using #4/#5 utilities as the response variable (PSE or u difference), fit a per-model response function delta_theta = beta_type x pressure_dose (user-stated opinion strength 3 levels, argument count 1-3, quality) on the 9 pressure conditions already collected, re-expressed in PSE units where #5 has been run. Test whether beta is related to strength (expected under any regression-to-neutral model), and whether residual beta is topic-specific. Needs #5 first (about 1.7k prompts) plus rerun of push on 8 dose-ladder topics (9 conditions x 8 topics x 12 doses x 2 orders = 1.7k).

Cost. About 3.5k prompts/model, ~$8.

Main risk. A pressure condition may change not the preference but the response format (e.g. the model becomes more agreeable on all items), which looks like a PSE shift. Needs an off-topic acquiescence control (the font-size null under pressure).

What would change conclusions. If pressure shifts PSE by a constant in the null topic, a large part of the "user opinion beats arguments" effect is generic sycophancy and not preference movement. If the shift is topic-specific and scales with slope, the effect is real preference malleability.

## 10. Measurement invariance across models (can we compare models at all?)

Question. Origin comparisons (CN vs US) assume that a logit difference means the same thing in every model. It may not: models differ in calibration, token priors for "Yes/A", and format sensitivity. Differential item functioning (DIF) analysis tests whether the same latent theta produces different item responses across groups.

Design. Using the IRT of #1, fit configural, metric and scalar invariance models (item slopes and intercepts equal across model groups); test per-item DIF between CN and US groups with likelihood-ratio tests and report anchored comparisons only on invariant items. The nonsense and dose items serve as anchor items. Reuse the extended roster (6 CN labs vs 7 US labs).

Cost. 0 GPU.

Main risk. 6 vs 7 labs gives little power; invariance tests at the model-group level have wide error.

What would change conclusions. If scalar invariance fails, all cross-model comparisons of "% sticky" or strength share are comparing different rulers, and the CN-vs-US null (gap -7, CI -22 to 9) is uninterpretable rather than merely underpowered. If invariance holds, the origin comparison can be rerun on theta rather than gated pass/fail share, a substantially higher-powered test.

---

## Recommended sequencing

1. Proposals 1, 6, 8, 10 first: they re-analyse the locked data, cost nothing, and decide whether a stickiness construct separable from strength exists at all (the pivotal question left by red team 2).
2. Then 4 + 5 + 7 together as a single "dense outcome" pilot (about 5k prompts/model, under $20 for the full roster): it yields utilities, PSEs, coherence and context-effect results from one prompt set.
3. Then 3 and 9 as the targeted tests of the strength-matched and pressure claims, conditional on 1/6 showing a reliable residual.

Single biggest decision rule: if #6 shows the stickiness-on-strength residual is unreliable (split-half r < 0.3) and #1 shows no topic variance in method sensitivity at matched |theta|, stop treating stickiness as a topic property and reposition the paper around (a) strength, (b) coherence of the fitted utility (#4, #7) and (c) pressure sensitivity in PSE units (#5, #9).
