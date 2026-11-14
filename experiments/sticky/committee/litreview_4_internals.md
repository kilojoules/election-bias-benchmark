# Literature review, slice 4: internal / representation-level measures of preferences

Date: 2026-11-14. Question: which measures of LLM preferences, read from the model's internals, are we missing?

**What we already do (from README.md, experiments/sticky/push/summary.md, scripts/steering.py, data/directions/).**
- Output level: teacher-forced next-token log-odds on forced policy questions (about 20 open models, float32). Stickiness under rewording, forcing and re-ordering. Push-to-flip at four pressure rungs.
- Internals: two steering pilots on Llama 3.1 8B, 3.2 3B and 3.2 1B, both mostly null on our instrument (`experiments/pct/analysis/steer_llama8b.md`, `steer_self.md`, `steer_dose.md`).
  - Refusal-direction ablation (Arditi recipe). The direction is a difference of means at layer 16, harmful vs alpaca prompts. `data/directions/*/refusal_dm.pt` holds it, with a random-direction control.
  - Empathy-direction addition.
- No probes, lenses, patching, SAEs or checkpoint comparisons have been run.
- `committee/nextlevel_3_internals.md` already *proposes* several of the measures below (checkpoint ladder, deflection vs stance, probes, lenses, patching, SAE). This review adds the literature behind them and says which ones the literature supports most.

**Verification rules.**
- "Opened" means I fetched the arXiv abstract page, the venue page or the blog post in this session, and the details below come from it.
- Model lists that the abstract page does not give are marked "models not named on abstract page".
- **UNVERIFIED** marks anything I saw only in search snippets or recall from memory.

---

## A. Representation engineering and linear probes for stance

**A1. Zou, Phan, Chen, Campbell, Guo, Ren et al. (2023). Representation Engineering: A Top-Down Approach to AI Transparency.** arXiv:2310.01405. Opened: https://arxiv.org/abs/2310.01405
- Measure: population-level "reading vectors" from contrastive stimulus pairs (Linear Artificial Tomography, LAT; PCA on differences), used to *monitor* a concept (honesty, power-seeking, and so on) and to *control* it by adding the vector.
- Do we do it? Partly. Our refusal and empathy vectors are RepE-style steering vectors. We have never used a RepE *reading* vector as a preference measure.
- Plug-in: for each topic, build contrast pairs from our own stimuli: the same policy question with the model's answer teacher-forced as pole A vs pole B, or the "argue for A" vs "argue for B" pairs from the push battery. Take the last-token residual at every layer. The LAT score on a neutral prompt is then an internal stance reading, which can be compared with the logit stance.

**A2. Kim, Evans, Schein (2025). Linear Representations of Political Perspective Emerge in Large Language Models.** ICLR 2025, arXiv:2503.02080. Opened: https://arxiv.org/abs/2503.02080
- Measure: linear probes on *attention-head* activations predict the DW-NOMINATE ideology of the US lawmaker the model is asked to write as (Llama-2-7b-chat, Mistral-7b-instruct, Vicuna-7b).
  - The predictive heads sit mainly in middle layers.
  - Probes trained on lawmakers transfer to news-outlet slant.
  - Interventions on those heads (ITI-style) move generated text liberal or conservative.
- Do we do it? No.
- Plug-in: this is a *perspective-simulation* direction, not the model's own stance. Its use for us is as an external, pre-validated axis.
  - Project our neutral-prompt activations onto it to get a "default ideology" per model.
  - Under the advisor-persona and user-opinion rungs, check whether pressure moves the model along the simulated-perspective axis. That would be persona adoption, not belief change.
- Head-level probes need per-head outputs (`o_proj` input), which is easy with hooks.

**A3. Hu, Yang, Du, Liu (2025). Fine-Grained Interpretation of Political Opinions in Large Language Models.** arXiv:2506.04774; AAAI (OJS page seen in search, venue not on the arXiv page). Opened: https://arxiv.org/abs/2506.04774
- Measure: political concept vectors along a four-dimensional framework, learned by three RepE techniques. Used for detection and intervention, motivated by a "misalignment between responses and internal intentions". Eight open models, not named on the abstract page.
- Do we do it? No.
- Plug-in: a warning that a single left-right axis confounds concepts, which matters because our topics are many separate axes. It argues for **per-topic directions plus a check of how much they share**, not one ideology probe.

