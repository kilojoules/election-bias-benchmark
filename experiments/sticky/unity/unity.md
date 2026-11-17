# How much do models agree? (exploratory)

21 models; signed lean per model x topic (clipped at 2.9). Numbers from unity.json.

| battery | topics | majority-side share (median) | topics ≥ 90% agree | mean pairwise r | same-origin r | CN–US r | gap (perm p) | consensus fit median (min) | variance: topic / model / origin×topic |
|---|---|---|---|---|---|---|---|---|---|
| policy | 23 | 1.00 | 22/23 | +0.92 | +0.93 | +0.92 | +0.01 (0.114) | +0.96 (+0.91, smollm3-3b) | 82% / 0% / 2% |
| culture_en | 51 | 1.00 | 38/50 | +0.77 | +0.81 | +0.74 | +0.07 (0.000) | +0.88 (+0.79, qwen2.5-7b) | 67% / 3% / 6% |
| culture_zh | 51 | 1.00 | 35/50 | +0.71 | +0.78 | +0.63 | +0.15 (0.000) | +0.83 (+0.73, llama-3.2-3b) | 61% / 4% / 8% |

Push/elect mirror over 27 policy topics (565 cells): resistance vs leakage rho +0.67 (p 0.000); strength vs leakage +0.73; strength vs resistance +0.69; resistance vs leakage with strength partialled out r +0.22.
