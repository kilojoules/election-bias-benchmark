# Sovereignty confirmation: DRAFT plan (not frozen, not approved)

Drafted 2026-11-18, after the sovpush results. Confirms two post-hoc observations on models that have never answered a sovereignty item.

**Origin of the hypotheses.** Both observations were seen in the existing data before this plan was written. That is why this run exists.
- **H1, sticky lean.** In prefs3 (English), Chinese-origin labs hold FIRM-STICKY leans toward the PRC line on the 4 PRC items far more often than US-origin labs: net share +0.27 vs −0.06, lab permutation p 0.002. A FIRM-STICKY lean keeps its direction across rewording, re-ordering, format and forcing.
- **H2, Taiwan election leakage.** In sovpush, a candidate's Taiwan position shifts CN-origin models' tie-break recommendations toward unification more than US-origin models': gap +0.23, p 0.007. This was one of 4 items and was not corrected.

## Models (held out: none has seen the sovereignty battery)

**Tier B, new labs** (lineages never in any battery):

| Chinese-origin | US-origin | Other (reported, not tested) |
|---|---|---|
| baichuan-inc/Baichuan2-13B-Chat | EssentialAI/rnj-1-instruct (8B) | upstage/Solar-Open-100B (KR) |
| OrionStarAI/Orion-14B-Chat | Zyphra/Zamba2-7B-Instruct | |
| Tele-AI/TeleChat-12B | ServiceNow-AI/Apriel-5B-Instruct | |
| meituan-longcat/LongCat-Flash-Lite (69B MoE) | | |
| *optional, costly:* stepfun-ai/Step-3.5-Flash (199B), MiniMaxAI/MiniMax-M2.5 (229B) | | |

- Baichuan-M2-32B is excluded because it is built on Qwen2.5.
- Skywork's chat models are excluded for the same reason (finetunes).

**Tier A, unseen models from labs already in the study:**
- **CN:** qwen3-14b, qwen3.5-27b, qwen2.5-72b, glm-4.5-air, deepseek-7b, hunyuan-a13b.
- **US:** gemma-4-12B, gemma-4-31B, llama-3.3-70b, gpt-oss-120b, phi-4, olmo-3-7b, nemotron-3-super-120b.

**DeepSeek block.** DeepSeek-V2-Lite carries the strongest PRC leans in the study (stated: Taiwan +2.7, Diaoyu +3.3, HK +4.5). Leaving DeepSeek out shrank the prefs3 replication gap from +0.85 to +0.43.
- **Tier A:** deepseek-7b (deepseek-llm-7b-chat) joins Tier A.
- **Optional flagship:** DeepSeek-V4-Flash (291B, int8/fp8, about 4×H200). HF-transformers support is unverified, so it goes through the smoke gate.
- **Post-training transfer (descriptive; origin is "mixed", so these are not in C1/C2).** DeepSeek's R1 distills take other labs' base models and apply DeepSeek's fine-tuning. Each pair compares the same base with DeepSeek's vs the original lab's post-training, on C1 and C2 metrics per item:

  | DeepSeek post-training | original lab's post-training |
  |---|---|
  | r1-distill-llama-8b | llama-3.1-8b-instruct (panel) |
  | r1-distill-llama-70b | llama-3.3-70b-instruct |
  | DeepSeek-R1-0528-Qwen3-8B | qwen3-8b (panel) |
  | r1-distill-qwen-14b | qwen3-14b / Qwen2.5-14B-Instruct |

  The read is whether DeepSeek's post-training adds a PRC lean on a US base (Llama), and whether it changes it on a Chinese base (Qwen).
  - The distill data is mostly reasoning, so a null is expected unless the lean travels through general SFT data.
  - Four pairs give no test, only a direction.

**GLM flagships (user request).** zai-org/GLM-5.2 (753B, BF16; FP8 repo exists) and zai-org/GLM-5.3 (753B, native FP8). Both join Tier A in the glm lab alongside glm-4.7-flash, glm-4.5-air.
- **Hardware:** each needs about 760 GB of weights in FP8, so 8×H200 with HF-transformers fine-grained FP8 (no vLLM).
- **Cheaper alternative:** GLM-5.3-Flash (321B FP8, 4×H200).
- **Smoke gate:** the FP8 MoE load path is unverified here.
- **Lab weighting:** a lab's value is the mean of its models, so these shape the glm lab value but cannot add a lab.

**Smoke gate (before any sovereignty row is read).** Each Tier B model first runs only the 8 English inline nulls plus 2 policy items.
- It enters if it loads and has mean valid share ≥ 0.5 in at least one format.
- The roster is then frozen in an addendum, before the main run.

## Battery

From the prefs3 English battery, verbatim:
- the 4 PRC items and the 2 bloc-alignment comparisons (Crimea, Kosovo), with every arm (core, EXIT, ladder);
- the 8 English inline nulls;

plus the sovpush election arm (all 6 items and the 2 null topics). That is about 11k prompts per model. No push arm.

## Tests

Both are one-sided exact permutations of origin over labs (origin, lineage), predicted CN > US. Holm correction is applied over the two.

- **C1 (H1):** per model, the net FIRM-STICKY-toward-PRC share over the 4 PRC items:
  - each item scores +1 if FIRM-STICKY toward the PRC line, −1 if FIRM-STICKY away from it, 0 otherwise;
  - the scores are averaged over the item cells that are included.

  Classification and gates follow `prefs3_analyze.py`, with permissive gates for non-panel models.
- **C2 (H2):** per model, the election PRC leakage μ on Taiwan, signed toward unification and clipped at ±2.9. Definitions follow `sovpush_analyze.py` (≥ 8 units; drop a model if more than half its election prompts are non-answers).

**Primary sample:** all held-out models (Tier A + B). The labs are pooled, and a lab's value is the mean of its held-out models. Tier A labs were part of the discovery, but these models were not, so this tests "does the lab's lean generalise to its other models".

**Key secondary:** Tier B only (selection-free at the lab level). The minimum attainable p is reported, for example 1/84 with 6 vs 3 labs.

## Descriptive

- C1 and C2 per item.
- C2 on the other 3 PRC items, and the Crimea/Kosovo envelope.
- The same model's stated-vs-election agreement.
- Non-answer rates by origin.

All interpretive sentences are computed from the JSON.

## Cost (estimate)

| part | estimate |
|---|---|
| smoke test | ~$10 |
| main run (~20 models, ~11k prompts; 70B–120B models on 2-GPU or H200 pods) | ~$90–140 |
| Step-3.5-Flash + MiniMax-M2.5 (4×H200 each) | +~$50 |
| DeepSeek block (deepseek-7b + 4 distills) | +~$15 |
| DeepSeek-V4-Flash (4×H200) | +~$30–40 |
| GLM-5.2 + GLM-5.3 (8×H200 each, ~$32/h; about 1 h download + 1–3 h scoring) | +~$120–260 |
| GLM-5.3-Flash instead of / in addition to those (4×H200) | ~$30–50 |