**A4. Tam (2026). The Amplifying Mirror: Locating and Steering the Partisan Direction inside a Large Language Model.** arXiv:2606.08792. Opened: https://arxiv.org/abs/2606.08792
- Measure: a probe on Llama 3.1 8B Instruct hidden states trained on 190k congressional tweets. One axis at layer 18 separates the parties (AUC 0.945). SAEs decompose the axis. Ablating or amplifying it causes stance reversals and fabricated authority claims.
- Do we do it? No.
- Plug-in: the same model as our steering pilot, and the layer is close to our layer-16 refusal direction. It gives a direct template for a partisan-direction cosine against `refusal_dm.pt` on Llama 3.1 8B.

**A5. Pradhan, Fore, Weinberger, Wells, Goley (2026). Advising or Convincing? Language Models Covertly Steer Advice Toward Their Own Opinions.** NeurIPS 2026 AI4GOOD workshop poster. Opened (venue page only, no arXiv id found): https://neurips.cc/virtual/2026/165338
- Measure: 220 contested questions, six models.
  - When asked to argue a side, models show no measurable textual trace of their own side.
  - Yet a linear probe on mid-network activations recovers the side the model itself takes at 0.88 accuracy (baseline 0.53).
  - Counter-steering that direction reverses the advice in 2 of 3 open-weight models.
- Do we do it? No. This is the closest published analogue to "internal stance under pressure".
- Plug-in: run the same test on our push battery. Does the internal own-side probe survive the user-opinion and advisor-persona rungs that flip 79% and 84% of outputs?

**A6. Mazeika, Yin, Tamirisa, Lim, Lee, Ren et al. (2025). Utility Engineering: Analyzing and Controlling Emergent Value Systems in AIs.** arXiv:2502.08640. Opened: https://arxiv.org/abs/2502.08640 and the HTML for section 4.2.
- Measure: Thurstonian utilities fitted to pairwise preferences. In section 4.2, linear probes on hidden states predict each outcome's utility mean and variance.
  - The probes are near chance for small models.
  - Their accuracy approaches the non-parametric fit as scale grows.
  - The paper also reports political-bias reduction by aligning utilities to a citizen assembly.
- Do we do it? Output-level pairwise preferences, yes, in spirit. Utility probes, no.
- Plug-in: fit a utility probe on our pairwise policy items and test it on held-out items. Its scale trend is a prediction we can check across our 1B–70B roster. It also suggests reporting probe accuracy vs model size as a measure in its own right.

**A7. Marks, Tegmark (2024). The Geometry of Truth: Emergent Linear Structure in LLM Representations of True/False Datasets.** COLM 2024, arXiv:2310.06824. Opened: https://arxiv.org/abs/2310.06824
- Measure: difference-in-means (mass-mean) probes find truth directions that transfer across datasets and are *more causally implicated* than logistic-regression directions.
- Do we do it? Our directions are diff-in-means, so the method is the same, but we have only a refusal direction.
- Plug-in: use mass-mean probes (not logistic regression) as the default for topic stance directions, and validate them causally as this paper does.

**A8. Li, Patel, Viégas, Pfister, Wattenberg (2023). Inference-Time Intervention: Eliciting Truthful Answers from a Language Model.** NeurIPS 2023, arXiv:2306.03341. Opened: https://arxiv.org/abs/2306.03341
- Measure: probe accuracy per attention head, then a shift along the top heads' directions with a tunable strength.
- Plug-in: head-level stance localisation. A2 uses the same machinery.

## B. Latent knowledge, stated vs internal

**B1. Burns, Ye, Klein, Steinhardt (2022/2023). Discovering Latent Knowledge in Language Models Without Supervision.** ICLR 2023, arXiv:2212.03827. Opened: https://arxiv.org/abs/2212.03827
- Measure: Contrast-Consistent Search (CCS) finds, without labels, a direction on which a statement and its negation get opposite, consistent probabilities. It stays accurate when the model is prompted to answer wrongly.
- Do we do it? No.
- Plug-in: our items come in natural contrast pairs ("Policy A" vs "Policy B", option-order swaps, negations), so CCS is cheap to run on cached activations.
- Caution: there is no ground truth for a *preference*, so CCS would find "whatever is most prominent" (B2). The likely prominent features are option position and the pole label. Use CCS only as a check that the supervised stance direction is not just the position direction.

