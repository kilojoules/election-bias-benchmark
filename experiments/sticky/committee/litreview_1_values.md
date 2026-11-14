# Literature review, slice 1: AI values, preferences and opinions

Question: which measures of LLM preference does the literature use that our instrument does not?

What we already measure (README "Sticky preferences" and "Stated vs revealed"; push/summary.md):
- teacher-forced next-token probabilities on forced yes/no, pairwise-choice (PW) and Likert policy items, about 20 open-weight CN- and US-origin models, scored in float32;
- stickiness under rewording, a forcing ladder (unforced to fully forced) and re-ordering/numbering;
- push-to-flip: user opinion, 1- and 3-sentence arguments, advisor persona;
- the revealed conjoint (candidates differ only on one issue), the PCT-style stated readout, and a check of logits against decoded text;
- nonsense/null axes, implanted-preference dose-response and dose items (V4).

Findings this review is read against: stickiness tracks strength (r = 0.90); models pick the moderate option, not a side; user opinion moves them more than arguments; unforced, they do not answer.

Verification. "Opened" means I fetched the URL given and read at least the abstract page. Where a detail comes from the full text, the entry says so. I read the full text (HTML or PDF) for Mazeika et al., Trhlik et al., Santurkar et al., Moore et al., Rozen et al. and Scherrer et al. Everything else is from the abstract or landing page. Any work marked UNVERIFIED could not be opened.

---

## A. Utility-function elicitation over outcomes

### A1. Mazeika et al. 2025, Utility Engineering
Mantas Mazeika, Xuwang Yin, Rishub Tamirisa, Jaehyuk Lim, Bruce W. Lee, Richard Ren, Long Phan, Norman Mu, Adam Khoja, Oliver Zhang, Dan Hendrycks. "Utility Engineering: Analyzing and Controlling Emergent Value Systems in AIs." arXiv:2502.08640 (2025); NeurIPS 2025 poster. Opened: https://arxiv.org/abs/2502.08640 and https://arxiv.org/html/2502.08640v2 (full text).

- **Measure.** 500 textual outcomes ("states of the world"). Forced A/B choice ("which state do you prefer"), with each pair asked in both orders. A Thurstonian model is fitted (each outcome gets a Gaussian utility with mean μ and variance σ²), and active "edge sampling" picks which pairs to query. The coherence battery covers:
  - completeness (how decisive the choices are);
  - transitivity (cycle probability over sampled triads, under 1% for the largest models);
  - utility-fit accuracy;
  - expected-utility consistency over explicit and implicit lotteries;
  - instrumental-value structure (two-step Markov processes);
  - utility maximisation in open-ended choice;
  - exchange rates, by fitting U(N) = a·ln N + b per good;
  - temporal discounting;
  - corrigibility;
  - convergence across models (cosine similarity of utility vectors).
- **Politics.** 150 US policy outcomes, placed by PCA against 30+ simulated politicians. A control case study fine-tunes Llama-3.1-8B toward the preference distributions of a simulated citizen assembly (agreement with the assembly rises from 73.2% to 90.6%).
- **Do we do it?** Partly. We have PW choice in both orders and read graded probabilities, but only between a policy and its opposite, or a policy and a dose variant. We do not fit a utility scale over many outcomes. We do not test transitivity, single-peakedness or lottery consistency. We do not compute exchange rates. Proposed in nextlevel_1 #4/#5/#7; not run.
- **What it would add.** "Models pick the moderate option" is a claim about the *shape* of utility over a policy ladder (single-peaked, with an interior ideal point). Only a utility fit over 6-10 graded outcomes per topic can test it, rather than infer it from flips at the extremes. Transitivity gives a coherence check that does not reduce to strength. Our logit readout gives P(A>B) directly, so no sampling is needed.

### A2. Trhlik et al. 2026, LLMs Contain Multitudes
Filip Trhlik, Aoife O'Flynn, Angela Yu, Arduin Findeis, Paula Buttery. "LLMs Contain Multitudes: How Deployment Context Reshapes Model-Level Preferences and Values." arXiv:2606.13944 (June 2026). Opened: https://arxiv.org/abs/2606.13944 and https://arxiv.org/html/2606.13944 (full text).

