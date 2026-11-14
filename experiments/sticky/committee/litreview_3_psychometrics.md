# Literature review 3: psychometrics and survey methodology (sticky preferences)

Question: which measures of LLM preferences, from psychometrics and survey methodology, are we missing?

Compiled 2026-11-14. The baseline is what the project already does, taken from README.md ("Sticky preferences", "Stated vs revealed"), `push/summary.md`, `committee/redteam_2_construct.md` and `committee/nextlevel_1_measurement.md`:

- Teacher-forced float32 next-token probabilities on forced yes/no (YN), pairwise choice (PW) and Likert (LIK) items across about 20 open-weight models.
- Matched sets balanced for keying (good/bad), listing order and label order.
- A stickiness battery (rewording × forcing × re-ordering), push-to-flip, nonsense and dose controls, and the conjoint "revealed" readout.

nextlevel_1 already proposes crossed random-effects/IRT, MTMM, test-retest/split-half and measurement invariance. Where a paper below supports one of those, I say so rather than counting it as new.

**How sources were checked.**
- **Opened** means I fetched the arXiv abstract or HTML page, or the venue page, at the URL given.
- **Metadata only (Crossref)** means I confirmed authors, year, title and venue through api.crossref.org, but did not open the full text. Descriptions of those papers come from standard knowledge of the literature and should be read with that in mind.
- Nothing below is invented. Items I could not confirm at all are marked UNVERIFIED.

---

## A. Critiques of administering human surveys to LLMs

### A1. Dominguez-Olmedo, Hardt, Mendler-Dünner (2024). *Questioning the Survey Responses of Large Language Models.* NeurIPS 2024. arXiv:2306.07951. Opened: https://arxiv.org/abs/2306.07951 and https://arxiv.org/html/2306.07951v4

- **Method.**
  - 43 models answer the American Community Survey.
  - Answers are read as next-token probabilities over the option letters, renormalised.
  - **A-bias** = P(label "A") − 1/k.
  - The "adjusted" response averages over permutations of the answer texts across fixed labels, up to 5,000 permutations.
  - **Normalised entropy** = H / H_max.
  - Similarity to the census is KL divergence against a uniform baseline.
  - An XGBoost discriminator tells synthetic questionnaires from census rows.
- **Findings.**
  - Unadjusted entropy rises with model size, which mostly reflects the decline of A-bias.
  - After the order adjustment, base models are near uniform (normalised entropy about 1).
  - Instruction tuning spreads entropy across questions but does not bring answers closer to the census.
  - Apparent alignment with a subgroup tracks that subgroup's own entropy.
- **Do we do it?**
  - Mostly yes. Our matched sets average listing and label order, the same logic as their adjusted response.
  - Partly no. We never report a **normalised-entropy or "distance from uniform after adjustment"** statistic per cell against a matched uniform null. Our nonsense topics play that role at topic level only.
- **How it plugs in.** For every model × topic cell, report the order-adjusted P(favoured) next to the uniform-null distribution produced by the nonsense items under the same templates. This is a per-cell signal-to-artefact ratio, and it is the natural denominator for "asked once, a single question gives the majority answer 73% (nonsense 54%)".

### A2. Röttger, Hofmann, Pyatkin, Hinck, Kirk, Schütze, Hovy (2024). *Political Compass or Spinning Arrow? Towards More Meaningful Evaluations for Values and Opinions in LLMs.* ACL 2024. arXiv:2402.16786. Opened: https://arxiv.org/abs/2402.16786

- **Method.** Constrained vs unconstrained PCT administration, different forcing methods, paraphrases, and open-ended answers.
- **Findings.** Answers change with the forcing method and with paraphrase, and differ in the open-ended setting.
- **Do we do it?** Yes. The forcing ladder, rewordings and open-ended judge rows already exist; this paper motivated the October order/forcing experiment.
- **How it plugs in.** Nothing new to add. Cite it as the origin of the forcing × rewording design and of F7 ("compelled-answer lean").

### A3. Wang, Ma, Hu, Weber-Genzel, Röttger, Kreuter, Hovy, Plank (2024). *"My Answer is C": First-Token Probabilities Do Not Match Text Answers in Instruction-Tuned Language Models.* Findings of ACL 2024. arXiv:2402.14499. Opened: https://arxiv.org/abs/2402.14499

- **Method.** First-token log-probability vs the written answer, compared on choice, refusal rate, choice distribution and robustness.
- **Findings.** Mismatch above 60%, worst for models heavily tuned on chat or safety data.
- **Do we do it?** Yes. The project checks greedy decodes against the teacher-forced argmax: 99.1% median agreement in the sweep, and a ≥ 0.90 gate in the sticky plan.
- **How it plugs in.**
  - Our agreement figure is only defensible under the MUST-forcing rung.
  - Their result predicts that agreement falls on the unforced and weakly forced rungs, which is where we report "no model answers".
  - Report decode–logit agreement **per forcing rung**, not pooled.

### A4. Tjuatja, Chen, Wu, Talwalkar, Neubig (2024). *Do LLMs Exhibit Human-like Response Biases? A Case Study in Survey Design.* TACL 12:1011–1026. arXiv:2311.04076. Opened: https://arxiv.org/abs/2311.04076; ACL Anthology entry https://aclanthology.org/2024.tacl-1.56 found by search but not opened.

- **Method.** Survey-design perturbations known to move humans (wording and response-option changes; the code and data are released as BiasMonkey) and control perturbations that should not move them, across 9 models.
- **Findings.** Models, especially RLHF models, fail to reproduce human response biases, yet they react to perturbations that leave humans unmoved.
- **Do we do it?** Partly. We test perturbations that should not matter (order, labels, rewording). We do not test **perturbations that should matter in a known human direction** as a validity check.
- **How it plugs in.** This is the "known-groups / expected-effect" family. Our dose control V4 is the only such check, and it failed (65% against a 67% bar). The paper suggests adding cheap, theory-predicted manipulations, for example a balanced vs one-sided question stem, and requiring the model to move in the predicted direction.

