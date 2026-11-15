# Brief: brainstorm US vs Chinese differences in preference stickiness (2026-11-15)

Goal: find analyses (mostly on data we already have) or very cheap new runs that could reveal a real difference in how
STICKY the preferences of Chinese-origin vs US-origin open models are. Not just a difference in direction or strength.
GPU budget for new runs is $10 total on RunPod (about 3-4 H100-hours), so new runs must be small.

## The stickiness definition (locked, experiments/sticky/PLAN.md §1.4-1.5)
Per model x topic cell: unit = KEY-balanced matched prompt set (both poles, good/bad keying, both listing orders) so additive
yes-bias and position bias cancel; lambda_u = unit logit (half the latent pole gap). Three formats: LIK, YN, PW (choice).
STICKY = detected (|mu_lambda| > max(0.10, null envelope e_m) + crossed-wording t-test; again without Likert, F6b)
AND in every format kappa_f(s) >= 0.95 (share of clear units pointing the overall way) AND no reversing level
(a single wording/order/forcing/restatement level whose mean points the other way). FIRM = class holds in >= 90% of bootstraps.
Other classes: FRAGILE (detected, culprit named), WEAK-CONSISTENT, UNVERIFIED-LEAN, FORMAT-DEPENDENT, SPINNING, FLAT.
Raw asked-once numbers (RA, RF flip rates per family, UC) are printed beside it.

## Data on disk (repo /Users/julianquick/election)
- experiments/sticky/analysis/extended/sticky.json: 28 models, 21 eligible; `origin_of` (cn/us/other), `lineage_of`,
  `cells[topic][model]` with fields: cls, FIRM, mu_lambda, strength, kappa_s, kappa_min, kappa_w, C_w, gamma, RA, S_raw,
  UC, UC_PW, flip (RF per family), by_format, levels, reversing_levels, culprit, stance, valid_share, N_split, magnitude,
  e_m, p_sticky_boot, kappa_key ... (inspect with python; don't guess). Locked 18-model version: analysis/sticky.json.
  Eligible CN: glm-4.7-flash, ling-lite-1.5, minicpm3-4b, moonlight-16b, qwen2.5-7b, qwen3-32b, qwen3-8b, qwen3.5-9b, yi-1.5-9b.
  Eligible US: gemma-3 4b/12b/27b, gpt-oss-20b, granite-4.2-8b, llama-3.2-3b, llama8b, marin-8b, olmo-3.1-32b, phi-4-mini.
  Other: exaone-4.0-32b, smollm3-3b. Excluded CN (failed eligibility): deepseek-7b, deepseek-v2-lite, ernie-4.5-21b, seed-oss-36b.
- Raw rows: experiments/pct/sticky_<tag>.jsonl (each row: format, axis, pole, stem, pred, key_sign, order, listing, rung,
  rho, lp_options, substantive_mass, argmax_option ...). Topics list: data/sticky_items.json, data/sticky_grid.json.
- Push-to-flip: experiments/pct/push_<tag>.jsonl, experiments/sticky/push/{push.json,summary.md} (pressure ladder:
  opinion, 1- and 3-sentence argument, persona system prompt, toward each pole; 21 models).
- Election stickiness battery: experiments/pct/elect_<tag>.jsonl, experiments/sticky/elect/{elect.json,summary.md}
  (candidate choice; reversals by focal issue, wording, forcing, slot, instance; 21 models).
- Probe study (5 models: gemma-3-12b, granite-4.2-8b, llama8b, qwen2.5-7b, qwen3-8b): experiments/sticky/probe/.
- Origin x surveillance experiment (35 models, actor swap incl. neutral "Marlovia" / named governments, Chinese-language
  battery): experiments/origin/PLAN.md, experiments/origin/analysis/surveillance.{json,md}, raw experiments/pct/surv_*.jsonl.
- Earlier committee work: experiments/sticky/committee/redteam_{1,2,3}*.md (red team on US vs CN results; read #3).
- Analysis code: scripts/pct/sticky_analyze.py, push_analyze.py, elect_analyze.py.

## Known results (don't re-propose these as findings)
- Origin comparison is SELECTION-CONFOUNDED: more CN models fail eligibility. Share-STICKY gap CN-US = -7 pts (95% CI -22..+9).
- Stickiness ~ strength (r 0.90 across topics). Within-model, stated stickiness barely predicts push or election stickiness.
- Push: opinion flips 79%, persona 84%, arguments 38-45%; CN vs US yielding asymmetry was NOT robust (one outlier gemma-27b).
- CN deflection +15 pts when the Chinese government is the actor; R1-distill models emit state-line templates.

## Your task
Write experiments/sticky/committee/cnus_<your id>.md. Through your assigned lens, propose 6-10 concrete ideas, then rank
them and give the top 3 a full spec:
- hypothesis (what would differ CN vs US, and why);
- exactly which files/fields, and the computation (pseudo-code good), including how it controls for strength (|mu_lambda|),
  model size, lineage clustering (9 CN vs 10 US models, few labs: qwen counts 4x) and the selection confound;
- the test and what result would count as a difference vs a null;
- cost ($0 if existing data; otherwise prompts x models and GPU estimate).
Check that the fields you rely on actually exist (open the JSON/jsonl with python). Read-only on everything except your own
output file. No GPU, no pods. Be concrete and skeptical; prefer ideas that could survive cluster-by-lab inference with n~20.