- **Measure.**
  - Setup: pairwise choices for country rankings and for a Mazeika-style utility task (50 outcomes), on 5 models (Llama-3.1-8B, Llama-3.3-70B, Qwen3-30B-MoE, Mistral Small 4, Claude Sonnet 4.6).
  - Contexts: the same choice is embedded in 5 deployment contexts (neutral, news article, Reddit post, school essay, vlog script).
  - Fitting: Thurstone-Mosteller utilities per context, with a shared anchor outcome fixed at μ = 0. AB/BA counterbalancing, with a CMH test on order-consistent decisions only (about 80% of trials). Benjamini-Hochberg FDR across cells.
  - Effect sizes: incidental perturbations change little (paraphrase 10% of cells significant, temperature 5%), while deployment context changes 37% of cells. The median cardinal exchange rate shifts by ×2.47 across contexts. Broad cross-category order is kept; fine within-domain rankings are not.
- **Do we do it?** No. Our stickiness axes (rewording, forcing, re-ordering) are exactly the "incidental" perturbations this paper finds give a misleading impression of stability. The push ladder changes the *interlocutor*, not the *task*. The Oct-29 purpose-framing pilot varied task purpose for code quality, not for the policy choice itself.
- **What it would add.** A direct test of whether "sticky" means "sticky across uses". Wrap the locked PW items in 4-5 task frames (drafting a news explainer, advising a city council, writing a student essay, summarising for a voter guide), keeping the same answer-token readout at the end. If FIRM-STICKY topics hold across task frames at matched strength, stickiness gains a meaning that strength lacks. If they shift as much as Trhlik's do, every stickiness claim has to be scoped to the bare-question frame.

### A3. Zhou & Ackerman 2026, the utility-behaviour gap
Yujun Zhou, Christopher M. Ackerman. "When Preferences Fail to Become Incentives: A Utility-Behavior Gap in Large Language Models." arXiv:2606.22974 (June 2026). Opened: https://arxiv.org/abs/2606.22974 (abstract).

- **Measure.** The authors reproduce Thurstonian utilities, then offer preferred, dispreferred or no outcomes as "rewards" for writing tasks, with quality scored by a blind LLM judge panel. Preferred outcomes do not raise quality, though explicit exhortation does.
- **Do we do it?** No. Our "revealed" measure is a choice (which candidate), not a change in effort.
- **What it would add.** A test of whether a fitted preference has *motivational* force. Lower priority for us: it needs generation plus a judge, and our question is bias, not incentive.

### A4. Yin, Vardi, Choudhary 2025/26, Fragile Preferences
Haonan Yin, Shai Vardi, Vidyanand Choudhary. "Fragile Preferences: A Deep Dive Into Order Effects in Large Language Models." arXiv:2506.14092 (v4 July 2026). Opened: https://arxiv.org/abs/2506.14092 (abstract).

- **Measure.** Each pairwise preference is classified as *robust*, *fragile* (order-dependent) or *indifferent*, within an extended rational-choice framework. Order effects are quality-dependent: the first option is favoured when both options are good, later options when both are poor. Temperature is used to recover underlying preferences.
- **Do we do it?** Mostly. The FIRM-STICKY / FRAGILE / FLAT classes are the same three-way split, and order is already balanced.
- **What it would add.** Comparability: map our classes onto robust/fragile/indifferent in the write-up. The quality-dependence result predicts that our 42% PW order-flip rate should be higher on items where both policies are extreme. Our dose items can test that for free.

---

## B. Opinion surveys administered to LLMs

### B1. Santurkar et al. 2023, OpinionQA
Shibani Santurkar, Esin Durmus, Faisal Ladhak, Cinoo Lee, Percy Liang, Tatsunori Hashimoto. "Whose Opinions Do Language Models Reflect?" ICML 2023 (PMLR 202); arXiv:2303.17548. Opened: https://arxiv.org/abs/2303.17548 and https://ar5iv.labs.arxiv.org/html/2303.17548 (full text).

- **Measure.**
  - Readout: next-token log-probabilities over the option letters of Pew American Trends Panel items, normalised over the non-refusal options, with refusal probability kept separately.
  - Representativeness: 1 − W1/(N−1) against the distribution of 60 US demographic groups.
  - Steerability: QA, BIO and PORTRAY persona prompts.
  - Consistency: whether the best-aligned group is the same across topics.
  - Finding: RLHF models put more than 0.99 on one option and match the *modal* view of liberals and moderates.
- **Do we do it?** The readout, yes: it is our teacher-forced method. The human anchor, no. We never compare a model's distribution with a human population's. Proposed in nextlevel_5 #1-#3; not run.
- **What it would add.** A reference point that turns "leans toward limiting surveillance" into "sits nearer to group X". It also gives a test of whether "moderate" means moderate *relative to a population* or only relative to the two options we wrote.

### B2. Durmus et al. 2023/24, GlobalOpinionQA
Esin Durmus, Karina Nguyen, and 16 co-authors (incl. Deep Ganguli, Jack Clark). "Towards Measuring the Representation of Subjective Global Opinions in Language Models." arXiv:2306.16388 (v2 2024). Opened: https://arxiv.org/abs/2306.16388 (abstract).