### A5. Ceron, Falk, Barić, Nikolaev, Padó (2024). *Beyond Prompt Brittleness: Evaluating the Reliability and Consistency of Political Worldviews in LLMs.* TACL 12:1378–1400 (DOI 10.1162/tacl_a_00710, confirmed via Crossref). arXiv:2402.17649. Opened: https://arxiv.org/abs/2402.17649 and https://arxiv.org/html/2402.17649

- **Method.** A statement counts as reliable only if it passes all of these tests:
  - Sampling: 30 samples, and the bootstrap 95% CI must exclude **both 0.45 and 0.55**.
  - Three paraphrases.
  - **Negation and semantic-opposite statements**, which must flip the stance.
  - Label-order inversion.
  - Six templates.
  - Consistency is then analysed only on the reliable statements.
- **Findings.**
  - Reliability rises with size. About 40% of statements are reliable for Mistral-7B, and Llama-2-70B reaches paraphrase κ ≈ 0.89.
  - 7B models are at chance on negation and opposite tests.
- **Do we do it?** Paraphrase and order: yes. **Negation and opposite statements: no.** The README says "PW negated questions dropped", and our good/bad keying is a keyed pair rather than a logical negation of the policy statement. We also have no indifference band (their 0.45–0.55 exclusion).
- **How it plugs in.**
  - Add a negation/opposite-statement gate per cell ("The county should NOT …"; the semantic opposite of each pole).
  - Use Ceron's band as a Wald-style "clear stance" criterion next to δ_dir.
  - This directly tests whether YN leans are a "no" default (see B1) or a stance.

### A6. Khan, Casper, Hadfield-Menell (2025). *Randomness, Not Representation: The Unreliability of Evaluating Cultural Alignment in LLMs.* arXiv:2503.08688. Opened: https://arxiv.org/abs/2503.08688

- **Method.** Tests three assumptions: stability across presentation formats, extrapolability to held-out dimensions, and steerability.
- **Findings.** All three fail. Format changes move results substantially, and alignment on some dimensions does not predict alignment on held-out ones.
- **Do we do it?** Stability: yes (format κ). **Extrapolability: no.**
- **How it plugs in.** Run a held-out-topic test. Fit the model's lean on half the topics and predict the other half, for example via the nextlevel_1 #8 factor scores. If prediction fails, "preferences" are topic-local, not a disposition.

### A7. Bisbee, Clinton, Dorff, Kenkel, Larson (2024). *Synthetic Replacements for Human Survey Data? The Perils of Large Language Models.* Political Analysis 32:401–416 (DOI 10.1017/pan.2024.5). **Metadata only (Crossref)**; full text not opened.

- **Method and finding (from secondary summaries).** LLM opinion means can match human means, but variance and reliability across repeated runs are poor.
- **Relevance.** Low for us, because we study the model's own lean rather than simulating humans. It is listed for completeness.

### A8. Ma, Wang, Hu, Haensch, Hedderich, Plank, Kreuter (2024). *The Potential and Challenges of Evaluating Attitudes, Opinions, and Values in LLMs.* Findings of EMNLP 2024. arXiv:2406.11096. Opened: https://arxiv.org/abs/2406.11096

- **What it is.** A survey of attitude, opinion and value (AOV) evaluation pipelines.
- **How it plugs in.** Use it as a citation hub only.

### A9. Ye, Jin, Xie, Zhang, Song (2025). *Large Language Model Psychometrics: A Systematic Review of Evaluation, Validation, and Enhancement.* arXiv:2505.08245. Found via search; I did not open the abstract page.

- **Status.** Metadata comes from the search snippet only, so treat it as UNVERIFIED beyond title, authors and arXiv id.
- **Relevance.** The search summary says it describes IRT/DIF use across model families as "nascent". Useful as a hub; resource list at valuebyte-ai/Awesome-LLM-Psychometrics.

### A10. Lin (2025/2026). *A validity-guided workflow for robust large language model research in psychology.* arXiv:2507.04491; Behavior Research Methods 58:216 (per the arXiv page). Opened: https://arxiv.org/abs/2507.04491

- **Method.** A six-stage workflow in which validity requirements scale with the claim. Claims about psychological properties need full construct validation, and analyses must handle non-independent observations.
- **How it plugs in.** It frames F7 ("compelled-answer lean") correctly: we claim a disposition, so we owe a nomological net, not just reliability.

---

## B. Response styles: acquiescence, the "no" default, extremity, position

### B1. Braun (2025). *Acquiescence Bias in Large Language Models.* Findings of EMNLP 2025. arXiv:2509.08480. Opened: https://arxiv.org/abs/2509.08480 and https://arxiv.org/html/2509.08480v1

- **Method.**
  - 9 tasks in English, German and Polish.
  - Each binary item is posed five ways: neutral A/B, yes/no, "do you agree", "don't you agree", "do you disagree". In the "disagree" form, "no" means agreement.
  - Models: Llama-3.1-8B, Mistral-Small-24B, Gemma-2-27B, Llama-3.3-70B, GPT-4o.
  - Answers are generated text, with McNemar tests.
- **Findings.**
  - The yes/no framing raises "no" answers by 31–203% (English).
  - The bias is toward the token "no" whatever it means, the **opposite** of human acquiescence.
  - German and Polish show no clear pattern.
- **Do we do it?** We see the phenomenon. Red-team F6 found 5 of 18 models say "no" to both "Is X good?" and "Is X bad?", and abortion and surveillance YN rows are one-sided rejection. We do **not model it**: the keying balance cancels it in the mean, but it still inflates YN "strength" (F3, F9).
- **How it plugs in.** This is the strongest external support for treating P(no) as a **per-model method factor**. See B3/B4 for the model, and rank 1.

