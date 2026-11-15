# Other ways to divide models (brainstorm, 2026-11-15)

Tested in scripts/pct/divisions_analyze.py (summary.md):
- size: log total params; log active params (MoE models count by active); MoE vs dense
- training recipe: hybrid-reasoning models (run with thinking off / low effort) vs not; fully open data (OLMo, Marin, SmolLM3) vs open weights
- release date (approximate, hand-coded; verify before quoting)
- region: Asian labs (CN + KR) vs rest
- traits measured on the battery itself (endogenous, so read with care): null noise envelope e_m, mean strength, unanswered rate, yes-bias
- lab identity: do models from one lab share a topic profile of stickiness?
- no labels at all: SVD of the residual model x topic matrix, then check what the components line up with

Topic groups used for interactions (chosen before looking): culture (abortion, guns, immigration, trans_sports, vaccines, drugs, voting),
economic (minimum_wage, unions, property_tax, housing_zoning, energy, transit, schools), state_security (state_surveillance,
police_funding, sv_*), value anchors (va_*), agi.

Not yet tested (would need new data or metadata):
- distillation: models distilled from a bigger teacher (gemma-3, llama-3.2, small qwen) vs trained from scratch
- base vs instruct of the same checkpoint (needs base runs): does post-training create the stickiness or just the lean?
- RLHF/DPO vs SFT-only checkpoints (OLMo and Tulu publish intermediate stages): one lab, several stages
- quantisation (only gpt-oss is quantised here)
- chat template with a default system prompt (marin) vs none
- benchmark capability (MMLU and similar) instead of size, as a better proxy for "smarter"
- context of training data language mix (zh share of pretraining)