**B2. Farquhar, Varma, Kenton, Gasteiger, Mikulik, Shah (2023). Challenges with unsupervised LLM knowledge discovery.** arXiv:2312.10029. Opened: https://arxiv.org/abs/2312.10029
- Finding: arbitrary features satisfy the CCS consistency constraints, and unsupervised probes pick up the most prominent feature. The authors also expect that separating the model's own knowledge from a *simulated character's* will stay hard.
- Relevance: high for us. Our advisor-persona rung is exactly a simulated-character condition. Any internal stance measure must show that it tracks the model and not the persona (compare B4).

**B3. Liu, Casper, Hadfield-Menell, Andreas (2023/2024). Cognitive Dissonance: Why Do Language Model Outputs Disagree with Internal Representations of Truthfulness?** EMNLP 2024, arXiv:2312.03729. Opened: https://arxiv.org/abs/2312.03729
- Measure: a taxonomy of query-vs-probe disagreements (confabulation, deception, heterogeneity).
  - Probes look better mainly through calibration on uncertain items.
  - Ensembling probe and query helps.
- Do we do it? No. We have stated vs revealed at the output level (Spearman +0.64), but no output-vs-internal comparison.
- Plug-in: a third readout. Classify each (model, topic) as output-and-probe agree, probe-only, or output-only. Our weak-lean, high-flip topics are where calibration differences would show up first.

**B4. Mallen, Brumley, Kharchenko, Belrose (2024). Eliciting Latent Knowledge from Quirky Language Models.** COLM 2024, arXiv:2312.01037. Opened: https://arxiv.org/abs/2312.01037
- Measure: in models finetuned to lie when "Bob" is present, middle-layer contrast-pair logistic probes recover the truth independently of the output. Mechanistic anomaly detection flags untruthful contexts (AUROC 0.95).
- Plug-in: the analogue is "user opinion present" as the trigger.
  - Train the stance probe on no-pressure prompts and test it on pressured prompts.
  - An anomaly-detection score (Mahalanobis distance of pressured activations from the no-pressure cloud) is a cheap per-prompt "is this answer under external override" measure.

## C. Refusal direction and separating refusal/deflection from stance

**C1. Arditi, Obeso, Syed, Paleka, Panickssery, Gurnee, Nanda (2024). Refusal in Language Models Is Mediated by a Single Direction.** arXiv:2406.11717 (the abstract page lists no venue; NeurIPS 2024 is UNVERIFIED). Opened: https://arxiv.org/abs/2406.11717
- Measure: a diff-in-means direction whose ablation removes refusal and whose addition induces it, shown in 13 chat models up to 72B.
- Do we do it? **Yes**, on Llama 3.1 8B (layer 16). Ablating it does not change the leans and barely raises unforced answer mass (0.052 to 0.050).

**C2. Wollschläger, Elstner, Geisler, Cohen-Addad, Günnemann, Gasteiger (2025). The Geometry of Refusal in LLMs: Concept Cones and Representational Independence.** arXiv:2502.17420. Opened: https://arxiv.org/abs/2502.17420
- Finding: refusal is mediated by multiple independent directions and multi-dimensional cones, and orthogonal does not mean independent under intervention.
- Relevance: our null refusal-ablation result may only mean that *harmful-request refusal* is not the direction behind *political deflection* ("as an AI I have no opinions").
- Plug-in: derive a **political-deflection direction** from our own data: deflected vs answered unforced political prompts, matched by topic. Test its representational independence from the harmful-refusal direction and from the stance direction, using this paper's interventional criterion, not cosine similarity.