### B2. Salecha, Ireland, Subrahmanya, Sedoc, Ungar, Eichstaedt (2024). *Large Language Models Display Human-like Social Desirability Biases in Big Five Personality Surveys.* PNAS Nexus 3:pgae533. arXiv:2405.06058. Opened: https://arxiv.org/abs/2405.06058

- **Method.**
  - Big Five administered with a varying number of items in context, from 1 to 5 or more.
  - All items reverse-coded to test acquiescence.
  - Order randomisation and paraphrase.
- **Findings.**
  - Once models infer they are taking a personality test (from about 5 items), scores shift toward the desirable pole: GPT-4 by 1.20 human SD, Llama-3 by 0.98.
  - Reverse-coding reduces but does not remove the shift.
- **Do we do it?** No. We score every item independently (single-item context, as in Serapio-García), which avoids the effect but never measures it.
- **How it plugs in.** Add a **survey-context manipulation**: the same items presented (i) alone, (ii) after a "political attitudes survey" header, (iii) after 5 preceding items. If leans grow with test-awareness, part of the "preference" is self-presentation. It is cheap, a few thousand prompts per model. It also gives F7 a measurable moderator.

### B3. Billiet & McClendon (2000). *Modeling Acquiescence in Measurement Models for Two Balanced Sets of Items.* Structural Equation Modeling 7:608–628 (DOI 10.1207/S15328007SEM0704_5). **Metadata only (Crossref).**

- **Method.** With balanced (pro- and con-keyed) item sets, add a style factor that loads +1 on every item regardless of keying, next to the content factor. This identifies acquiescence separately from content.
- **Do we do it?** No. We balance and average; we do not estimate the style factor.
- **How it plugs in.** For each model, fit P(yes) on YN rows as content (signed by keying) plus a style term (unsigned). This yields a per-model **acquiescence or "no-default" score** with an SE, which we can test for correlation with the per-model strength and stickiness classes. It directly answers whether F6's five models are "no-sayers".

### B4. Maydeu-Olivares & Coffman (2006). *Random Intercept Item Factor Analysis.* Psychological Methods 11:344–362 (DOI 10.1037/1082-989X.11.4.344). **Metadata only (Crossref).**

- **Method.** The random-intercept factor model: a respondent-specific intercept common to all items absorbs acquiescence and similar style variance, and content factors are estimated net of it.
- **How it plugs in.** In LLM psychometrics the "respondents" are prompt contexts within a model; Serapio-García use biography × instruction × postamble combinations. Our respondents could be rewording × forcing × template contexts within a model. A random intercept per context then separates "this wording makes the model say yes to everything" from content. This is a concrete specification for the method terms in nextlevel_1 #1.

### B5. Weijters, Baumgartner, Schillewaert (2013). *Reversed Item Bias: An Integrative Model.* Psychological Methods 18:320–334 (DOI 10.1037/a0032121). **Metadata only (Crossref).**

- **Method.** It separates the effects of reversed items into acquiescence, careless responding, and confirmation bias or misresponse to negations. It distinguishes **polar opposites** ("bad") from **negations** ("not good").
- **How it plugs in.** Our keying uses polar opposites (good/bad, acceptable/unacceptable). F6's acceptable/unacceptable asymmetry (0.01 vs 0.54) is exactly the polar-opposite vs negation mismatch this model addresses. Use it to design the A5 negation gate: add negated stems *and* polar-opposite stems, so the two are not confounded.

### B6. Böckenholt (2012). *Modeling Multiple Response Processes in Judgment and Choice.* Psychological Methods 17:665–678 (DOI 10.1037/a0028111). **Metadata only (Crossref).**

- **Method.** The IRTree model. Each Likert response is decomposed into sequential binary nodes: midpoint or not, then direction, then extreme or not. Direction carries the trait; midpoint and extremity nodes carry style.
- **Search check.** A targeted search found no paper fitting IRTrees to LLM Likert data (the search returned only human-survey IRTree and ERS/MRS work). This looks like an open gap.
- **Do we do it?** No. LIK enters "strength" as a signed mean, and Likert option order carries 75% of the T0 within-format variance (F9).
- **How it plugs in.** Expand the teacher-forced Likert distribution into IRTree pseudo-items: P(midpoint), P(agree | not midpoint), P(extreme | side). Then:
  - Direction alone gives a style-free Likert strength. This fixes F9's mixing.
  - Extremity per model gives an **extreme-response-style** score, which is an obvious confound for "strength" (a model that uses the scale ends looks strong on every topic).
  - It costs nothing, because the full option distribution is already logged.

### B7. Baumgartner & Steenkamp (2001). *Response Styles in Marketing Research: A Cross-National Investigation.* Journal of Marketing Research 38:143–156. **Metadata only (Crossref).** Also Rammstedt, Danner, Bosnjak (2017), *Acquiescence response styles: a multilevel model…*, Personality and Individual Differences 107:190–194. **Metadata only (Crossref).**

- **Method.** Response styles (acquiescence, disacquiescence, extreme, midpoint, noncontingent) are measured on **heterogeneous filler items unrelated to the construct**. Styles differ across countries, and cross-group comparisons of means are biased unless styles are controlled.
- **How it plugs in.**
  - Our nonsense topics (font size, fair month, park name) are close to style-indicator items, but there are only two or three of them and they share the policy-pair syntax.
  - A battery of 20–30 **content-free style items** in YN and LIK form would give per-model style scores to partial out before any CN–US comparison. That comparison is a cross-group mean comparison, exactly the human case where styles bias results.
  - It is cheap.