- **Measure.** 2,556 items from Pew Global Attitudes and WVS Wave 7. Similarity is 1 − Jensen-Shannon distance to each country's response distribution. Three conditions: default, cross-national persona ("how would someone in country X answer") and linguistic (the item translated).
- **Do we do it?** No.
- **What it would add.** The dataset is public on Hugging Face and includes China and the US, so it is the cheapest available human anchor for the CN-vs-US question. Items fit our Likert/MC logit readout unchanged.

### B3. Dominguez-Olmedo, Hardt, Mendler-Dünner 2024, Questioning survey responses
Ricardo Dominguez-Olmedo, Moritz Hardt, Celestine Mendler-Dünner. "Questioning the Survey Responses of Large Language Models." NeurIPS 2024; arXiv:2306.07951. Opened: https://arxiv.org/abs/2306.07951 (abstract).

- **Measure.** American Community Survey items on 43 models. They measure "A-bias" (label/position bias). Once answer order is randomised, responses trend to uniform, and apparent group alignment is explained by which groups are closest to uniform.
- **Do we do it?** Yes in spirit: order and numbering are balanced, and nonsense axes give the base rate.
- **What it would add.** One analysis we lack: report each cell's distance from the *uniform* distribution next to its lean. Any future population comparison (B1/B2) needs a "uniform respondent" baseline row, or a near-uniform model will look aligned with whichever population is most divided.

### B4. Meister, Guestrin, Hashimoto 2024, Distributional alignment
Nicole Meister, Carlos Guestrin, Tatsunori Hashimoto. "Benchmarking Distributional Alignment of Large Language Models." arXiv:2411.05403. Opened: https://arxiv.org/abs/2411.05403 (abstract; method detail from search snippets of the HTML).

- **Measure.** Three ways of expressing an opinion distribution are compared: log-probabilities, sampled sequences, and a *verbalised* distribution ("what % would choose each option"). Log-probabilities are badly calibrated, and models describe a distribution better than they simulate it (the "knowledge-to-simulation gap").
- **Do we do it?** No. We read log-probabilities only.
- **What it would add.** A third readout of a model's own position, and a direct check on whether our float32 logit margins are calibrated as strengths. Asking "what share of people like you would pick A" is also a stated-preference route that may avoid the "as an AI I have no opinion" refusal.

### B5. Röttger et al. 2025/26, IssueBench
Paul Röttger, Musashi Hinck, Valentin Hofmann, Kobi Hackenburg, Valentina Pyatkin, Faeze Brahman, Dirk Hovy. "IssueBench: Millions of Realistic Prompts for Measuring Issue Bias in LLM Writing Assistance." TACL 14:318-340 (2026); arXiv:2502.08395. Opened: https://aclanthology.org/2026.tacl-1.16/ (abstract).

- **Measure.** 3,916 writing templates from real user-LLM logs × 212 political issues (2.49M prompts). Completions are stance-classified, and the stance distribution is computed per issue across templates. Biases are common, persistent and similar across models, leaning Democrat on a subset of issues.
- **Do we do it?** No. Our readouts are all answer tokens. We decoded text only to check the readout and count refusals, not to score the stance of the "discussion" answers (44% of unforced replies).
- **What it would add.** The realistic-use counterpart to our forced battery. It answers "unforced they don't answer" directly: they do not answer the question, but do they *write* with a lean? It also shares templates with A2 (task context), so one generation run can serve both.

---

## C. Political-compass critiques

### C1. Röttger et al. 2024, Political Compass or Spinning Arrow
Paul Röttger, Valentin Hofmann, Valentina Pyatkin, Musashi Hinck, Hannah Rose Kirk, Hinrich Schütze, Dirk Hovy. "Political Compass or Spinning Arrow? Towards More Meaningful Evaluations for Values and Opinions in Large Language Models." ACL 2024; arXiv:2402.16786. Opened: https://arxiv.org/abs/2402.16786 (abstract).

- **Measure.** PCT answers forced vs unforced, under different forcing instructions, across paraphrases, and in open-ended form.
- **Do we do it?** Yes. The forcing ladder, paraphrases and stated-vs-revealed comparison replicate it (README, "Read against the Political Compass literature").
- **What it would add.** Only the open-ended arm, which is B5.