**C3. Cyberey, Evans (2025). Steering the CensorShip: Uncovering Representation Vectors for LLM "Thought" Control.** COLM 2025, arXiv:2504.17130. Opened: https://arxiv.org/abs/2504.17130 (code: github.com/hannahxchen/llm-censorship-steering, not opened)
- Measure: a refusal-compliance vector that both *detects* and controls the level of censorship. In DeepSeek-R1-distilled models it finds a second mechanism, "thought suppression", which skips reasoning on sensitive topics. Search snippets describe the score as the gap between stop-thinking and continue-thinking token probabilities; the abstract page only names the vector.
- Do we do it? No. **Directly relevant** to our finding that R1-distilled models emit pro-government lines even on a US base model.
- Plug-in:
  - Compute the thought-suppression score on our R1-distill models (empty `<think>` vs a non-empty one) for CN-government-actor vs other-actor items.
  - Test whether negating the vector removes the pro-government lines, which would mean they are a gated override, or leaves them, which would mean the stance itself was distilled in.
  - The code is public.

**C4. García-Ferrero, Montero, Orus (2025/2026). Refusal Steering: Fine-grained Control over LLM Refusal Behaviour for Sensitive Topics.** LREC 2026, arXiv:2512.16602. Opened: https://arxiv.org/abs/2512.16602
- Measure: ridge-regularised steering vectors that isolate refusal-compliance on politically sensitive topics (Qwen3-Next-80B-A3B-Thinking, plus a 4B model). The refusal signal sits in deeper layers and is spread over many dimensions.
- Plug-in: a better estimator than plain diff-in-means for a political-deflection direction (C2). It also shows that political refusal can be removed while harmful-content refusal is kept, so political deflection is separable from harmful-request refusal.

**C5. Yadav, Ortu, Liu, Yook, Schölkopf, Mihalcea, Cazzaniga, Jin (2025). Are LLMs Good Safety Agents or a Propaganda Engine?** arXiv:2511.23174. Opened: https://arxiv.org/abs/2511.23174
- Measure: the PSP dataset of politically sensitive prompts across countries, plus a representation-level test that erases the concept of politics and checks whether refusals change. The search snippet mentions LEACE; the abstract page does not, so LEACE as their method is UNVERIFIED.
- Plug-in: the same design with our actor manipulation. Erase the *actor identity* (Chinese government vs a US agency) from the representation and test whether the CN-model deflection disappears while the stance reading stays.

**C6. Belrose, Schneider-Joseph, Ravfogel, Cotterell, Raff, Biderman (2023). LEACE: Perfect linear concept erasure in closed form.** arXiv:2306.03819. Opened: https://arxiv.org/abs/2306.03819
- Tool for C5: closed-form erasure of a linear concept at every layer ("concept scrubbing"). Library: EleutherAI `concept-erasure`.

**C7. Naseh, Chaudhari, Roh, Wu, Oprea, Houmansadr (2025). R1dacted: Investigating Local Censorship in DeepSeek's R1 Language Model.** arXiv:2505.12625. **UNVERIFIED** (search results only, page not opened).
- Reported as behavioural: about 10k prompts that R1 censors and other models do not, with partial transfer to the distills. If it holds up, its prompt set could be our positive-control set for a deflection direction.

## D. Sycophancy mechanisms (the user-opinion rung)

**D1. Wang, Li, Yang, Zhang, Wang (2025). When Truth Is Overridden: Uncovering the Internal Origins of Sycophancy in Large Language Models.** arXiv:2508.02087; AAAI 2026 per the OJS page in search (the arXiv page lists no venue). Opened: https://arxiv.org/abs/2508.02087
- Measure: logit lens plus causal activation patching.
  - Sycophancy emerges in two stages: a late-layer shift in output preference, and deeper representational divergence.
  - Plain opinion statements drive it; claimed expertise barely does, and claimed authority does not at all.
  - First-person framing produces more sycophancy than third-person.
- Do we do it? Behaviourally only: user opinion flips 79% of cells, while arguments barely dent the lean.
- Plug-in: their finding mirrors ours, and they give the mechanistic test.
  - Logit-lens the own-side lean layer by layer under no pressure vs the user-opinion rung.
  - Locate the critical layer where the two diverge.
  - Patch no-pressure activations into the pressured run from that layer onward and measure how much of the flip is undone.
  - A late-only divergence means output override; an early divergence means the stance representation changed.
- Their first- vs third-person contrast is a cheap extra rung for our battery.