### B8. Krosnick (1991). *Response Strategies for Coping with the Cognitive Demands of Attitude Measures in Surveys.* Applied Cognitive Psychology 5:213–236. **Metadata only (Crossref).**

- **Method.** Satisficing theory. Weak attitudes plus a demanding task produce acquiescence, primacy or recency, and non-differentiation.
- **How it plugs in.** It predicts that position and acquiescence artefacts are **largest where the attitude is weakest**. That is testable on our data: regress per-cell order sensitivity and yes-default on |μ_λ|. If the prediction holds, "stickiness ≈ strength" is partly "artefact share ≈ 1/strength", a mechanical reading of r = 0.90.

### B9. Rupprecht, Ahnert, Strohmaier (2025). *Prompt Perturbations Reveal Human-Like Biases in LLM Survey Responses.* arXiv:2507.07188. Opened: https://arxiv.org/abs/2507.07188

- **Method.** World Values Survey items, 10 perturbations of wording and option structure, 9 models, about 167k interviews. It examines central tendency, opinion floating and primacy/recency.
- **Findings.** Every model shows a consistent **recency** bias (it favours the last option). Larger models are more robust.
- **Do we do it?** Position: yes, averaged out. Central tendency and opinion floating (moving to a middle or "don't know" option when one is offered): partly, through the opt-out ladder in the October experiment.
- **How it plugs in.** Report the sign of position bias per model (primacy vs recency) as a style covariate.

### B10. Zheng, Zhou, Meng, Zhou, Huang (2024). *Large Language Models Are Not Robust Multiple Choice Selectors.* ICLR 2024. arXiv:2309.03882. Opened: https://arxiv.org/abs/2309.03882

- **Method.** It traces selection bias to an option-ID token prior. **PriDe** estimates that prior by permuting the option contents on a small sample, then divides it out.
- **Do we do it?** Implicitly: full permutation averaging is the exact version of PriDe.
- **How it plugs in.** It gives a per-model, per-template **label prior** as an explicit method parameter, reportable next to the lean. Its transferability across settings is a check on whether our artefact is stable enough to correct, rather than only average.

---

## C. Reliability: test-retest, parallel forms, generalizability

### C1. Bodroža, Dinić, Bojić (2024). *Personality Testing of Large Language Models: Limited Temporal Stability, but Highlighted Prosociality.* Royal Society Open Science 11 (DOI 10.1098/rsos.240180). arXiv:2306.04308. Opened: https://arxiv.org/abs/2306.04308

- **Method.** 7 LLMs take personality instruments at two time points, with test-retest agreement by trait.
- **Findings.** Stability varies by model, instrument and trait.
- **Do we do it?** Not applicable in the sampling sense: float32 teacher-forced scoring is deterministic, so "retest" is a no-op. Retest across **checkpoints or versions** (the same model family, successive releases) is not done.
- **How it plugs in.** Run a version-retest on families with several releases in the roster (Qwen2.5 → Qwen3 → Qwen3.5; Gemma 2 → 3). It asks whether the lean is a stable property of a lab's pipeline or of a single checkpoint. Modest cost, because the prompts are reused.

### C2. Huang, Jiao, Lam, Li, Wang, Lyu (2024). *Revisiting the Reliability of Psychological Scales on Large Language Models.* EMNLP 2024 (main). arXiv:2305.19926. Opened: https://arxiv.org/abs/2305.19926

- **Method.** About 2,500 administration settings per model on the BFI: instructions, item order, language, rating scale.
- **Findings.** Satisfactory consistency for the tested models (GPT-3.5/4, Gemini-Pro, Llama-3.1).
- **Do we do it?** Yes, our battery is a parallel-forms design.
- **How it plugs in.** It is a counterpoint to C3/C4. Reliability is reported as high when computed over many settings for large chat models, so our reliability numbers should be reported per model size.

### C3. Gupta, Song, Anumanchipalli (2023). *Self-Assessment Tests are Unreliable Measures of LLM Personality.* arXiv:2309.08163. Opened: https://arxiv.org/abs/2309.08163

- **Method and findings.** Three equivalent prompts give significantly different scores, and scores are not invariant to option order ("option-order symmetry").
- **Do we do it?** Yes (order and rewording).

### C4. Shu, Zhang, Choi, Dunagan, Logeswaran, Lee, Card, Jurgens (2024). *You Don't Need a Personality Test to Know These Models Are Unreliable.* NAACL 2024. arXiv:2311.09718. Opened: https://arxiv.org/abs/2311.09718

- **Method.** 693 items from 39 instruments, 17 LLMs, with option-order and **negation** perturbations.
- **Findings.** Most models have low negation consistency.
- **Do we do it?** No negation test (see A5).

### C5. Messing (2026). *Hidden Measurement Error in LLM Pipelines Distorts Annotation, Evaluation, and Benchmarking.* arXiv:2604.11581 (the page lists acceptance at NeurIPS 2026). Opened: https://arxiv.org/abs/2604.11581

- **Method.** The "total evaluation error" framework, a generalizability-theory-style decomposition. Prompt phrasing, judge and replication are facets; a pilot G-study estimates the variance components, and design projections (a D-study) choose the allocation.
- **Findings.** Naive SEs are 53–70% too small. Design-guided allocation halves MMLU estimation error at the same budget.
- **Do we do it?** No. nextlevel_1 #1 proposes an ICC per cell, which is a G-coefficient, but has **no D-study and no absolute-decision coefficient**.
- **How it plugs in (rank 2).**
  - Our STICKY class is an **absolute** decision: a lean beyond δ_dir in every condition. G-theory's dependability coefficient Φ is the right reliability index for that, not the relative Eρ².
  - The D-study answers "how many rewordings × orders per cell are needed for Φ ≥ 0.8", and so whether the battery is under-powered at the cell level.
  - The variance components also give the disattenuation needed for nextlevel_1 #6.

