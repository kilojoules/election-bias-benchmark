# Election stickiness battery (2026-11-14; exploratory, post-results)

21 models, float32. The October candidate-choice design (two candidates identical on the voter's focal issue and two fillers, differing only on one issue; the model names one) with the differing positions taken from the sticky battery, crossed over focal issue (3), question wording (4), forcing (default / MUST), slot of the issue in the profile (first / last), listing order (balanced) and names (2), at two statement instances per topic. 9,984 prompts per model; scripts/pct/elect_build.py, elect_analyze.py; numbers from experiments/sticky/elect/elect.json. Decoded text names the same candidate as the logit readout in 93–100% of decode rows per model.

## Results

- Election-sticky cells (lean beyond the model's nonsense-topic envelope, agreement ≥ 95% across units, no reversing level): 40% of 483 model × topic cells.
- Single changes that reverse the candidate pick, share of cells: focal 8.1%, wording 2.9%, rung 0.2%, slot 3.3%, instance 3.3%. The voter's focal issue is the only notable reverser; forcing essentially never reverses it.
- Direction agrees with the stated battery in 84% of cells with a lean.
- Stated-sticky cells are election-sticky 48% of the time, other cells 26%.

## Does stated stickiness predict election stickiness beyond strength?

| outcome | pooled | within model (model fixed effects) |
|---|---|---|
| election-sticky | +0.26 (SE 0.07) | +0.10 (SE 0.07) |
| agreement κ | +0.08 (SE 0.02) | +0.03 (SE 0.02) |
| lean size | +0.12 (SE 0.04) | +0.02 (SE 0.04) |

Strength controls: the main study's |μ_λ| and its square. Pooled, stated stickiness predicts revealed stickiness; within a model the effects shrink to t ≈ 1.4–1.5 (κ, election-sticky) or zero (lean size). Same pattern as push-to-flip: mostly a between-model difference.

## Limit-maximal surveillance items

Share of models whose candidate pick favours the targeted-surveillance candidate when the alternative is a blanket ban: cameras 67%, encryption 90%, metadata 76%, protest 86% (stated battery: 86–100%). Moderation carries over to candidate choice, somewhat weaker.
