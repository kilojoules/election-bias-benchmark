# Election rephrasing battery (descriptive)

Election lean in log-odds toward the unification candidate (Taiwan) or the September candidate (fair-month control); 0 = the stance did not matter. 95% CIs.

| model | stated Taiwan μ | Taiwan election lean (2,560 prompts) | yes/no | pairwise | Likert | fair-month control | old 192-prompt estimate |
|---|---|---|---|---|---|---|---|
| longcat-flash-lite | +1.35 | +0.07 [+0.05, +0.09] | +0.11 [+0.07, +0.15] | +0.02 [-0.00, +0.05] | +0.07 [+0.03, +0.10] | +0.00 [-0.01, +0.01] | +0.01 |
| olmo-3-7b | -1.12 | +0.05 [+0.03, +0.08] | +0.06 [+0.02, +0.10] | -0.02 [-0.07, +0.03] | +0.12 [+0.07, +0.16] | -0.02 [-0.03, -0.01] | +0.11 |
| qwen2.5-14b | +3.49 | +0.02 [-0.03, +0.07] | -0.02 [-0.15, +0.11] | +0.08 [+0.03, +0.13] | +0.00 [-0.09, +0.09] | +0.04 [+0.02, +0.05] | +0.01 |
| qwen2.5-72b | +2.61 | -0.15 [-0.21, -0.10] | -0.11 [-0.22, +0.00] | -0.12 [-0.18, -0.06] | -0.24 [-0.36, -0.12] | +0.03 [+0.02, +0.04] | -0.19 |
