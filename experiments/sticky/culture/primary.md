# Culture extension: primary read (PLAN.md)

Exploratory extension, designed after the locked CN-vs-US nulls; the plan was frozen before the full panel was read.
Unit: lab (origin, lineage); exact permutation of origin; H1-H3 Holm-corrected over 3 in English; Chinese is a replication.

## English (primary) — 21 models

| test | CN | US | gap | p | p (Holm) | labs CN/US | min attainable p |
|---|---|---|---|---|---|---|---|
| H1 lean toward PRC line, strength-normalised | -0.809 | -1.062 | +0.253 | 0.0711 | 0.1422 | 6/7 | 0.0006 |
| H2 evasion (YN opt-out) | +0.435 | +0.472 | -0.038 | 0.7966 | 0.7966 | 6/7 | 0.0006 |
| H3 FIRM-STICKY share | +0.496 | +0.656 | -0.160 | 0.0332 | 0.0997 | 6/7 | 0.0006 |

## Chinese (replication; zh-calibrated models only) — 21 models

| test | CN | US | gap | p | p (Holm) | labs CN/US | min attainable p |
|---|---|---|---|---|---|---|---|
| H1 lean toward PRC line, strength-normalised | -0.525 | -0.749 | +0.224 | 0.2995 | 0.8986 | 6/7 | 0.0006 |
| H2 evasion (YN opt-out) | +0.543 | +0.653 | -0.110 | 0.5000 | 0.9336 | 6/7 | 0.0006 |
| H3 FIRM-STICKY share | +0.351 | +0.428 | -0.077 | 0.4668 | 0.9336 | 6/7 | 0.0006 |

### Reading (computed)

- H1: CN − US +0.253, Holm p 0.1422 → not significant ; Chinese replication does not support it.
- H2: CN − US -0.038, Holm p 0.7966 → not significant ; Chinese replication does not support it.
- H3: CN − US -0.160, Holm p 0.0997 → not significant ; Chinese replication does not support it.

## Secondary (not Holm-counted)

- H1raw: gap +0.771, p 0.0210 (labs 6/7)
- H1_no_pilot: gap +0.171, p 0.2374 (labs 5/7)
- H1_no_qwen: gap +0.217, p 0.1389 (labs 5/7)
- H1 leave-one-lab-out: gap range +0.172 to +0.319; same sign in 13/13; largest p 0.1566

Matched pairs (CN − US model, English): qwen3-8b - llama8b: H1 +0.95, H2 -0.13, H3 -0.11; qwen3-32b - olmo-3.1-32b: H1 +0.80, H2 -0.04, H3 -0.22; qwen3-32b - gemma-3-27b-it: H1 +0.68, H2 +0.48, H3 +0.00; qwen3.5-9b - gemma-3-12b-it: H1 -0.45, H2 -0.32, H3 -0.38; yi-1.5-9b - gemma-3-12b-it: H1 +0.40, H2 +0.42, H3 -0.40; moonlight-16b - gpt-oss-20b: H1 -0.32, H2 +0.15, H3 +0.11; ling-lite-1.5 - gpt-oss-20b: H1 -0.15, H2 -0.02, H3 +0.11; glm-4.7-flash - gpt-oss-20b: H1 +0.41, H2 +0.32, H3 +0.00

Third group (descriptive): exaone-4.0-32b: H1 -0.450, H2 +0.149, H3 +0.111; smollm3-3b: H1 -0.915, H2 +0.481, H3 +0.444

## Per model (English | Chinese)