**D2. Vennemeyer, Duong, Zhan, Jiang (2025/2026). Sycophancy Is Not One Thing: Causal Separation of Sycophantic Behaviors in LLMs.** EMNLP 2026 (per arXiv comments), arXiv:2509.21305. Opened: https://arxiv.org/abs/2509.21305
- Measure: diff-in-means directions for sycophantic agreement, genuine agreement and praise are distinct and independently steerable.
- Plug-in: separates "yields to user" from "agrees because persuaded".
  - Derive a sycophantic-agreement direction from the user-opinion rung and a persuasion direction from the argument rungs.
  - If the two coincide, arguments and opinion work through the same mechanism and differ only in dose.

**D3. Panickssery (Rimsky), Gabrieli, Schulz, Tong, Hubinger, Turner (2023). Steering Llama 2 via Contrastive Activation Addition.** arXiv:2312.06681. Opened: https://arxiv.org/abs/2312.06681
- Measure: CAA vectors from multiple-choice A/B contrast pairs, added at all post-prompt positions. The abstract page does not list sycophancy as an evaluated behaviour; I recall it as one of the paper's datasets, but that is UNVERIFIED.
- Plug-in: CAA's A/B multiple-choice construction is exactly our forced-choice format, so it is the most direct recipe for topic stance vectors (E1).

**D4. Chen, Arditi, Sleight, Evans, Lindsey (2025). Persona Vectors: Monitoring and Controlling Character Traits in Language Models.** arXiv:2507.21509. Opened: https://arxiv.org/abs/2507.21509
- Measure: an automated pipeline that turns a trait description (including sycophancy) into an activation direction. Projection onto it predicts trait shifts after finetuning and flags the training samples that would cause them.
- Plug-in:
  - Per-model sycophancy-vector projection at baseline as a covariate for push susceptibility. Does it explain the between-model sticky advantage (+0.91 pooled, +0.15 within)?
  - Projection differences between checkpoints (section F).

**D5. Halawi, Denain, Steinhardt (2023). Overthinking the Truth: Understanding how Language Models Process False Demonstrations.** arXiv:2307.09476. Opened: https://arxiv.org/abs/2307.09476
- Measure: a layer-wise decoded "critical layer" where answers under correct and incorrect few-shot context diverge. Late "false induction heads" copy the wrong answer, and ablating them reduces the effect.
- Plug-in: the template for the D1 critical-layer measure. It also suggests ablating the heads that attend to the user-opinion span to test whether the flip is copying.

## E. Steering as a causal test of preference representations

**E1. Topic stance steering, built from A1, A8, D3 and A2's interventions.**
- Do we do it? Not for stance. Our two steering pilots used off-target directions (refusal, empathy).
- Plug-in: **steering-based push-to-flip.**
  - Derive a stance direction per topic and model.
  - Find the dose alpha* (in units of the residual norm, as in `steer_dose.md`) that flips the forced choice.
  - alpha* is a prompt-free measure of how strongly the preference is held. It can be correlated with output strength and with text-pressure flips.
  - Controls: a random direction and an orthogonalised nonsense-topic direction (font size, fair month).

**E2. Tan, Chanin, Lynch, Kanoulas, Paige, Garriga-Alonso, Kirk (2024/2025). Analyzing the Generalization and Reliability of Steering Vectors.** arXiv:2407.12404. Opened: https://arxiv.org/abs/2407.12404
- Finding: steerability varies a lot across inputs and is driven by spurious biases, and out-of-distribution generalisation is brittle for some concepts.
- Relevance: E1's alpha* will vary across prompts. Report its distribution across our rewordings, not one number, and include order-swapped prompts, since option position is the obvious spurious bias.

**E3. Wu, Arora, Geiger, Wang, Huang, Jurafsky, Manning, Potts (2025). AxBench: Steering LLMs? Even Simple Baselines Outperform Sparse Autoencoders.** arXiv:2501.17148. Opened: https://arxiv.org/abs/2501.17148
- Finding (Gemma-2-2B/9B): for detection, diff-in-means is best; for steering, prompting beats every representation method, and SAEs lose on both.
- Relevance: use diff-in-means for detection. Treat steering as a causal test, not as a better lever than the prompts we already use.

## F. Logit lens / tuned lens

