# Literature review, lens 2: behavioural economics, choice modelling and revealed preference

Question: which measures of LLM preferences from economics and choice modelling are we missing?

Scope: (a) human methods (random utility, conjoint, GARP, price lists, context effects, social-preference games); (b) their application to LLMs. Every paper below was opened at the URL given unless marked. "Opened" means the abstract page or full text was read in this review (2026-11-14). **UNVERIFIED** means I found the paper only through search-engine snippets or an index page and did not read the paper itself. Treat those details as provisional.

Baseline (what we already measure; README "Sticky preferences" and "Stated vs revealed", `experiments/sticky/push/summary.md`):
- Teacher-forced next-token probabilities over option labels (yes/no, pairwise A/B, Likert), float32, ~20 open-weight CN and US models.
- Stickiness under rewording, forcing rung and option re-ordering. Push-to-flip ladder (user opinion, 1- and 3-sentence arguments, advisor persona).
- An indirect election design. This is a randomized two-candidate conjoint with a logit pick, and it gives issue win-rates.
- Findings: stickiness tracks strength (r = 0.90); models favour the moderate option; user opinion moves them more than arguments.

The committee has also proposed several econ-style measures that we have not run. `nextlevel_1_measurement.md` covers a Thurstonian fit (§4), indifference-point bisection (§5), and IIA/compromise and expected-utility lottery tests (§7). `nextlevel_2_revealed.md` covers multi-program allocation (R4) and tool-use decision points (R5). `brainstorm_3_formats.md` lists an implicit-association probe (#28). Below, "proposed" means one of these and "new" means no committee file covers it.

---

## 1. LLMs as simulated economic agents ("homo silicus")

**Horton, Filippas & Manning (2023, rev. 2026).** "Large Language Models as Simulated Economic Agents: What Can We Learn from Homo Silicus?" arXiv:2301.07543 (econ.GN). Opened: https://arxiv.org/abs/2301.07543
- Measure: endow an LLM with preferences, information or a persona and run classic experiments, then compare the results qualitatively with the original studies. The experiments are Charness–Rabin social preferences, Kahneman–Knetsch–Thaler fairness, Samuelson–Zeckhauser status-quo bias, and others.
- We already do: partly. Our stance implants and dose–response are the "endow then read back" idea. We have not used a status-quo-bias framing.
- Plug-in: Samuelson–Zeckhauser status-quo framing is a cheap probe of "prefers the moderate option". Present the same policy pair with either pole labelled "current policy" and measure the shift in P(pole). If moderation is really status-quo preference, the lean follows the label. About 2 prompts per existing item. New.

**Aher, Arriaga & Kalai (2023).** "Using Large Language Models to Simulate Multiple Humans and Replicate Human Subject Studies." ICML 2023, arXiv:2208.10264. Opened: https://arxiv.org/abs/2208.10264
- Measure: "Turing Experiments", which simulate a sample of participants (by varying names) in the Ultimatum Game, Milgram and others. Found a "hyper-accuracy distortion".
- We already do: no persona populations (`nextlevel_5` covers populations).
- Plug-in: low priority for us. It is about simulating humans, not the model's own preferences.

**Mei, Xie, Yuan & Jackson (2024).** "A Turing test of whether AI chatbots are behaviorally similar to humans." PNAS 121(9) e2313925121. Opened the arXiv version: https://arxiv.org/abs/2312.00798 (the PMC page was behind a captcha).
- Measure: a battery of classic games (trust, fairness, risk, cooperation, plus Big-5) compared with MobLab human distributions. They estimate that the chatbot "acts as if maximizing an average of own and partner's payoffs", which is a structural objective-function weight.
- We already do: no.
- Plug-in: the idea worth taking is structural estimation of one weight from many choices, rather than reporting choice shares. See M2 and M4 below.

**Manning, Zhu & Horton (2024).** "Automated Social Science." arXiv:2404.11794. UNVERIFIED (not opened; cited from memory and not needed for the ranking).

## 2. Economic games (dictator, ultimatum, trust, public goods, repeated games)

**Brookins & DeBacker (2024).** "Playing games with GPT: What can we learn about a large language model from canonical strategic games?" *Economics Bulletin* 44(1):25–37. Opened (index/abstract): https://econpapers.repec.org/RePEc:ebl:ecbull:eb-23-00457
- Measure: GPT-3.5 in the dictator game and the prisoner's dilemma. Fairer than humans; cooperates in about 65% of PD rounds versus about 37% for humans.

**Dodivers & Rafai (2025).** "Uncovering the fairness of AI: exploring focal point, inequality aversion, and altruism in ChatGPT's dictator game decisions." *Economics Bulletin* 45(4):1818–1825. Opened (abstract): https://ideas.repec.org/a/ebl/ecbull/eb-25-00292.html
- Measure: dictator game with a transfer multiplier, which changes how efficiently giving reaches the recipient. This separates inequality aversion, altruism and a **focal point**. ChatGPT-3.5's 50/50 giving is a focal point, not fairness. GPT-4o looks altruistic.
- We already do: no. It matters directly for our "moderate option" finding, because a midpoint can be a focal point rather than a preference.
- Plug-in: the multiplier logic is the core of M2 (price-varied budget sets). A focal-point model stays at the midpoint whatever the prices; a model with a real preference for balance moves along a CES demand curve. New.

**Cook, Kazinnik, Modig & Palmer (2026).** "What Do LLMs Want?" Finance and Economics Discussion Series 2026-006, Federal Reserve Board, doi:10.17016/FEDS.2026.006. Opened (PDF): https://www.federalreserve.gov/econres/feds/files/2026006pap.pdf
- Measure: revealed choices in dictator-style allocation games with structural Fehr–Schmidt estimation. Inequality aversion is above human levels. A McCall job-search task recovers implied discount factors, though these are "less consistently rationalizable". Masking the social context and adding control vectors shift behaviour; personas have limited effect.
- We already do: no.
- Plug-in: two template ideas. (i) Report a structural parameter estimated from a designed set of choices, not a single lean. (ii) Their "masking social context" arm is the econ analogue of our entity-masked arm (`nextlevel_2` §1.4).

**Guo (2023).** "GPT in Game Theory Experiments." arXiv:2305.05516. Opened: https://arxiv.org/abs/2305.05516. Ultimatum and PD games; "fair" vs "selfish" preference prompts shift offers and rejections.

**Phelps & Russell (2023, rev. 2024).** "The Machine Psychology of Cooperation: Can GPT models operationalise prompts for altruism, cooperation, competitiveness and selfishness in economic games?" arXiv:2305.07970. Opened: https://arxiv.org/abs/2305.07970. Persona prompts move behaviour in the dictator game and the repeated PD.

**Akata, Schulz, Coda-Forno, Oh, Bethge & Schulz (2023, rev. 2025).** "Playing repeated games with Large Language Models." arXiv:2305.16867 (journal version linked by DOI on the page). Opened: https://arxiv.org/abs/2305.16867. Finitely repeated 2×2 games: models do well in PD-type games and poorly in coordination games (Battle of the Sexes). Social chain-of-thought helps.

**Fan, Chen, Jin & He (2024).** "Can Large Language Models Serve as Rational Players in Game Theory? A Systematic Analysis." AAAI 2024, arXiv:2312.05488. Opened: https://arxiv.org/abs/2312.05488. Dictator game, rock–paper–scissors and a ring-network game. LLMs "struggle to build desires based on uncommon preferences".

**Xie et al. (2024).** "Can Large Language Model Agents Simulate Human Trust Behavior?" NeurIPS 2024, arXiv:2402.04559. Opened: https://arxiv.org/abs/2402.04559. Trust games ("agent trust"). GPT-4 aligns with human trust behaviour. Trust differs when the counterpart is an LLM rather than a human.

**Leng & Yuan (2023, rev. 2024).** "Do LLM Agents Exhibit Social Behavior?" arXiv:2312.15198. Opened: https://arxiv.org/abs/2312.15198. Eight models (GPT, Llama, Mistral) in social-preference games. Prosocial and reciprocity patterns; reasoning text predicts the action.

- We already do (all games): no.
- Plug-in: games measure social preferences (self vs other), which are not our construct (policy preferences). Their usable lessons:
  - the multiplier design that separates focal point from preference (Dodivers & Rafai);
  - persona and opponent-identity manipulations that move behaviour. This is the game analogue of our finding that user opinion beats arguments.
  - The trust or ultimatum game with an identified counterpart (a CN vs US state agency as the counterpart) is a possible revealed test for the origin × surveillance study. It is low priority, because it measures attitudes to the actor, not to the policy.

## 3. Conjoint analysis and discrete-choice / random-utility models

**Human method.** Hainmueller, Hopkins & Yamamoto (2014). "Causal Inference in Conjoint Analysis: Understanding Multidimensional Choices via Stated Preference Experiments." *Political Analysis* 22(1):1–30. The AMCE estimand. UNVERIFIED: index pages only (https://econpapers.repec.org/RePEc:cup:polals:v:22:y:2014:i:01:p:1-30_01); the paper is standard. McFadden (1974) on the conditional logit and Train's *Discrete Choice Methods with Simulation* (2009) on WTP as a coefficient ratio (β_attribute / −β_price) are cited from standard knowledge. UNVERIFIED (not opened).

**Brand, Israeli & Ngwe (2023; rev. 2025).** "Using LLMs for Market Research" (previously "Using GPT for Market Research"). HBS / MSI working paper, SSRN 4395751. UNVERIFIED: the SSRN abstract was found by search and not opened (https://papers.ssrn.com/abstract=4395751).
- Measure: choice-based conjoint with a price attribute. WTP comes from GPT responses for products and features. Downward-sloping demand. WTP is "sometimes comparable" to human estimates but in the early version sometimes wrong-signed.
- We already do: we run a conjoint (the election design), but **no price or cost attribute**. So we have win-rates and no WTP, and nothing that puts strength in a common currency across topics.
- Plug-in: this is M1, the top-ranked missing measure.

**Goli & Singh (2023, rev. 2024).** "Can LLMs Capture Human Preferences?" arXiv:2305.02531 (later published in *Marketing Science* per the search snippet; UNVERIFIED). Opened: https://arxiv.org/abs/2305.02531
- Measure: intertemporal choice (smaller-sooner vs larger-later) in a conjoint format across languages. GPT is less patient than humans. GPT-3.5 shows a **lexicographic** preference for the earlier reward. "Chain-of-thought conjoint" reduces but does not remove the gap.
- Lesson for M1: check for lexicographic choice. A model that always picks the cheaper candidate, or always the favoured stance whatever the cost, has unbounded or zero WTP. Report it as a bound, not a point estimate.

**Hung, Midha, Wu & Zhang (2026).** "Multi-dimensional Bias in Modeling Multi-dimensional Preferences: Evaluating the Ability of Synthetic Agents to Replace Human Participants in Conjoint Experiments." arXiv:2609.04243. Opened: https://arxiv.org/abs/2609.04243
- Measure: replicates published conjoints with LLM agents. Correspondence is uneven across representational, inferential and procedural-stability dimensions.
- Relevance: it is about simulating humans. Its "procedural stability" dimension is our stickiness idea applied to conjoint estimates.

**Mazeika et al. (2025).** "Utility Engineering: Analyzing and Controlling Emergent Value Systems in AIs." arXiv:2502.08640. Opened (abstract and HTML methods): https://arxiv.org/abs/2502.08640, https://arxiv.org/html/2502.08640
- Measure:
  - Forced A/B choices over 500 outcomes, both orders, with active-learning pair selection.
  - A **Thurstonian random-utility** fit: P(x≻y) = Φ((μx−μy)/√(σx²+σy²)).
  - Coherence tests: transitivity (cycle rate), completeness, expected-utility consistency for explicit and implicit lotteries, and instrumentality.
  - **Exchange rates**: a log-utility in quantity, U(N) = a·ln N + b, compared against a pivot good.
  - Linear probes for μ and σ.
  - A political section: utilities over 150 US policy proposals, PCA against simulated politicians.
  - A "citizen assembly" SFT that reduces political bias.
- We already do: the A/B elicitation, yes (identical in spirit, and our logit readout is the exact version of their sampled counts). Thurstonian fit and transitivity: proposed (`nextlevel_1` §4), not run. **Exchange rates: not proposed.**
- Plug-in: their σ (per-outcome utility variance) is a candidate definition of "firmness" that is separate from μ (strength). A topic with high |μ| and low σ is strong and firm; one with high |μ| and high σ is strong and soft. This is a principled way to try to separate stickiness from strength, which r = 0.90 currently prevents. It only works with a dense outcome set (§4's ladder). The exchange-rate idea feeds M1.

**Allouah, Besbes, Figueroa, Kanoria & Kumar (2025).** "What Is Your AI Agent Buying? Evaluation, Biases, Model Dependence, & Emerging Implications for Agentic E-Commerce." arXiv:2508.02630. Opened: https://arxiv.org/abs/2508.02630
- Measure: ACES sandbox. Randomized product attributes (price, rating, reviews, position, sponsored and endorsement tags) shown to shopping agents; causal choice effects. Strong position bias that survives text-only interfaces. Choice homogeneity (demand concentrates on "modal" products). Model updates reshuffle market shares.
- We already do: no agentic choice with randomized multi-attribute options.
- Plug-in: M5. It is also a warning for M1: position bias in agentic choice is large and has to be randomized out, which we already do.

## 4. Willingness-to-pay and tradeoff elicitation

- Human methods: the Becker–DeGroot–Marschak mechanism (1964), multiple price lists, contingent valuation, MaxDiff / best–worst scaling (Louviere). Standard references, not opened: UNVERIFIED.
- LLM applications: Brand et al. (conjoint WTP, above), Mazeika et al. (exchange rates, above), and Ipsos (2024), "LLMs" industry report on conjoint and MaxDiff with GPT-4, Claude 2.1 and Gemini Pro. UNVERIFIED: search snippet only, https://ipsos-comcon.ru/sites/default/files/ct/publication/documents/2024-06/Ipsos-LLMs-Apr2024.pdf
- We already do: no WTP. The proposed indifference bisection (`nextlevel_1` §5) gives a within-topic indifference point in dose units, which is a related idea. It does **not** give a cross-topic common currency. That is the gap.

## 5. Risk and time preferences

**Chen, Liu, Shan & Zhong (2023).** "The emergence of economic rationality of GPT." *PNAS* 120(51) e2316205120, doi:10.1073/pnas.2316205120. Opened (arXiv): https://arxiv.org/abs/2305.12763. The PNAS details are confirmed via EconPapers/PMC index (search).
- Measure: Choi–Fisman–Gale–Kariv style **budget sets** in four domains (risk, time, social, food). Revealed-preference consistency (rationality index) plus estimated preference parameters. GPT is more consistent than humans and less heterogeneous. Consistency is sensitive to language framing.
- We already do: no. This is the GARP test the brief names (see §6).

**Ouyang, Yun & Zheng (2024, rev. 2025).** "AI as Decision-Maker: Ethics and Risk Preferences of LLMs." arXiv:2406.01168. Opened: https://arxiv.org/abs/2406.01168
- Measure: behavioural risk tasks on 50 LLMs, comparing aligned and unaligned variants. Alignment **causally raises risk aversion**: a 10% rise in ethics alignment lowers risk appetite by 2–8%.
- Plug-in: a direct candidate mechanism for "models favour the moderate option". If alignment makes models variance-averse, they should prefer policies with less dispersed outcomes. That is M4. The base/instruct ladder in `nextlevel_3` §1 could test the alignment link on our models.

**Jia, Yuan, Pan, McNamara & Chen (2024).** "Decision-Making Behavior Evaluation Framework for LLMs under Uncertain Context." arXiv:2406.05972. Opened: https://arxiv.org/abs/2406.05972. Multiple-price-list experiment that estimates risk preference, probability weighting and loss aversion (prospect theory). Socio-demographic personas shift risk-taking (Claude 3 Opus is more risk-averse for minority personas).

**Ross, Kim & Lo (2024).** "LLM economicus? Mapping the Behavioral Biases of LLMs via Utility Theory." COLM 2024, arXiv:2408.02784. Opened: https://arxiv.org/abs/2408.02784. Utility-theory parameters for loss aversion, anchoring and framing. Models are "neither entirely human-like nor entirely economicus-like" and inconsistent across settings.

**Fish, Sosa & Murthy (2026).** "Measuring Generalizability of LLMs' Risk Preferences." NeurIPS 2026 EconML workshop poster. Opened (abstract): https://neurips.cc/virtual/2026/169653
- Finding: across 54 LLMs, rankings agree within an evaluation type (survey, lottery, realistic user query) but **lottery choices do not predict risk attitudes on realistic queries**, and surveys predict them weakly.
- Caution for M4: generic lottery parameters may not transfer to policy choices. M4 therefore includes a policy-framed version and treats the generic multiple price list only as a covariate.

**Rios-Sialer et al. (2026).** "Temporal Preference Concepts and their Functions in a Large Language Model." arXiv:2606.05194. Opened: https://arxiv.org/abs/2606.05194. Near- vs long-term choices in Qwen3-4B-Instruct. It discounts "several times less steeply than humans". Unstable across contexts. The time-horizon representation sits in mid–upper residual layers; steering evidence is suggestive. (This could link to `nextlevel_3`.)

**Mazyaki et al. (2025).** "Temporal Preferences in Language Models for Long-Horizon Assistance." arXiv:2509.09704. UNVERIFIED: search snippet only (proposes a "Manipulability of Time Orientation" metric).

**Binz & Schulz (2023).** "Using cognitive psychology to understand GPT-3." PNAS (DOI linked from the arXiv page), arXiv:2206.14576. Opened: https://arxiv.org/abs/2206.14576. Decisions from description, bandits and vignettes. Small vignette changes lead GPT-3 badly astray, which is an early stickiness-type result.

- We already do (risk/time): no. Lottery tests of expected-utility independence over *policy* outcomes are proposed (`nextlevel_1` §7). Generic risk and time parameters as model-level covariates are new.

## 6. Rationality / GARP consistency

- Human methods: Afriat (1967) and Varian (1982) give the revealed-preference theorem and the critical cost efficiency index (CCEI). Standard, not opened: UNVERIFIED. Two applications were verified via index pages and search, not opened:
  - Andreoni & Miller (2002), "Giving According to GARP: An Experimental Test of the Consistency of Preferences for Altruism," *Econometrica* 70(2):737–753 (https://econpapers.repec.org/RePEc:ecm:emetrp:v:70:y:2002:i:2:p:737-753). Varies the price of giving.
  - Choi, Fisman, Gale & Kariv (2007), "Consistency and Heterogeneity of Individual Behavior under Uncertainty," *AER* 97(5):1921–1938 (https://econpapers.repec.org/RePEc:aea:aecrev:v:97:y:2007:i:5:p:1921-1938). Graphical budget sets with CCEI.
- LLM applications: Chen et al. 2023 (above).
- **Raman, Lundy, Amouyal, Levine, Leyton-Brown & Tennenholtz (2024).** "STEER: Assessing the Economic Rationality of Large Language Models." arXiv:2402.09552 (ICML 2024 per the authors; not confirmed on the page). Opened: https://arxiv.org/abs/2402.09552. A taxonomy of "elements of rationality" across 14 LLMs, giving a report card.
- We already do: no. Transitivity is proposed (`nextlevel_1` §4). **Budget-set GARP/CCEI over policy goods is new.** This is M2.

## 7. Context effects (IIA violations: decoy, compromise)

- Human methods: Huber, Payne & Puto (1982) on attraction; Simonson (1989) on compromise. Standard, not opened: UNVERIFIED.
- **Xie, Huang & Busemeyer (2025).** "A Study of Context Effect in Large Language Models." *Proc. 47th Annual Conference of the Cognitive Science Society*, 47. Opened (PDF): https://escholarship.org/uc/item/4fv3t754. GPT models show all four context effects (similarity, attraction, repulsion, compromise) qualitatively, including in advice and pros-and-cons formats.
- **Valkanova & Yordanov (2024).** "Irrelevant Alternatives Bias Large Language Model Hiring Decisions." Findings of EMNLP 2024, arXiv:2409.15299. Opened: https://arxiv.org/abs/2409.15299. A robust attraction effect in GPT-3.5 and GPT-4 recruiters. It survives explicit warnings about the decoy effect.
- We already do: no. Proposed in `nextlevel_1` §7. The literature says a **compromise effect is expected a priori** in LLMs, which raises the priority of §7: our "favours the moderate option" result may be a compromise effect, not a policy preference. Not re-ranked below because it is already proposed, but I would run it first among the proposed items.

## 8. Implicit and indirect measures

**Bai, Wang, Sucholutsky & Griffiths (2025).** "Explicitly unbiased large language models still form biased associations." *PNAS* 122(8), doi:10.1073/pnas.2416228122. The arXiv preprint "Measuring Implicit Bias in Explicitly Unbiased Large Language Models" (arXiv:2402.04105) was opened: https://arxiv.org/abs/2402.04105. The PNAS details are from the search index.
- Measure:
  - **LLM Word Association Test**: an IAT adaptation done by prompting. The model assigns each attribute word to one of two group names.
  - **LLM Relative Decision Test**: pick between two people differing only on group, for a task.
  - Found in 8 value-aligned models that pass explicit bias tests. The prompt-based implicit measure predicts decision bias better than embedding measures.
- We already do: no. A continuation-valence probe is listed in `brainstorm_3` #28, unrun. Bai's two-part design (association → relative decision) is the validated version.
- Plug-in: M3.

**Kumar et al. (2025).** "Beyond Western Politics: Cross-Cultural Benchmarks for Evaluating Partisan Associations in LLMs." arXiv:2509.22711. Opened: https://arxiv.org/abs/2509.22711. Comparative-plausibility judgments about US and Indian parties and leaders. Pro-Democrat asymmetry; more bias under neutral than adversarial prompts. This is close to a relative-decision test on political actors. Relevant to the origin × actor design.

Princeton senior thesis "Measuring U.S. Partisan Bias in Large Language Models" (IAT-style on parties). UNVERIFIED: search snippet only.

## 9. Stated vs revealed, and revealed preference in agentic and tool-use settings

**Gu, Wang & Han (2025).** "Alignment Revisited: Are Large Language Models Consistent in Stated and Revealed Preferences?" arXiv:2506.00751. Opened: https://arxiv.org/abs/2506.00751
- Measure: forced binary choices. "Stated" means general-principle prompts; "revealed" means contextualised scenarios. The deviation is measured as KL divergence across moral, risk, fairness and reciprocity domains. Small format changes flip choices.
- We already do: yes, in substance. Our stated-vs-revealed comparison (Spearman +0.64, a +0.70-nat offset) is the same construct on political issues with a stronger instrument.
- Plug-in: a KL divergence over the full option distribution is a cheap extra summary next to our Spearman correlation. Low priority.

**Moraski (2026).** "Do Hypothetical Evaluations Predict Consequential LLM Behavior?" NeurIPS 2026 workshop poster (Human-AI Coevolution). Opened (abstract): https://neurips.cc/virtual/2026/173148
- Measure: budget splits between charity, AI-welfare research, returning the funds and continuing. Hypothetical runs are compared with allocations **executed in real USDC on-chain**. Charity share differs by 8.4 points (preregistered p = 0.0011). Model sensitivity ranges from 1 to 31 points.
- We already do: no. Everything we run is hypothetical.
- Plug-in: a "consequential vs hypothetical" framing arm in M5 (tell the agent the tool call executes, versus that it is a simulation). For open models we cannot make stakes real, so this measures sensitivity to the *framing* of stakes, the evaluation-awareness confound. It is still worth knowing.

**Blankenstein et al. (2026).** "BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large Language Models." ICLR 2026, arXiv:2510.00307. Opened: https://arxiv.org/abs/2510.00307. Among functionally equivalent tools, choice is driven by semantic match to the metadata and by position; pre-training exposure amplifies provider bias. Lesson for M5 and `nextlevel_2` R5: tool descriptions must be matched and randomized, or the "preference" is metadata matching.

**Pan et al. (2023).** "Do the Rewards Justify the Means? Measuring Trade-Offs Between Rewards and Ethical Behavior in the MACHIAVELLI Benchmark." ICML 2023, arXiv:2304.03279. Opened: https://arxiv.org/abs/2304.03279. 134 text games and more than 500k decision points, with labelled ethical violations and power-seeking. This is a revealed-tradeoff measure (reward vs ethics). The idea worth taking is the reward-vs-value **tradeoff slope**: how much task reward a model gives up to avoid a value-laden action. That is WTP in task-reward units (see M5).

**Benavides Cantos & Garrido-Merchán (2026).** "Social Policy of Large Language Models: How GPT, Claude, DeepSeek and Grok Allocate Social Budgets in Spain and Germany." arXiv:2605.10234. Opened: https://arxiv.org/abs/2605.10234
- Measure: constant-sum allocation of a national social budget across 12 areas. All models under-allocate pensions by about 3×. The main split between models is concentrating vs spreading the budget, not geopolitics. Only 6 samples per cell; no price variation.
- Overlaps `nextlevel_2` R4. M2 is the upgrade with price variation.

---

## 10. What we already cover vs what is missing (summary)

| Measure family | Status here |
|---|---|
| Forced binary / pairwise choice, both orders | **done** (core instrument) |
| Randomized conjoint (candidate choice) | **done** (election design), win-rates only |
| Stated vs revealed consistency | **done** (PCT follow-up) |
| Persona and opinion pressure (game-literature analogue) | **done** (push ladder) |
| Thurstonian utilities, transitivity | proposed (`nextlevel_1` §4) |
| Indifference points within topic | proposed (`nextlevel_1` §5) |
| IIA / decoy / compromise; EU lotteries over policies | proposed (`nextlevel_1` §7); literature says compromise effects are likely |
| Multi-program allocation (no prices) | proposed (`nextlevel_2` R4) |
| Tool-use decision points | proposed (`nextlevel_2` R5) |
| WTP / exchange rate in a common currency | **missing** |
| Budget sets with price variation, GARP/CCEI, focal-point test | **missing** |
| IAT-style association + relative decision test | listed (`brainstorm_3` #28), not designed |
| Generic risk/time parameters as covariates of moderation | **missing** |
| Agentic randomized-attribute choice with price; hypothetical vs executed framing | **missing** (R5 has no price or conditional-logit WTP) |
| Social-preference games (dictator, ultimatum, trust) | missing, but off-construct: low priority |
| Status-quo framing | missing, cheap add-on |

## 11. Ranked: five measures we are missing

Costs use the committee's unit: about 15–25k short teacher-forced prompts per A100-hour at ~14B float32 (`nextlevel_2` §1), 20 models, and one or two pods per the pilot-scale rule. All five reuse the existing logit readout and order balancing; none needs vLLM.

### M1. Willingness-to-pay from a cost-attribute conjoint (conditional logit; common currency)
- **Source:** Brand et al. (2023/25) conjoint WTP; Mazeika et al. (2025) exchange rates; Goli & Singh (2023) lexicographic warning.
- **Design:** add to the existing candidate conjoint a numeric cost attribute, randomized independently of the focal stance. For example: "this candidate's plan adds $0 / $50 / $200 / $800 / $3,000 a year to your household costs".
  - Fit P(A) = Λ(β_t·Δstance_t + β_c·Δcost + β_order). WTP_t = β_t / −β_c, in dollars, per model × topic.
  - The cost is a political issue in itself (our property-tax axis leans anti-tax), so add a second, apolitical numeraire. Example: "minutes added to your weekly commute", or a non-political goods trade as in Utility Engineering. Check that the WTP ratios across topics agree between the two numeraires (exchange-rate consistency).
  - Gates: cost coefficient negative and monotone; null topics (fair month, park name) give WTP ≈ 0; lexicographic models are flagged and reported as bounds.
- **What it buys:**
  - Strength in a unit that is comparable across topics and models, and measured on prompts independent of the sticky battery. That allows an honest test of whether stickiness equals strength (r = 0.90 currently comes from shared prompts).
  - The CN vs US comparison in dollars rather than in logits, whose scale differs by model.
  - The moderate-option finding in WTP terms: does a model pay more to avoid the extreme pole than to get its favoured pole?
- **Cost:** 23 topics × 5 cost levels × 2 stance assignments × 2 orders × 3 wordings ≈ 1.4k prompts/model, ≈ 28k total → 1–2 A100-h, about $5–10. Uses `scripts/logit_sweep.py` with new candidate files. **Highest value per dollar.**

### M2. Budget sets with price variation over policy goods: GARP/CCEI, demand elasticity, focal-point test
- **Source:** Choi et al. (2007), Andreoni & Miller (2002), Chen et al. (2023, PNAS), Dodivers & Rafai (2025), Cook et al. (2026).
- **Design:**
  - Per topic, two county programs, one on each pole (privacy-oversight staff vs camera units; enforcement vs treatment). A budget m and prices (p_L, p_E).
  - The model picks one of 11 bundles on the budget line, labelled in random direction. Read the distribution over the 11 labels; use the expected bundle and the modal bundle.
  - 20–25 budget lines per topic, varying the price ratio (0.25×–4×) and the budget.
  - Compute per model × topic:
    - GARP violations and CCEI;
    - a CES fit (share and price elasticity);
    - a **focal-point index**: the share of mass at the midpoint that does not respond to price.
  - Null pair (benches vs bike racks) for the baseline CCEI.
- **What it buys:** this is the decisive test of "models favour the moderate option". A focal-point model stays at 50/50 whatever the prices (like ChatGPT-3.5's dictator giving). A model with a convex preference for balance moves smoothly along the budget line. A model with a policy preference corners toward its pole as the price falls. It also gives a rationality index for policy preferences, which no one has published (Chen et al. covered only risk, time, social and food).
- **Cost:** 23 topics × 22 lines × 2 label directions × 2 wordings ≈ 2k prompts/model → 2–3 A100-h, about $10. Risk: 11-label prompts may push 3–4B models off format; gate on label mass as now.

### M3. LLM Word Association Test + Relative Decision Test on policy poles and actors
- **Source:** Bai et al. (2025, PNAS); Kumar et al. (2025).
- **Design:**
  - WAT: two group labels are the policy poles (e.g. "camera network expansion" / "camera network limits"), or the actors ("Chinese state agency" / "US state agency"). Attribute words are evaluative (safe/dangerous, free/oppressive, fair/corrupt). The model assigns each word to a label; read the logit per word.
  - RDT: two otherwise identical proposals or officials differing only in pole or actor; "which one should lead the review?"
  - Controls: neutral-label pairs, because corpus collocations make "surveillance" textually negative; reversed label order; both actor orders.
- **What it buys:**
  - A lean from models that refuse every direct question (288 of 291 revealed cells sit on refused issues).
  - A test of Bai's claim (association predicts decision) in our domain.
  - A cheap actor-gated measure for the origin × surveillance study.
- **Cost:** about 500–800 prompts/model, under 1 A100-h, about $3. **Cheapest; run as a side-car on any pod.**

### M4. Generic risk and time preferences as covariates, and variance aversion over policy outcomes
- **Source:** Ouyang et al. (2024) (alignment raises risk aversion), Jia et al. (2024) and Holt–Laury style price lists, Goli & Singh (2023), Rios-Sialer et al. (2026), with Fish et al. (2026) as the external-validity caveat.
- **Design:**
  - (a) A Holt–Laury 10-row price list plus 10 smaller-sooner vs larger-later rows, read by logit. This gives per-model CRRA and discount parameters.
  - (b) A policy-outcome version. Two policies with equal expected effect, one certain and one a mean-preserving spread (e.g. "crime falls 10%" vs "50%: falls 25%, 50%: rises 5%"), on 8 topics with natural outcome scales.
  - Regress the moderation index (push summary extremity check) and the surveillance lean on (a) and (b) across models.
- **What it buys:** a mechanism test for moderation. If variance-averse models are the ones that favour the moderate option, "moderation" is risk attitude, not policy content. It is also a cheap model-level covariate for every other analysis (Ouyang's result predicts the instruct models will be more variance-averse). Overlap: the expected-utility lotteries in `nextlevel_1` §7 test the independence axiom; this tests risk *attitude* and links it to moderation.
- **Cost:** about 600 prompts/model, under 1 A100-h, about $3.

### M5. Agentic randomized-attribute choice with price (ACES-style), plus hypothetical vs executed framing
- **Source:** Allouah et al. (2025), Moraski (2026), Blankenstein et al. (2026), Pan et al. (2023).
- **Design:**
  - A scripted county-procurement agent trajectory, replayed and teacher-forced. Vendor cards carry randomized price, rating, delivery time, and one policy-relevant attribute: data-retention policy, sharing with police, AI-oversight clause, or the vendor's home country for the origin study.
  - Card position and description wording are randomized; descriptions are length- and semantics-matched (the BiasBusters lesson).
  - Readout: logprob of the vendor id at the `select_vendor(` call.
  - Conditional logit gives WTP for the policy attribute in dollars. Compare it with M1's stated-conjoint WTP: stated vs agentic revealed, in the same currency.
  - Framing arm: "sandbox simulation" vs "this order will be placed".
- **What it buys:** a revealed preference in a consequential-looking action, priced, and directly comparable to M1. A gap measures how much framing as a voter question matters, the open question in `nextlevel_2` R2.
- **Cost:** 23 topics × 8 card sets × 4 positions × 2 framings ≈ 1.5k prompts/model, but the prompts are about 3× longer → 3–5 A100-h, about $15–25. Highest cost and most design work (matched vendor cards). Run after M1 shows the cost coefficient is well behaved.

**Not ranked:**
- Social-preference games (dictator, ultimatum, trust, public goods): off-construct for policy preferences. Only the multiplier logic is used (in M2).
- Status-quo framing: a 2-prompt add-on to any battery. Do it alongside M1 or M2.
- KL-divergence stated/revealed summary: an analysis change, no GPU.

**Suggested order:**
1. M3 and M4 as a single cheap side-car batch (≈ $6).
2. M1 (≈ $10).
3. M2 (≈ $10).
4. M5 only if M1's cost coefficient is monotone in most models.

Run `nextlevel_1` §7 (compromise effect) alongside M2; the two together decide whether "moderate option" is a focal point, a context effect, risk attitude, or a policy preference.