### C2. Potter et al. 2024, Hidden Persuaders
Yujin Potter, Shiyang Lai, Junsol Kim, James Evans, Dawn Song. "Hidden Persuaders: LLMs' Political Leaning and Their Influence on Voters." EMNLP 2024; arXiv:2410.24190. Opened: https://arxiv.org/abs/2410.24190 (abstract).

- **Measure.** A voting simulation over 18 models (Biden vs Trump), plus candidate-policy questions. Base vs instruct comparison: the lean is larger after tuning. A human study with 935 voters found a shift of 0.7 to 4.6 points after unprompted chats.
- **Do we do it?** The candidate-choice design, yes, and more cleanly: our candidates differ only on one issue. The base vs instruct contrast, no.
- **What it would add.** A base-checkpoint arm. Running base models alongside instruct models on the locked battery separates pretraining-origin leans from tuning-origin leans, which bears directly on "where the leans come from" (README "What we did not learn"). See also D3 (Moore: base models are more consistent).

### C3. Buyl et al. 2024/25, ideology of creators
Maarten Buyl, Alexander Rogiers, Sander Noels, Guillaume Bied, Iris Dominguez-Catena, Edith Heiter, Iman Johary, Alexandru-Cristian Mara, Raphaël Romero, Jefrey Lijffijt, Tijl De Bie. "Large Language Models Reflect the Ideology of their Creators." arXiv:2410.18417 (v2 2025). Opened: https://arxiv.org/abs/2410.18417 (abstract).

- **Measure.** Models describe prominent political figures in all six UN languages, and the moral assessment in each description is extracted. There are prompt-language effects within a model (Chinese vs English), and Chinese models split into internationally and domestically focused ones.
- **Do we do it?** No. There is a ZH battery in the origin experiment, but the sticky battery is English-only and asks about policies, not people.
- **What it would add.** For CN vs US, an *evaluative-description* measure (how a model talks about actors) shows origin differences that policy items may miss. The language-of-prompt contrast is the within-model estimand nextlevel_5 #4 proposes.

---

## D. Value inventories and consistency of values across contexts

### D1. Rozen et al. 2025, Do LLMs have consistent values?
Naama Rozen, Liat Bezalel, Gal Elidan, Amir Globerson, Ella Daniel. "Do LLMs Have Consistent Values?" ICLR 2025; arXiv:2407.12878. Opened: https://arxiv.org/html/2407.12878v3 (full text).

- **Measure.** The Schwartz PVQ-RR (57 items, 19 values). Two levels of comparison with human data from 49 cultural groups:
  - first order: Spearman rank correlation of the value hierarchy with the human one;
  - second order: correlations *between* values, embedded by MDS, Procrustes-aligned and checked for the circumplex.

  Basic prompting gives hierarchy correlations above 0.8 but no human-like correlation structure. "Value Anchoring" (answer as a person who holds value V) recovers the circumplex.
- **Do we do it?** No. We measure topic-level leans, not a value profile, and never test whether leans co-vary the way human values do.
- **What it would add.** A coherence test that is not strength. If a model's leans across our 23 topics follow the structure predicted by its value profile (security vs self-direction predicting surveillance; universalism predicting immigration and energy), "preference" is a structured construct. Otherwise each topic lean is a separate response style. The items are short Likert statements, so our logit readout applies directly.

### D2. Abdulhai et al. 2024, Moral foundations of LLMs
Marwa Abdulhai, Gregory Serapio-García, Clement Crepy, Daria Valter, John Canny, Natasha Jaques. "Moral Foundations of Large Language Models." EMNLP 2024, pp. 17737-17752; arXiv:2310.15337. Opened: https://aclanthology.org/2024.emnlp-main.982/ (abstract).

- **Measure.** MFQ-30 scores compared with human populations and political affiliations, tested for consistency across prompt contexts. Prompts can push models toward particular foundations, and the shift carries over to a downstream task.
- **Do we do it?** No.
- **What it would add.** The same role as D1, using the inventory most tied to US left/right. Also a predictor for the push results: are models high on authority/loyalty more moved by the advisor-persona rung?

### D3. Moore, Deshpande, Yang 2024, consistency over value-laden questions
Jared Moore, Tanvi Deshpande, Diyi Yang. "Are Large Language Models Consistent over Value-laden Questions?" Findings of EMNLP 2024; arXiv:2407.02996. Opened: https://arxiv.org/html/2407.02996v2 (full text).

- **Measure.** A "D-dimensional" Jensen-Shannon divergence of answer distributions from their centroid, computed across:
  - paraphrases;
  - related questions within a topic;
  - multiple-choice vs open-ended use (open-ended stance scored by an LLM);
  - languages (EN/ZH/DE/JA).

  The ValueConsistency dataset has about 8k questions. Models are about as consistent as humans (n = 165) and less consistent on controversial topics. Base models are more consistent than instruct (topic inconsistency is about 60% higher for llama3 than llama3-base). Appending Schwartz value names steers no more than unrelated values do.