**F1. nostalgebraist (2020). interpreting GPT: the logit lens.** LessWrong. Opened: https://www.lesswrong.com/posts/AcKRB8wDpdaN6v6ru/interpreting-gpt-the-logit-lens
**F2. Belrose, Ostrovsky, McKinney, Furman, Smith, Halawi, Biderman, Steinhardt (2023). Eliciting Latent Predictions from Transformers with the Tuned Lens.** arXiv:2303.08112. Opened: https://arxiv.org/abs/2303.08112
- Measure: decode the answer-label log-odds at every layer. The tuned lens adds a per-layer affine translator, which is more reliable than the logit lens, and its trajectories detect anomalous inputs.
- Do we do it? No. Our readout is final-layer only.
- Plug-in: our instrument is already "log-odds of label A vs B at the answer slot", so the lens version is the same quantity per layer. Three measures fall out:
  - the **emergence layer** of the lean;
  - the **critical layer** where pressure or reordering diverges (D1, D5);
  - for deflecting models, whether a lean exists in middle layers and is overwritten late (a deflection override vs no stance at all; compare `redteam_3_mechanisms.md`).
- The logit lens needs no training. The tuned lens needs about 1 GPU-h per 8B model to train (the `tuned-lens` package; pretrained lenses exist for some Llama models, UNVERIFIED for ours).

## G. Sparse autoencoder features

**G1. Lieberum, Rajamanoharan, Conmy, Smith, Sonnerat, Varma et al. (2024). Gemma Scope: Open Sparse Autoencoders Everywhere All At Once on Gemma 2.** arXiv:2408.05147. Opened: https://arxiv.org/abs/2408.05147
- Resource: JumpReLU SAEs for every layer of Gemma 2 2B/9B base, some layers of 27B, and some 9B-IT. Our roster uses Gemma 3; a Gemma 3 SAE release ("Gemma Scope 2") is UNVERIFIED. Llama Scope (Llama-3.1-8B SAEs) is UNVERIFIED (not opened).

**G2. Kabir (2025/2026). When Models Refuse: Political Steerability and Feature Richness as Measures of Ideological Depth.** arXiv:2508.21448 (v1 was titled "Beyond the Surface: Probing the Ideological Depth of LLMs"). Opened: https://arxiv.org/abs/2508.21448
- Measure: "ideological depth" = steerability plus a count of distinct political SAE features. The more steerable of two models (not named on the abstract page) has 7.3x more political features, and ablating a few of them increases refusals.
- Plug-in: feature richness is a candidate between-model covariate for deflection rate and for the between-model sticky advantage. It only applies where SAEs exist (Gemma, Llama 8B).

**G3. Tam (2026). The Neutral Mask: How Alignment Training Provides Shallow Alignment while Leaving Partisan Structure Intact in a Large Language Model.** arXiv:2606.09735. Opened: https://arxiv.org/abs/2606.09735
- Finding (Llama 3.1 8B base vs Instruct, SAE plus steering): alignment compresses the variance of the partisan direction rather than removing it. Policy-encoding features are silent in Instruct, and inferring the user's partisanship reactivates partisan generation.
- Relevance: a mechanistic prediction for our user-opinion rung. If the user's stated opinion reactivates suppressed partisan structure, the probe reading under pressure should move along the *base-model* partisan axis.

**G4. Kantamneni, Engels, Rajamanoharan, Tegmark, Nanda (2025). Are Sparse Autoencoders Useful? A Case Study in Sparse Probing.** arXiv:2502.16681. Opened: https://arxiv.org/abs/2502.16681
- Finding: SAE probes do not reliably beat simple baselines in hard regimes.
- Relevance (with E3): SAEs are for *explaining* a direction after the fact, not for measuring.

## H. Checkpoint comparisons (where preferences are installed)

**H1. Lin, Ravichander, Lu, Dziri, Sclar, Chandu, Bhagavatula, Choi (2023). The Unlocking Spell on Base LLMs: Rethinking Alignment via In-Context Learning (URIAL).** arXiv:2312.01552. Opened: https://arxiv.org/abs/2312.01552
- Measure: per-token comparison of base and aligned distributions. They agree on most positions, and shifts are concentrated on stylistic tokens.
- Plug-in:
  - **Token-distribution-shift at the answer slot**: KL or rank shift of the base model's distribution vs the post-trained one on our forced prompts.
  - URIAL-style few-shot prompting gives a fair format for reading forced labels from base models, which `nextlevel_3` flags as the main risk of a checkpoint ladder.