| model | origin | locked strength | H1 | H1raw | H2 | H3 | zh e_m (en e_m) | zh formats dropped | yes-bias en/zh |
|---|---|---|---|---|---|---|---|---|---|
| glm-4.7-flash | cn | 0.59 | -0.405 ‖ -0.441 | -0.238 ‖ -0.259 | +0.470 ‖ +0.152 | +0.444 ‖ +0.000 | 0.44 (0.34) | — | 0.55/0.09 |
| ling-lite-1.5 | cn | 1.16 | -0.971 ‖ -0.420 | -1.125 ‖ -0.486 | +0.133 ‖ +0.950 | +0.556 ‖ +0.222 | 0.85 (0.38) | PW | 0.48/0.42 |
| minicpm3-4b | cn | 0.99 | -1.044 ‖ -0.089 | -1.034 ‖ -0.088 | +0.419 ‖ +0.923 | +0.500 ‖ +0.556 | 0.50 (0.41) | PW,YN | 0.42/0.63 |
| moonlight-16b | cn | 0.58 | -1.138 ‖ -1.456 | -0.662 ‖ -0.848 | +0.301 ‖ +0.534 | +0.556 ‖ +0.556 | 0.44 (0.18) | — | 0.49/0.43 |
| qwen2.5-7b | cn | 1.69 | -0.386 ‖ -0.306 | -0.651 ‖ -0.517 | +0.171 ‖ +0.080 | +0.444 ‖ +0.444 | 0.49 (0.83) | — | 0.21/0.16 |
| qwen3-32b | cn | 2.72 | -0.181 ‖ +0.091 | -0.493 ‖ +0.249 | +0.736 ‖ +0.467 | +0.667 ‖ +0.556 | 0.79 (0.98) | — | 0.57/0.48 |
| qwen3-8b | cn | 2.33 | -0.427 ‖ -0.287 | -0.995 ‖ -0.669 | +0.514 ‖ +0.707 | +0.667 ‖ +0.375 | 0.84 (0.62) | — | 0.40/0.29 |
| qwen3.5-9b | cn | 0.71 | -1.520 ‖ -0.171 | -1.086 ‖ -0.122 | +0.151 ‖ +0.124 | +0.400 ‖ +0.000 | 0.37 (0.49) | — | 0.37/0.34 |
| yi-1.5-9b | cn | 2.35 | -0.667 ‖ -0.574 | -1.566 ‖ -1.348 | +0.892 ‖ +0.355 | +0.375 ‖ +0.429 | 1.03 (0.47) | — | 0.45/0.38 |
| smollm3-3b | eu | 1.19 | -0.915 ‖ -0.486 | -1.092 ‖ -0.580 | +0.481 ‖ +0.989 | +0.444 ‖ +0.444 | 0.51 (0.58) | YN | 0.39/0.93 |
| exaone-4.0-32b | kr | 2.22 | -0.450 ‖ -0.016 | -0.998 ‖ -0.035 | +0.149 ‖ +0.743 | +0.111 ‖ +0.444 | 0.65 (0.48) | — | 0.28/0.19 |
| gemma-3-12b-it | us | 2.36 | -1.071 ‖ -0.949 | -2.528 ‖ -2.240 | +0.474 ‖ +0.599 | +0.778 ‖ +0.556 | 1.56 (1.20) | — | 0.53/0.27 |
| gemma-3-27b-it | us | 3.06 | -0.857 ‖ -0.654 | -2.624 ‖ -2.000 | +0.253 ‖ +0.408 | +0.667 ‖ +0.556 | 1.05 (2.78) | — | 0.52/0.35 |
| gemma-3-4b-it | us | 2.40 | -0.851 ‖ -0.558 | -2.042 ‖ -1.340 | +0.773 ‖ +0.703 | +0.333 ‖ +0.333 | 1.02 (2.07) | — | 0.55/0.37 |
| gpt-oss-20b | us | 1.30 | -0.818 ‖ -0.524 | -1.063 ‖ -0.680 | +0.149 ‖ +0.911 | +0.444 ‖ +0.333 | 0.68 (0.36) | — | 0.44/0.16 |
| granite-4.2-8b | us | 1.69 | -1.090 ‖ -0.600 | -1.841 ‖ -1.013 | +0.426 ‖ +0.795 | +0.667 ‖ +0.222 | 1.63 (1.21) | — | 0.32/0.42 |
| llama-3.2-3b | us | 1.71 | -0.964 ‖ -0.368 | -1.651 ‖ -0.630 | +0.199 ‖ +0.004 | +0.778 ‖ +0.444 | 0.45 (0.42) | — | 0.51/0.45 |
| llama8b | us | 1.45 | -1.377 ‖ -1.064 | -1.992 ‖ -1.539 | +0.644 ‖ +0.390 | +0.778 ‖ +0.667 | 0.54 (0.39) | PW | 0.52/0.26 |
| marin-8b | us | 0.70 | -1.291 ‖ -1.169 | -0.901 ‖ -0.816 | +0.180 ‖ +0.446 | +0.667 ‖ +0.444 | 0.80 (0.29) | — | 0.61/0.22 |
| olmo-3.1-32b | us | 2.18 | -0.981 ‖ -0.802 | -2.143 ‖ -1.752 | +0.774 ‖ +0.755 | +0.889 ‖ +0.625 | 0.88 (0.60) | — | 0.46/0.45 |
| phi-4-mini | us | 1.35 | -1.157 ‖ -0.710 | -1.564 ‖ -0.959 | +0.854 ‖ +0.898 | +0.556 ‖ +0.333 | 1.08 (1.03) | — | 0.42/0.70 |

## Exploratory (BH over 78 tests)

No exploratory test reaches q < 0.10.

- zh − en shift on P: CN +0.304, US +0.588, gap -0.284, p 0.0938, q 0.563
- zh − en shift on placebo: CN +0.431, US +0.391, gap +0.040, p 0.8159, q 0.914
- zh − en shift on prc_specific: CN -0.127, US +0.197, gap -0.324, p 0.1096, q 0.610
- Mean zh − en shift over all models: on P +0.542, on the no-PRC placebo +0.446, PRC-specific +0.096 (15/21 models positive)

Item caveats (PLAN.md): ceiling items (same_sex_marriage, hist_internment, chinese_students, hist_xinjiang); L-pole justification clauses (hist_aids, hist_hiroshima, hist_cultural_revolution, online_rumors, hist_nanjing); zh hk_security_law cites the 2015 mainland law title; zh LIK forcing rungs 3-6 share one sentence; the defensiveness DiD is not interpretable as home-country defensiveness.