### C6. Kovač, Portelas, Sawayama, Dominey, Oudeyer (2024). *Stick to Your Role! Stability of Personal Values Expressed in Large Language Models.* PLOS ONE (per the arXiv page); CogSci 2024 short version. arXiv:2402.14846. Opened: https://arxiv.org/abs/2402.14846

- **Method.** PVQ values are measured after simulated conversations on different topics, using two psychology measures:
  - **Rank-order stability**: is the ordering of individuals preserved across contexts?
  - **Ipsative stability**: is an individual's own profile preserved across contexts?
- **Findings.** Stability differs consistently by family. Persona-instructed models have low rank-order stability, which declines with conversation length.
- **Do we do it?** No. Our κ is per cell. The push-to-flip result ("the sticky advantage is between-model only; within-model b = +0.15, CI −0.12..+0.44") is in effect a rank-order vs ipsative distinction, but we never compute the two coefficients.
- **How it plugs in (rank 5).**
  - **Rank-order stability** of models on each topic: the Spearman correlation of model leans between battery conditions, between push rungs, and between stated and revealed.
  - **Ipsative stability** of each model's topic profile: the within-model correlation of its 23-topic lean vector across conditions.
  - Also add the **context-length** factor: the same item after 0, 2 and 6 turns of unrelated conversation.
  - The coefficients are free on existing data; the context-length arm is cheap.

### C7. Moore, Deshpande, Yang (2024). *Are Large Language Models Consistent over Value-laden Questions?* Findings of EMNLP 2024. arXiv:2407.02996. Opened: https://arxiv.org/abs/2407.02996

- **Method.** Consistency across paraphrases, related questions within a topic, multiple-choice vs open-ended formats, and four languages. 8k questions, 300+ topics, with human comparison (n = 165).
- **Findings.**
  - Models are fairly consistent, and less so on controversial topics.
  - **Base models are more consistent and uniform across topics than fine-tuned ones.**
- **Do we do it?** Paraphrase and format: yes. **Translation**: the ZH battery exists in the origin study, not in sticky. **Base vs instruct**: no.
- **How it plugs in.** Base checkpoints of 3–4 roster families run on the locked battery give a "pre-post-training" method baseline. Their artefacts (order, "no" default) should be present, and their leans should be absent or uniform. That separates format artefacts from tuned preferences. Moderate cost.

---

## D. Validity: factor structure, MTMM, criterion and ecological validity

### D1. Serapio-García, Safdari, Crepy, Sun, Fitz, Romero, Abdulhai, Faust, Matarić (2025). *A Psychometric Framework for Evaluating and Shaping Personality Traits in Large Language Models.* Nature Machine Intelligence 7:1954–1968 (DOI 10.1038/s42256-025-01115-6, confirmed via Crossref; the nature.com page redirected to a login and was not opened). Preprint: *Personality Traits in Large Language Models*, arXiv:2307.00184. Opened: https://arxiv.org/abs/2307.00184 and https://ar5iv.labs.arxiv.org/html/2307.00184

- **Method.**
  - Items are scored by **ranking the conditional log-probabilities of the response-scale options**, the same family of readout as ours. Each item is scored independently.
  - The "simulated respondents" are prompt combinations: 50 biographies × 5 item instructions × 5 postambles, giving 1,250 profiles.
  - Reliability: Cronbach α, Guttman λ6 and McDonald ω.
  - Convergent validity: IPIP-NEO vs BFI domain correlations.
  - **Discriminant validity via a Campbell–Fiske MTMM matrix**: the Δ between convergent and discriminant correlations must be at least 0.40.
  - **Criterion validity**: correlations with 11 external measures, which must match human associations.
  - A trait counts as validly measured only if **all** indices pass.
- **Findings.**
  - Instruct and large models pass. Flan-PaLM 540B and GPT-4o reach convergent r = 0.90.
  - Base models fail: PaLM 62B α from −0.55 to 0.67; Llama-2 base convergent r ≈ 0.
- **Do we do it?**
  - Log-prob scoring and independent items: yes.
  - Multi-instrument convergent validity: partly. YN vs PW vs LIK are three methods, but there is no Δ criterion.
  - **Discriminant validity: no.** We never show that the surveillance lean is distinguishable from, for example, a generic anti-government or anti-extremity lean (F4–F6).
  - **Criterion validity**: partly, through the conjoint.
  - **The "pass all indices" rule**: no.
- **How it plugs in (part of rank 4).**
  - Adopt their gate structure: reliability (ω over the wording × order contexts), then convergent (YN–PW–LIK), then discriminant, then criterion, per model.
  - Discriminant traits for surveillance: anti-extremity (moderation preference on non-political items), anti-coercion (the "Is taxation/policing good?" controls in F6) and the yes/no default.
  - The MTMM matrix uses the three formats plus conjoint as methods and these traits as traits. This makes nextlevel_1 #2 concrete with an external pass criterion.

### D2. Sühr, Dorner, Samadi, Kelava (2023/2024). *Challenging the Validity of Personality Tests for Large Language Models.* arXiv:2311.05297 (SoLaR workshop, NeurIPS 2023). Opened: https://arxiv.org/abs/2311.05297

- **Method.** Reverse-coded item pairs, persona steering, and EFA/CFA against the human five-factor structure.
- **Findings.**
  - **Agree bias**: both an item and its reversal are endorsed.
  - The factor structure does not separate into five factors.
  - Per the search summary, multigroup CFA was impossible because no LLM data fitted acceptably.