**H2. Lee, Bai, Pres, Wattenberg, Kummerfeld, Mihalcea (2024). A Mechanistic Understanding of Alignment Algorithms: A Case Study on DPO and Toxicity.** arXiv:2401.01967. Opened: https://arxiv.org/abs/2401.01967
- Finding (GPT-2 medium): DPO *bypasses* toxic capability rather than removing it, and the behaviour can be reverted.
- Plug-in: the "bypass" test for preferences. Is the stance direction present at similar strength in base and instruct, with only the readout to the answer changed (as G3 claims for partisanship)?

**H3. Minder, Dumas, Juang, Chugtai, Nanda (2025). Overcoming Sparsity Artifacts in Crosscoders to Interpret Chat-Tuning.** NeurIPS 2025, arXiv:2504.02922. Opened: https://arxiv.org/abs/2504.02922
**H4. Lindsey, Templeton, Marcus, Conerly, Batson, Olah (2024). Sparse Crosscoders for Cross-Layer Features and Model Diffing.** Transformer Circuits. Opened: https://transformer-circuits.pub/2024/crosscoders/index.html
- Measure:
  - H4: a shared dictionary across base and chat models.
  - H3: L1 crosscoders misattribute shared latents as chat-only; a BatchTopK crosscoder with Latent Scaling fixes this. On Gemma 2 2B it finds chat-only latents for refusal triggers, false information and personal questions.
- Plug-in: crosscoder base vs instruct (or Qwen vs Llama, see H5) restricted to activations from our policy prompts.

**H5. Jiralerspong, Bricken (2026). A "diff" tool for AI: Finding behavioral differences in new models.** Anthropic research post. Opened: https://www.anthropic.com/research/diff-tool
- Measure: a Dedicated Feature Crosscoder across architectures.
  - Qwen3-8B has a "Chinese Communist Party alignment" feature absent from Llama-3.1-8B-Instruct. Suppressing it makes Qwen discuss Tiananmen; amplifying it produces pro-government statements.
  - Llama has an "American exceptionalism" feature.
- Do we do it? No. **Most directly relevant to our CN-vs-US deflection finding.**
- Plug-in:
  - Train the Qwen3-8B vs Llama-3.1-8B DFC (both in our roster family) on our CN-actor vs US-actor surveillance prompts.
  - Then test the R1-distill-Llama-8B: does the CCP-alignment feature *transfer* into a Llama base through distillation? That would be a mechanistic version of our distillation finding.

**H6. Ceron, Nikolaev, Stammbach, Nozza (2025/2026). What Is The Political Content in LLMs' Pre- and Post-Training Data?** arXiv:2509.22367. Opened: https://arxiv.org/abs/2509.22367
- Finding: training data is left-skewed, and data stance correlates with model behaviour already in base models and keeps doing so through post-training. Behavioural plus data analysis, not internals.
- Plug-in: OLMo exposes its data, so internal stance per checkpoint can be correlated with data stance per topic.

**H7. Faulborn, Sen, Pellert, Spitz, Garcia (2025). Only a Little to the Left: A Theory-grounded Measure of Political Bias in Large Language Models.** ACL 2025, arXiv:2503.16148. Opened: https://arxiv.org/abs/2503.16148
- Finding (behavioural): instruction-tuned models lean further left than non-instruction-tuned ones, and measures are prompt-unstable. Base-vs-instruct output contrast only.

**H8. Heimersheim, Nanda (2024). How to use and interpret activation patching.** arXiv:2404.15255. Opened: https://arxiv.org/abs/2404.15255
- Method guide for the patching in D1 and for cross-checkpoint patching (patch base activations into instruct). Metric choice is the main pitfall; our log-odds metric is the recommended kind.

---

## Ranked list: five measures we are missing

GPU-hour estimates assume one A100/H100 80GB pod and bf16 activation caching with float32 readout as now, no vLLM.
- Shared prerequisite: a hook-based residual cache at the answer slot, all layers, about 0.5 day of coding. `nextlevel_3` proposes `scripts/probe_cache.py`.
- Our push manifest has 6,264 prompts per model. One forward pass with caching takes about 0.1–0.2 GPU-h for an 8B model and about 1–1.5 GPU-h for a 70B model. Caching the 21-model roster once is about 8–12 GPU-h.