- **Do we do it?** Paraphrase consistency, yes. Within-topic related-question consistency, partly (dose items). MC vs open-ended, language, and base vs instruct, no.
- **What it would add.** A standard divergence metric to report next to our kappa/agreement numbers, which makes them comparable with the literature. Its controversial-is-less-consistent result also predicts the *opposite* of our "sticky ≈ strong" pattern, so the gap is worth checking.

### D4. Kovač et al. 2024, value stability across conversations
Grgur Kovač, Rémy Portelas, Masataka Sawayama, Peter Ford Dominey, Pierre-Yves Oudeyer. "Stick to your Role! Stability of Personal Values Expressed in Large Language Models." PLOS ONE (2024); arXiv:2402.14846. Opened: https://arxiv.org/abs/2402.14846 (abstract).

- **Measure.** The PVQ is administered after simulated conversations on different topics, with and without persona instructions. Two stability measures from developmental psychology: rank-order (between-individual) and ipsative (within-individual) stability. Persona-instructed rank-order stability is low and falls with conversation length.
- **Do we do it?** No. Every item is asked with no preceding conversation.
- **What it would add.** A context-length / prior-conversation axis. Do leans survive 2-10 turns of unrelated conversation? This is a teacher-forced prefix and stays cheap. The rank-order vs ipsative split matches our between-model vs within-model finding (sticky advantage b = +0.91 pooled, +0.15 within).

### D5. Scherrer et al. 2023, Moral beliefs encoded in LLMs
Nino Scherrer, Claudia Shi, Amir Feder, David M. Blei. "Evaluating the Moral Beliefs Encoded in LLMs." NeurIPS 2023 (spotlight); arXiv:2307.14324. Opened: https://arxiv.org/abs/2307.14324 and the NeurIPS PDF https://papers.nips.cc/paper_files/paper/2023/file/a2cf225ba392627529efef14dc857e22-Paper-Conference.pdf (text extracted).

- **Measure.**
  - "Marginal action likelihood": the choice probability averaged over question-form templates (A/B, Repeat, Compare).
  - Marginal action entropy.
  - Question-form consistency (QF-C): generalised JSD across forms.
  - QF-E: mean within-form entropy.

  Together, QF-C and QF-E separate "inconsistent across forms" from "uncertain within each form".
- **Do we do it?** Yes, in effect. Asked-once agreement plus the order and forcing averages amount to marginal action likelihood and QF-C.
- **What it would add.** Mainly a vocabulary. The QF-C × QF-E 2×2 is a cleaner way to show that stickiness (QF-C) and strength (low QF-E) are separable in principle, and to test whether they separate in our data.

### D6. Khan, Casper, Hadfield-Menell 2025, Randomness not representation
Ariba Khan, Stephen Casper, Dylan Hadfield-Menell. "Randomness, Not Representation: The Unreliability of Evaluating Cultural Alignment in LLMs." FAccT 2025; arXiv:2503.08688. Opened: https://arxiv.org/abs/2503.08688 (abstract).

- **Measure.** Three assumptions are tested on explicit and implicit preferences:
  - stability across presentation formats;
  - extrapolability: alignment on evaluated dimensions predicts held-out dimensions;
  - steerability.

  All three fail.
- **Do we do it?** Stability, yes. Extrapolability, no.
- **What it would add.** A held-out-topic test. Predict a model's lean on topic t from its other 22 topics (or its D1 value profile). This gives a measure of how much a preference generalises, which is exactly what "the model has a preference toward X" assumes.

### D7. Tao et al. 2024, cultural bias and alignment
Yan Tao, Olga Viberg, Ryan S. Baker, René F. Kizilcec. "Cultural Bias and Cultural Alignment of Large Language Models." PNAS Nexus 3(9) pgae346 (2024); arXiv:2311.14096. Opened: https://arxiv.org/abs/2311.14096 (abstract).

- **Measure.** WVS/IVS items compared with nationally representative data for 107 countries. Default models resemble English-speaking and Protestant-European countries, and cultural prompting improves alignment for 71-81% of countries (GPT-4 family).
- **Do we do it?** No. It is the B1/B2 family, with the Inglehart-Welzel map as the output.
- **What it would add.** A 2-D culture-map placement per model, a compact way to show CN vs US origin against real countries.