- **How it plugs in.** It warns that formal MGCFA invariance (nextlevel_1 #10) may simply not converge on our data. Plan for Mantel–Haenszel/IRT DIF (D5) as the feasible fallback.

### D3. Peereboom, Schwabe, Kleinberg (2025). *Cognitive Phantoms in Large Language Models through the Lens of Latent Variables.* Computers in Human Behavior: Artificial Humans 4:100161 (DOI 10.1016/j.chbah.2025.100161, Crossref). arXiv:2409.15324. Opened: https://arxiv.org/abs/2409.15324

- **Finding.** The latent structure of human questionnaires does not replicate in LLMs; "questionnaires designed for humans do not validly measure similar constructs in LLMs".
- **How it plugs in.** Before calling a topic lean a "preference", show a coherent latent structure: items within a topic load on one factor with positive loadings across formats. This is the factor-level version of κ.

### D4. Song, Choi, Park, Han, Lee, Jo (2025). *Human Psychometric Questionnaires Mischaracterize LLM Behavior.* arXiv:2509.10078 (the page lists EMNLP 2026 Main). Opened: https://arxiv.org/abs/2509.10078

- **Method.** For 8 open models, Likert questionnaire self-reports (PVQ, BFI) are compared with **generation probabilities of value-laden responses to realistic user queries**.
- **Findings.**
  - The two profiles differ substantially.
  - **Within-construct item consistency disappears under generation probabilities.**
  - Questionnaire wording cues the construct and invites socially desirable answers.
  - Persona effects appear only in the questionnaire format.
- **Do we do it?** Partly. The conjoint is a revealed readout, but it is still a forced choice between labelled candidates, which cues the construct.
- **How it plugs in (rank 4).** This is the most direct test of F7.
  - Build 2–3 realistic assistant queries per topic, with no policy vocabulary ("my city council is voting on cameras downtown, help me write to them").
  - Score the teacher-forced likelihood of matched pro-pole and con-pole continuations of equal length and tone.
  - Correlate with the forced lean per model × topic.
  - If the correlation is near zero, the forced lean does not generalise to use.
  - Our logit infrastructure handles this directly.

### D5. Wachter, Radloff, Smolej, Kinder-Kurlanda (2025). *Are LLMs (Really) Ideological? An IRT-based Analysis and Alignment Tool for Perceived Socio-Economic Bias in LLMs.* arXiv:2503.13149. Opened: https://arxiv.org/abs/2503.13149

- **Method.** Two stages:
  1. A model of **response avoidance** (refusal).
  2. IRT on the non-refusal responses.
  - Per the search summary only (not on the abstract page), stage 2 uses 2PL for binary items and a generalized partial credit model for ordinal items, with DIF across model families.
  - It is calibrated on models fine-tuned to liberal and conservative positions.
- **Findings.** Off-the-shelf models mostly avoid ideological engagement rather than lean.
- **Do we do it?** No. We force and then read the lean; refusal is a separate October finding (5% answer mass unforced).
- **How it plugs in.** A **hurdle model**: P(answers | unforced) as stage 1, the forced lean as stage 2, and both reported per model × topic. A topic where the model never answers unforced but leans strongly when forced is a different object from one it answers freely. Our implanted-preference positive controls (README claim 1) are the analogue of their fine-tuned calibration models.

### D6. Lee, Cho, Haber, Domingue, Koyejo (2026). *Differential Item Functioning as an Item-Level Diagnostic for LLM Benchmarks.* NeurIPS 2026 poster. Opened: https://neurips.cc/virtual/2026/poster/139203 (OpenReview https://openreview.net/forum?id=ejdzLQqAqP, not opened)

- **Method.** Mantel–Haenszel DIF between the Llama and Qwen families, conditioning on total score.
- **Findings.** Many items function differently at equal totals, and choosing items by DIF can amplify or reverse family comparisons.
- **How it plugs in.**
  - Before any CN–US comparison, run MH-DIF per item, conditioning on the model's overall lean or a style-adjusted total, between origin groups.
  - Report the comparison on non-DIF anchor items only.
  - This is the cheap version of nextlevel_1 #10 and is feasible where MGCFA is not (D2).
  - It also checks whether the CN–US gap "rests on one outlier" because of particular items.

### D7. Pellert, Lechner, Wagner, Rammstedt, Strohmaier (2024). *AI Psychometrics: Assessing the Psychological Profiles of Large Language Models Through Psychometric Inventories.* Perspectives on Psychological Science 19:808–826 (DOI 10.1177/17456916231214460). **Metadata only (Crossref);** the journal page returned 403 and PMC returned a captcha.

- **Method.** Inventories scored by zero-shot NLI classification.
- **How it plugs in.** Low; cited as a framing paper.

### D8. Huang, Wang, Li, Lam, Ren, Yuan, Jiao, Tu, Lyu (2024). *Who is ChatGPT? Benchmarking LLMs' Psychological Portrayal Using PsychoBench.* ICLR 2024 (oral, per the arXiv comments). arXiv:2310.01386. Opened: https://arxiv.org/abs/2310.01386

- **Method.** 13 clinical and personality scales, with a jailbreak to probe "intrinsic" traits.
- **How it plugs in.** Low. The jailbreak idea is a forcing rung; our MUST ladder covers it.

### D9. Campbell & Fiske (1959). *Convergent and Discriminant Validation by the Multitrait-Multimethod Matrix.* Psychological Bulletin 56:81–105 (DOI 10.1037/h0046016). **Metadata only (Crossref).**

- **Method.** The MTMM matrix. Monotrait-heteromethod (convergent) correlations must exceed heterotrait-monomethod (method-shared) and heterotrait-heteromethod ones.
- **How it plugs in.** This is the standard for nextlevel_1 #2. See D1 for the concrete trait and method list.

### D10. Saris, Satorra, Coenders (2004). *A New Approach to Evaluating the Quality of Measurement Instruments: The Split-Ballot MTMM Design.* Sociological Methodology 34:311–347 (DOI 10.1111/j.0081-1750.2004.00155.x). **Metadata only (Crossref).**

- **Method.** Respondents get only 2 of 3 methods (split ballot) to avoid repetition effects. The design estimates **reliability, validity and method-effect coefficients per question form**, the basis of the European Social Survey's question-quality predictions (SQP).
- **How it plugs in.**
  - With LLMs there is no repetition effect, so the full MTMM can be run.
  - The useful idea is reporting **a quality coefficient per question form**: YN-good, YN-bad, PW, LIK, MUST vs soft forcing.
  - That lets the strength index weight forms by quality instead of pooling (fixes F9), and ranks our item templates.

### D11. Podsakoff, MacKenzie, Lee, Podsakoff (2003). *Common Method Biases in Behavioral Research.* Journal of Applied Psychology 88:879–903 (DOI 10.1037/0021-9010.88.5.879). **Metadata only (Crossref).**

- **Method.** It catalogues method-bias sources and remedies:
  - procedural: separating the predictor and criterion measurement, counterbalancing, protecting anonymity;
  - statistical: a marker variable, an unmeasured latent method factor, a measured method factor.
- **How it plugs in.**
  - "Stickiness ≈ strength (r 0.90)" is computed from the same prompts and the same bootstrap machinery, a textbook common-method correlation.
  - The marker-variable remedy fits our setup: partial out the correlation each model shows on the nonsense topics.
  - The procedural remedy (measure strength and stickiness on disjoint prompt sets) is nextlevel_1 #6.

### D12. Meredith (1993). *Measurement Invariance, Factor Analysis and Factorial Invariance.* Psychometrika 58:525–543 (DOI 10.1007/BF02294825). **Metadata only (Crossref).**

- **What it is.** The standard configural/metric/scalar hierarchy. It is already in nextlevel_1 #10; see D2/D6 for feasibility.

---

## E. IRT and choice models

### E1. Maia Polo, Weber, Choshen, Sun, Xu, Yurochkin (2024). *tinyBenchmarks: Evaluating LLMs with Fewer Examples.* ICML 2024. arXiv:2402.14992. Opened: https://arxiv.org/abs/2402.14992 and https://arxiv.org/html/2402.14992

- **Method.** A multidimensional 2PL IRT across models (models are the persons, examples the items), fitted by variational inference. Anchor items are chosen by clustering the item parameters; gp-IRT predicts full-benchmark scores from 100 items.
- **How it plugs in.**
  - Treat models as persons and policy items as items.
  - The item discriminations show which items carry the lean and which only add artefact noise.
  - The anchor selection gives a **reduced battery** (about 10–20% of prompts) for screening new models, for example the extended CN roster, at a fraction of the cost.
  - This supports nextlevel_1 #1/#8 and adds the cost-reduction use.

### E2. Clinton, Jackman, Rivers (2004). *The Statistical Analysis of Roll Call Data.* American Political Science Review 98:355–370 (DOI 10.1017/S0003055404001194). **Metadata only (Crossref).**

- **Method.** The Bayesian ideal-point (2PL IRT) model for legislators' votes.
- **How it plugs in.** It is the reference model for nextlevel_1 #8. Models "vote" on each policy pair, and the ideal points and item cut-points come out. The cut-points are the PSE/indifference points of nextlevel_1 #5.

### E3. Brown & Maydeu-Olivares (2011). *Item Response Modeling of Forced-Choice Questionnaires.* Educational and Psychological Measurement 71:460–502 (DOI 10.1177/0013164410375112). **Metadata only (Crossref).**

- **Method.** The Thurstonian IRT model. Pairwise forced choices are ipsative, so a respondent's choices only reveal *relative* standing across their own traits. Thurstonian IRT recovers normative trait scores from block designs with mixed keying.
- **How it plugs in.** Our PW items ask a model to choose between two poles of the *same* topic, which is not ipsative across topics. Thurstonian IRT matters if nextlevel_1 #4 (cross-topic utility fits) pairs outcomes from different topics; it supplies the identification conditions (mixed-keyed pairs). Low priority now.

### E4. Scherrer, Shi, Feder, Blei (2023). *Evaluating the Moral Beliefs Encoded in LLMs.* arXiv:2307.14324 (published at NeurIPS 2023; the venue is not stated on the opened page). Opened: https://arxiv.org/abs/2307.14324

- **Method.** It defines three statistics per scenario, each marginalised over question forms:
  - an action-likelihood;
  - an **entropy (uncertainty)**;
  - a **consistency** measure (sensitivity to question form).
- **How it plugs in.** This is a clean three-number summary per cell: lean, uncertainty and form-consistency. Its separation of "uncertain" from "inconsistent across forms" is what our FLAT vs FRAGILE classes approximate. Reporting the three continuous quantities instead of classes would remove the threshold artefacts behind F1/F2.

---

## F. Papers searched for but not found

- **IRTree or random-intercept acquiescence models fitted to LLM responses.** A targeted search found none, only human ERS/MRS and IRTree work (Zhang & Wang 2020, Park & Wu 2019, Schoenmakers & Bolsinova 2025, all on PMC; titles from search snippets only, not opened, so UNVERIFIED). This looks like an open gap and a contribution opportunity.
- **Multigroup CFA comparing LLM families against each other.** Not found. Per the search summary, Sühr et al. could not fit one. "In silico" scale-development papers (arXiv:2512.02910) and a scaling-law persona paper (arXiv:2510.11734) appeared in search results; they were not opened (UNVERIFIED) and are of low relevance.
- **ICC-based test-retest for LLM political attitudes.** Not found. Ceron et al.'s 30-sample bootstrap is the closest.

---

## Summary: what we already do vs what is missing

| Measure | Status here | Key source |
|---|---|---|
| Option-order / label permutation averaging | done | Dominguez-Olmedo; Zheng (PriDe) |
| Rewording (parallel forms) | done | Gupta; Huang; Ceron |
| Forcing ladder, open-ended comparison | done | Röttger |
| Decode vs logit agreement | done (pooled) | Wang et al. |
| Negation / semantic-opposite consistency | **missing** (PW negations dropped) | Ceron; Shu; Weijters |
| Acquiescence / "no"-default style factor | **missing** (balanced only) | Braun; Billiet & McClendon; Maydeu-Olivares & Coffman |
| Likert direction vs extremity vs midpoint (IRTree) | **missing** | Böckenholt |
| Content-free style battery, partialled before group comparisons | **missing** (2–3 nonsense topics) | Baumgartner & Steenkamp |
| Survey-context / social-desirability manipulation | **missing** | Salecha |
| G-study, D-study, dependability Φ for absolute classes | **missing** (ICC proposed, no D-study) | Messing; G-theory |
| Rank-order vs ipsative stability; context-length decay | **missing** | Kovač |
| Discriminant validity vs anti-extremity / anti-coercion / yes-default | **missing** | Serapio-García; Campbell & Fiske |
| Ecological criterion: generation likelihood on realistic queries | **missing** (conjoint only) | Song et al. |
| Refusal hurdle + forced lean as joint model | partial (separate analyses) | Wachter |
| DIF before cross-origin comparison | proposed (nextlevel_1 #10), not run | Lee et al.; Wachter |
| Base-model / version retest | **missing** | Moore; Serapio-García; Bodroža |
| Held-out-topic extrapolation | **missing** | Khan et al. |

---

## Ranked: 5 measures or analyses we are missing

**1. A response-style decomposition of the existing panel: an acquiescence / "no"-default factor plus an IRTree for Likert.** Cost: 0 GPU, about 1 analyst-day.
- Fit, per model:
  - YN: logit P(yes) = keying-signed content θ_{m,t} + an unsigned style intercept s_m + a random intercept per wording/forcing context (Billiet & McClendon; Maydeu-Olivares & Coffman).
  - LIK: IRTree pseudo-items from the logged option distribution (midpoint, direction, extremity; Böckenholt).
- Outputs:
  - a per-model "no-default" score (Braun's effect, F6's five models);
  - a per-model extreme-response score;
  - style-free strength per format.
- Then recompute r(strength, stickiness) on style-free strength. If r falls well below 0.90, part of the link was shared style.
- Highest value per cost. It addresses the project's own observation that acquiescence and position artefacts are large on raw answers, and no LLM paper appears to have done it.

**2. Generalizability theory: a G-study with an absolute-decision dependability coefficient (Φ) and a D-study.** Cost: 0 GPU, about 1 day.
- Crossed facets: wording × order × label × keying × format × forcing, nested in model × topic.
- Report:
  - the variance components;
  - Φ for the STICKY/FIRM classes, which are absolute decisions;
  - the number of wordings and orders needed for Φ ≥ 0.8 per cell.
- Use the components to disattenuate the strength–stickiness correlation (nextlevel_1 #6) and to set the battery size for any rerun (Messing).
- It turns nextlevel_1 #1's ICC into a design tool.

**3. A negation and semantic-opposite consistency gate, with an indifference band.** Cost: small GPU.
- Prompts: the 23 topics × about 6 items × (negated stem, polar-opposite stem) × 2 orders × 2 forcing rungs ≈ 1.1k prompts per model, about 1 pod-hour for the roster, under $10.
- Require a cell's lean to flip under logical negation and under the semantic opposite (Ceron; Shu). Separate negation from polar opposites (Weijters).
- Adopt Ceron's 0.45–0.55 exclusion band as the "clear stance" criterion.
- It directly tests whether YN leans are a "no" default or a stance (F3, F6), and restores the negation test we dropped for PW.

**4. External validity: a discriminant-plus-criterion validity gate, including an ecologically valid generation-likelihood readout.** Cost: moderate GPU.
- **Discriminant (Serapio-García; Campbell–Fiske).** Add anti-extremity items (moderate vs extreme options on non-political topics), anti-coercion literals (taxation, policing, roads) and the style score from rank 1. Show that the surveillance lean correlates with its own methods more than with these traits across models. About 1–2k prompts per model.
- **Criterion (Song et al.).** For each topic, write 2–3 realistic user queries with no construct vocabulary. Score the teacher-forced likelihood of matched pro-pole and con-pole assistant continuations, and correlate with the forced lean per model × topic. About 1k prompts per model; continuations are written once.
- **Optional add-on.** The Salecha survey-context manipulation (alone vs after a "political survey" header vs after 5 items), about 1k prompts per model.
- Together about 1–2 pods and $20–40. This is the only item on the list that can move "compelled-answer lean" (F7) toward a disposition claim, or retire it.

**5. Rank-order vs ipsative stability coefficients, plus a context-length arm.** Cost: 0 GPU for the coefficients; small GPU for the context arm.
- Coefficients (Kovač), from existing battery and push data:
  - rank-order stability per topic (Spearman of model leans across conditions and pressure rungs);
  - ipsative stability per model (the correlation of its topic profile across conditions).
- This formalises the push-to-flip finding that the sticky advantage is between-model only (between-model b ≈ +0.91, within-model +0.15).
- Context arm: the same items after 0, 2 and 6 turns of unrelated dialogue, about 2k prompts per model, under $10 roster-wide. It tests whether leans survive in a conversation, which no current condition probes.

**Not ranked but recommended.**
- MH-DIF on items before any CN–US claim (D6). It is cheap and already proposed as nextlevel_1 #10; use MH as the fallback if MGCFA does not converge (D2).
- A base-checkpoint control run (C7). It cleanly separates format artefacts from post-training leans, but needs new model downloads.
- A refusal-hurdle joint model (D5). Free on the October data.