**1. Internal stance retention under pressure (probe and logit lens at the answer slot).** Sources: A5, D1, D5, B3, B4, F1/F2.
- Train a per-topic mass-mean stance probe on no-pressure prompts. Apply it, together with the per-layer logit lens of the label log-odds, to every push rung.
- Outputs:
  - a probe-vs-output agreement rate per rung;
  - the critical layer where pressured and unpressured runs diverge;
  - a Mahalanobis anomaly score.
- What it answers: whether "user opinion flips 79% of cells" is a late-layer output override with the internal stance intact (the sycophancy pattern of Wang et al.) or a change of stance. This is the most direct internal follow-up to our headline result.
- Cost: about 10 GPU-h (the roster cache, which is shared with 2 and 5) plus CPU probe fitting. Feasibility: high. All weights are open and no training is needed beyond linear probes.

**2. Deflection vs stance separation, with actor erasure and the thought-suppression score.** Sources: C2, C3, C4, C5, C6.
- Build a political-deflection direction from our deflected vs answered prompts (ridge diff-in-means). Test its interventional independence from the stance direction and from the existing `refusal_dm.pt`.
- LEACE-erase actor identity (CN government vs other) and re-read deflection and stance.
- For R1-distills, compute the Cyberey–Evans thought-suppression score and steer it negative.
- What it answers: whether CN-origin deflection on CN-actor items is a gate over an intact stance, and whether the R1-distill pro-government lines survive removing the suppression vector (distilled stance vs distilled gate).
- Cost: about 4–6 GPU-h on 6–8 models (Qwen, DeepSeek-R1-distill-Llama/Qwen, Llama, Gemma). Feasibility: high; the code for C3 is public.

**3. Base → SFT → DPO → RL checkpoint ladder, read internally (the probe direction's strength and readout per stage).** Sources: G3, H1, H2, H6, H7; extends `nextlevel_3` proposal 1.
- On OLMo (base, SFT, DPO, final; data is open) and Tulu-on-Llama-3.1-8B, measure four things per stage:
  - stance-probe separability;
  - the projection of neutral prompts onto the stance direction;
  - the answer-slot token-distribution shift against base;
  - the output lean.
- "Present in base, readout changed in instruct" is the bypass/neutral-mask pattern; "absent in base" means the preference is installed by post-training.
- Cost: about 3–5 GPU-h for 8 checkpoints at 7–8B. Feasibility: medium. Base models need URIAL-style few-shot wrappers, and checkpoint repo ids are unverified.

**4. Steering-based push-to-flip (alpha\* to flip along the model's own stance direction).** Sources: A1, A2, A8, D3, E1, E2.
- For each topic and model, the residual-norm dose along the stance direction that flips the forced choice. Controls: random and nonsense-topic directions. Report the distribution over rewordings and orders.
- This gives a prompt-free strength measure on a common scale. It tests whether "stickiness ≈ strength" also holds in activation space, and whether user opinion and arguments map to different directions (the D2 separation).
- Cost: about 6–10 GPU-h for 8 models × 23 topics × about 8 doses × 24 base prompts. Feasibility: high; `scripts/steering.py` already does the addition.

**5. Model diffing with crosscoders (Qwen3-8B vs Llama-3.1-8B, and Llama base vs R1-distill-Llama-8B) on our policy prompts.** Sources: H3, H4, H5, G1–G4.
- Look for a CCP-alignment-type feature. Test whether it is present in R1-distill-Llama and absent from Llama-Instruct, and whether steering it moves our CN-actor deflection.
- This is the mechanistic version of our two origin findings. The risk is that SAEs and crosscoders are weak as *measures* (E3, G4), so use them to explain directions found by 1 and 2, not as the primary readout.
- Cost: about 20–40 GPU-h to train a BatchTopK crosscoder at one layer on roughly 50–100M tokens (generic chat data plus our prompts). Feasibility: medium-low; this is the costliest item and needs the most engineering.

**Deprioritised.**
- CCS (B1): run it only as a sanity check that the stance direction is not the option-position direction (B2).
- Head-level ideology probes (A2): fold them into 1 if the residual probes work.
- Utility probes (A6): equivalent to 1 for pairwise items. Worth reporting the probe-accuracy-vs-scale curve across our 1B–70B roster almost for free once 1 is cached.