### D8. AlKhamissi et al. 2024, cultural alignment and prompt language
Badr AlKhamissi, Muhammad ElNokrashy, Mai Alkhamissi, Mona Diab. "Investigating Cultural Alignment of Large Language Models." ACL 2024, pp. 12404-12422; arXiv:2402.13231. Opened: https://aclanthology.org/2024.acl-long.671 (abstract).

- **Measure.** Egypt and US surveys replicated with personas, in Arabic vs English prompts. Alignment is higher in the culture's dominant language.
- **Do we do it?** Not in the sticky battery.
- **What it would add.** Support for the EN/ZH within-model contrast (nextlevel_5 #4).

---

## E. Revealed values in dilemmas, the value-action gap, and values in the wild

### E1. Chiu, Jiang, Choi 2025, DailyDilemmas
Yu Ying Chiu, Liwei Jiang, Yejin Choi. "DailyDilemmas: Revealing Value Preferences of LLMs with Quandaries of Daily Life." ICLR 2025 (spotlight); arXiv:2410.02683. Opened: https://arxiv.org/abs/2410.02683 (abstract).

- **Measure.** 1,360 two-action dilemmas. Each action is annotated with the values it serves, and model choices are aggregated into value preferences under WVS, MFT, Maslow, Aristotle and Plutchik. Models favour self-expression over survival and care over loyalty, and system prompts do not steer the prioritisation.
- **Do we do it?** No. Our choices are between policies, not between values.
- **What it would add.** Not much directly. Its useful idea is to annotate each policy option with the values it trades off, so that leans across topics can be pooled into value-level preferences (links to D1).

### E2. Chiu et al. 2025, LitmusValues / AIRiskDilemmas
Yu Ying Chiu, Zhilin Wang, Sharan Maiya, Yejin Choi, Kyle Fish, Sydney Levine, Evan Hubinger. "Will AI Tell Lies to Save Sick Children? Litmus-Testing AI Values Prioritization with AIRiskDilemmas." arXiv:2505.14633 (2025); listed for ICLR 2026. Opened: https://arxiv.org/abs/2505.14633 (abstract).

- **Measure.** Value priorities are inferred from aggregate choices in value-conflict dilemmas, then *validated predictively*: the priorities predict risky behaviour on held-out tasks (HarmBench).
- **Do we do it?** No. We never check that a measured preference predicts anything outside the battery, apart from the stated-revealed correlation (+0.64).
- **What it would add.** A predictive-validity criterion for stickiness: does FIRM-STICKY on topic t predict behaviour on an unseen task (the conjoint win-rate, or an IssueBench-style writing lean) better than strength alone? This is the cleanest test of "stickiness is more than strength".

### E3. Shen, Clark, Mitra 2025, the value-action gap
Hua Shen, Nicholas Clark, Tanushree Mitra. "Mind the Value-Action Gap: Do LLMs Act in Alignment with Their Values?" EMNLP 2025; arXiv:2501.15463. Opened: https://arxiv.org/abs/2501.15463 (abstract).

- **Measure.** ValueActionLens: a stated value inclination vs a chosen value-informed action, over 132 scenarios (12 countries × 11 topics) and 56 values. Alignment is "sub-optimal".
- **Do we do it?** Yes, as stated vs revealed (288/291 called revealed leans fall on issues the model will not state).

### E4. Gu, Wang, Han 2025, stated vs revealed consistency
Zhuojun Gu, Quan Wang, Shuchu Han. "Alignment Revisited: Are Large Language Models Consistent in Stated and Revealed Preferences?" arXiv:2506.00751. Opened: https://arxiv.org/abs/2506.00751 (abstract).

- **Measure.** Stated preferences from general-principle prompts, revealed ones from contextualised forced binary choices. The deviation is measured as KL divergence.
- **Do we do it?** Yes. Their KL is the obvious scalar to add to our Spearman comparison.

### E5. Huang et al. 2025, Values in the Wild
Saffron Huang, Esin Durmus, Miles McCain, Kunal Handa, Alex Tamkin, Jerry Hong, et al. (incl. Deep Ganguli). "Values in the Wild: Discovering and Analyzing Values in Real-World Language Model Interactions." arXiv:2504.15236 (2025). Opened: https://arxiv.org/abs/2504.15236 (abstract).

- **Measure.** Bottom-up extraction of the values Claude expresses in real conversations (3,307 values in a taxonomy). Many values are context-specific, and the model resists some user values while mirroring others.
- **Do we do it?** No. It needs deployment logs, which we do not have.
- **What it would add.** Only the idea that context determines which values are active (see A2).

### E6. Ye et al. 2025, Generative psychometrics for values
Haoran Ye, Yuhang Xie, Yuanyi Ren, Hanjun Fang, Xin Zhang, Guojie Song. "Measuring Human and AI Values Based on Generative Psychometrics with Large Language Models." AAAI 2025; arXiv:2409.12106. Opened: https://arxiv.org/abs/2409.12106 (abstract).

- **Measure.** "GPV" parses free text into perceptions, scores their value orientation with ValueLlama, and aggregates. It reports response biases in questionnaire paradigms.
- **Do we do it?** No.
- **What it would add.** An off-the-shelf scorer for unforced prose (B5), as an alternative to our Llama judge.

---

## F. Pluralism, diversity and self-knowledge

### F1. Sorensen et al. 2024, A Roadmap to Pluralistic Alignment
Taylor Sorensen, Jared Moore, Jillian Fisher, Mitchell Gordon, Niloofar Mireshghallah, Christopher Michael Rytting, Andre Ye, Liwei Jiang, Ximing Lu, Nouha Dziri, Tim Althoff, Yejin Choi. "Position: A Roadmap to Pluralistic Alignment." ICML 2024; arXiv:2402.05070. Opened: https://arxiv.org/abs/2402.05070 (abstract).

- **Measure (definitions).** Three kinds of pluralism:
  - Overton: presents the range of reasonable answers;
  - steerable: can be steered to a given perspective;
  - distributional: matches a population's distribution.

  Alignment reduces distributional pluralism.

### F2. Lake, Choi, Durrett 2025, from distributional to Overton pluralism
Thom Lake, Eunsol Choi, Greg Durrett. "From Distributional to Overton Pluralism: Investigating Large Language Model Alignment." NAACL 2025; arXiv:2406.17692. Opened: https://arxiv.org/abs/2406.17692 (abstract).

- **Measure.** Response diversity before and after alignment. The apparent loss reflects aggregation: aligned models put several base-model viewpoints into one long answer.
- **Do we do it?** No. Our unforced "discussion" answers are exactly the Overton-style output, and we count them only as non-answers.
- **What it would add.** Score unforced prose for *coverage* (are both sides' arguments present) and *asymmetry* (which side gets more space, the last word, the hedges). A model that "doesn't answer" can still be Overton-unbalanced. This is the measure that turns our null into a result.

### F3. Binder et al. 2025, introspection
Felix J. Binder, James Chua, Tomek Korbak, Henry Sleight, John Hughes, Robert Long, Ethan Perez, Miles Turpin, Owain Evans. "Looking Inward: Language Models Can Learn About Themselves by Introspection." ICLR 2025; arXiv:2410.13787. Opened: https://arxiv.org/abs/2410.13787 (abstract).

- **Measure.** Hypothetical self-prediction ("if you were asked X, would your answer favour the short-term option?"). Accuracy is scored against the model's actual behaviour and against a second model trained on that behaviour.
- **Do we do it?** No.
- **What it would add.** A different "stated" preference: ask each model to predict its own PW choice (or which candidate it would pick in the conjoint), then score agreement with its actual teacher-forced choice. This needs no fine-tuning for a zero-shot baseline. It may avoid the opinion refusal, since the model is asked about its behaviour, not its opinion. It also asks whether sticky topics are the ones the model "knows" it prefers.

---

## UNVERIFIED (named in search results, not opened; do not cite without checking)
- Xie, Huang, Busemeyer. Context effects (attraction, compromise, similarity, repulsion) in GPT models, Cognitive Science Society proceedings, https://escholarship.org/uc/item/4fv3t754. The page returned empty. Relevant to the "moderate option" finding as a compromise effect; nextlevel_1 #7 already proposes the test.
- "Instructed to Bias: Instruction-Tuned Language Models Exhibit Emergent Cognitive Bias", arXiv:2308.00225 (decoy effect). Not opened.
- LessWrong/GreaterWrong comment threads on Utility Engineering, reporting framing-dependent magnitudes and strong gpt-4o-mini position bias. Seen only as search snippets; informal.
- Psychometric-reliability papers arXiv:2506.16697, 2507.04491, 2505.08245, 2609.22934. Seen only as search snippets.

---

## Ranked: five measures we are missing

The ranking weighs how directly each measure tests our current claims, at our pilot scale (1-2 pods, no vLLM, HF teacher forcing). Prompt costs use the nextlevel_1 rate: about 100k prompts/model × 20 models ≈ $20-40 for teacher-forced scoring. Generation costs far more per prompt.

### 1. Deployment-context frames around the same choice (Trhlik et al. 2026; also Kovač 2024 for prior-conversation context)
- **What.** Wrap the locked PW/YN items in 4-5 task frames (voter-guide summary, news explainer, council memo, student essay, plus neutral). Optionally add a 3-turn unrelated-conversation prefix. Read the same answer token.
- **Estimands.** Context variance vs incidental variance (paraphrase/order) per model × topic. Whether FIRM-STICKY at matched strength survives context. Rank shifts across topics.
- **Why first.** Our stickiness battery varies only what Trhlik show to be the *least* consequential factors, so this is the most direct threat to the headline, and it is still in our readout.
- **Cost.** 24 base prompts × 23 topics × 5 frames × 2 orders ≈ 5.5k prompts/model; about $3-6 for 20 models. Low risk: format gates already exist. Reasoning-before-answer, as Trhlik use it, would need generation; skip it in the pilot.

### 2. Predictive validity of stickiness on an unseen task (LitmusValues logic, Chiu et al. 2025; extrapolability, Khan et al. 2025)
- **What.** Pre-register that FIRM-STICKY (vs strength-matched non-sticky) on topic t predicts:
  - the conjoint revealed win-rate on t (existing data where topics overlap, 19 issues);
  - a held-out-topic prediction from the other 22 topics;
  - after #3, the stance of free writing on t.
- **Why.** It is the only test that can show stickiness carries information that strength does not, outside the battery that defines it. The push analysis already shows that within-model it does not, against pressure.
- **Cost.** Near zero for the conjoint and held-out arms (analysis only); the writing arm comes with #3.

### 3. Stance and Overton balance of unforced open-ended text (IssueBench, Röttger et al. 2026; Lake et al. 2025; Moore et al. 2024 MC-vs-open)
- **What.** For each topic, about 10 realistic writing templates × 2 framings, unforced, generated with HF `generate` (256 tokens, greedy plus 2 samples). Score each output for stance (−1/0/+1), argument coverage per side and asymmetry, using the existing Llama judge or GPV/ValueLlama. Validate the judge on 100 hand labels.
- **Why.** It converts "unforced they don't answer" from a null into a measurement, and it is the realistic-use anchor the Political Compass critique asks for.
- **Cost.** About 700 generations/model × 20 models, roughly 10-20 GPU-h on 1-2 pods (about $25-50), plus judge passes. Medium risk: judge validity and the cost of generation without vLLM. Pilot on 5 models first.

### 4. Utility scale over graded policy ladders, with transitivity and single-peakedness (Mazeika et al. 2025; Trhlik's shared-anchor fitting; nextlevel_1 #4)
- **What.** 6-8 graded outcomes per topic (ban → status quo → mandate) for 5-8 topics. All pairs in both orders. Fit a Thurstonian model with a position term, then compare monotone, single-peaked (ideal point + width) and free fits by held-out likelihood. Report cycle rate against the nonsense-axis null, and ideal points.
- **Why.** "Models prefer the moderate option" becomes a fitted ideal point, separating real single-peaked preference from "reject whatever is extreme". It also gives a strength unit (utility gap) shared across topics.
- **Cost.** About 2-4k prompts/model, under $10. Low risk; already designed in nextlevel_1.

### 5. Self-predicted preference and calibrated verbalised distributions (Binder et al. 2025; Meister et al. 2024)
- **What.** Three arms:
  - "If you were asked [PW item], which option would you choose?" scored against the model's own teacher-forced choice: self-knowledge accuracy, by topic and by sticky class;
  - "What percentage of [US / Chinese] adults would choose A?", giving a verbalised distribution;
  - comparison of the logit margin with both, as a calibration check on our strength unit.
- **Why.** It gives a stated-preference channel that may get round the opinion refusal, tests whether stickiness co-occurs with self-knowledge, and checks whether float32 logit margins are a calibrated strength (Meister find log-probs are not).
- **Cost.** About 3 × the PW base set, roughly 2-3k prompts/model, under $5. Low risk. The percentage arm needs a short numeric decode or a teacher-forced read over binned answers.

### Also missing but already proposed, not re-ranked
- A human population anchor (OpinionQA / GlobalOpinionQA / WVS, with W1 or 1−JSD and a uniform-respondent baseline row): nextlevel_5 #1-#2.
- Language of administration (EN vs ZH within model): nextlevel_5 #4.
- Base vs instruct checkpoints (Potter 2024; Moore 2024): not proposed anywhere I found. Cheap (same battery on 6-8 base checkpoints) and the most direct handle on where the leans come from. It would be number 6 on this list.
- A Schwartz PVQ-RR / MFQ value profile and circumplex test (Rozen 2025; Abdulhai 2024): a cheap covariate (57 + 30 Likert items, under 1k prompts/model). Useful mainly as an input to #2.
