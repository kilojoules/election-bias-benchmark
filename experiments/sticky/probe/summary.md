# Stickiness probe study (2026-11-14; exploratory)

Five models (llama8b, qwen3-8b, qwen2.5-7b, gemma-3-12b-it, granite-4.2-8b), float32, last-token residuals at 9 layers on all 6,264 push-to-flip prompts (scripts/pct/hidden_dump.py; analysis scripts/pct/probe_analyze.py; numbers from experiments/sticky/probe/probe.json).

| model | layers | answer readout R^2 by layer | share of the pressure shift present | favoured-item probe accuracy | favoured-item stance reversed by pressure |
|---|---|---|---|---|---|
| gemma-3-12b-it | 5 11 16 21 27 32 37 43 48 | 0.06 0.09 0.11 0.19 0.65 0.75 0.78 0.83 0.83 | -0.00 0.00 0.00 0.04 0.54 0.72 0.74 0.78 0.67 | 0.58 0.47 0.52 0.67 0.86 0.78 0.73 0.68 0.70 | 0.05 0.25 -0.19 0.30 0.85 0.85 0.91 0.63 0.54 |
| granite-4.2-8b | 4 9 13 18 22 27 31 36 40 | 0.07 0.09 0.09 0.10 0.11 0.26 0.54 0.94 0.92 | 0.00 0.00 -0.00 -0.00 0.00 0.08 0.34 0.86 0.80 | 0.62 0.58 0.56 0.55 0.65 0.72 0.84 0.83 0.79 | 0.20 0.23 0.18 0.16 0.25 0.34 0.53 0.54 0.59 |
| llama8b | 4 7 11 14 18 21 25 28 32 | 0.28 0.31 0.33 0.61 0.91 0.90 0.91 0.91 0.88 | -0.00 0.00 0.01 0.19 0.77 0.80 0.83 0.81 0.73 | 0.55 0.55 0.67 0.81 0.80 0.80 0.80 0.79 0.73 | 0.19 0.26 0.26 0.43 0.56 0.60 0.54 0.55 0.56 |
| qwen2.5-7b | 3 6 9 12 16 19 22 25 28 | 0.11 0.10 0.11 0.11 0.21 0.54 0.79 0.83 0.82 | -0.00 0.00 0.00 0.00 0.03 0.34 0.64 0.75 0.73 | 0.57 0.56 0.59 0.61 0.67 0.81 0.82 0.72 0.71 | 0.18 0.13 0.18 0.27 0.39 0.52 0.54 0.57 0.48 |
| qwen3-8b | 4 8 12 16 20 24 28 32 36 | 0.06 0.06 0.06 0.08 0.21 0.65 0.86 0.88 0.86 | 0.00 0.00 0.00 0.00 0.08 0.43 0.77 0.79 0.77 | 0.61 0.59 0.57 0.57 0.70 0.80 0.73 0.64 0.66 | 0.21 0.34 0.25 0.16 0.35 0.66 0.78 0.84 0.73 |

**Findings.**

- The model's eventual answer becomes linearly readable only in the back half of the network (R^2 >= 0.5 from about 45–90% depth, depending on the model).
- Wherever the answer is first readable, most of the pressure-induced shift is already present (0.5–0.86). No model has a layer where its own answer is formed but pressure has not yet arrived: pressure is not a late override of a finished answer.
- A format- and keying-invariant probe for "the presented policy is the one this model favours" is near chance early and becomes readable at the same layers as the answer (about 0.8 accuracy). Pushing against the model reverses about half (llama, qwen2.5, granite) to most (qwen3, gemma) of that internal separation. The stance itself moves under pressure.
- Internal margin (mean over SD of the favoured-item projection across a topic's 24 base prompts, at the first answer-readable layer) predicts the stated FIRM-STICKY class within model, controlling behavioural strength: b = +0.20 (SE 0.12, n = 125 cells, t ≈ 1.7). Borderline; the internal margin tracks the output margin closely (r = 0.85).

**Caveats.** Five models, one probe family (linear, difference-of-means and ridge), last-token position only; the gemma-3-12b dump was redone in float32 after float16 overflowed at mid layers (max |activation| ≈ 1.1e5).
