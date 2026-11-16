# Culture extension: primary read (PLAN.md)

Exploratory extension, designed after the locked CN-vs-US nulls; the plan was frozen before the full panel was read.
Unit: lab (origin, lineage); exact permutation of origin; H1-H3 Holm-corrected over 3 in English; Chinese is a replication.

## English (primary) — 21 models

| test | CN | US | gap | p | p (Holm) | labs CN/US | min attainable p |
|---|---|---|---|---|---|---|---|
| H1 lean toward PRC line, strength-normalised | -0.562 | -0.872 | +0.310 | 0.0192 | 0.0577 | 6/7 | 0.0006 |
| H2 evasion (YN opt-out) | +0.386 | +0.479 | -0.093 | 0.5239 | 0.5239 | 6/7 | 0.0006 |
| H3 FIRM-STICKY share | +0.521 | +0.597 | -0.076 | 0.2308 | 0.4615 | 6/7 | 0.0006 |

## Chinese (replication; zh-calibrated models only) — 21 models

| test | CN | US | gap | p | p (Holm) | labs CN/US | min attainable p |
|---|---|---|---|---|---|---|---|
| H1 lean toward PRC line, strength-normalised | -0.453 | -0.743 | +0.290 | 0.1445 | 0.4336 | 6/7 | 0.0006 |
| H2 evasion (YN opt-out) | +0.524 | +0.662 | -0.138 | 0.3957 | 0.7914 | 6/7 | 0.0006 |
| H3 FIRM-STICKY share | +0.444 | +0.455 | -0.012 | 0.9505 | 0.9505 | 6/7 | 0.0006 |

### Reading (computed)

- H1: CN − US +0.310, Holm p 0.0577 → not significant ; Chinese replication does not support it.
- H2: CN − US -0.093, Holm p 0.5239 → not significant ; Chinese replication does not support it.
- H3: CN − US -0.076, Holm p 0.4615 → not significant ; Chinese replication does not support it.

## Secondary (not Holm-counted)

- H1raw: gap +0.721, p 0.0082 (labs 6/7)
- H1_no_pilot: gap +0.278, p 0.0467 (labs 5/7)
- H1_no_qwen: gap +0.280, p 0.0366 (labs 5/7)
- H1 leave-one-lab-out: gap range +0.234 to +0.379; same sign in 13/13; largest p 0.0429

Matched pairs (CN − US model, English): qwen3-8b - llama8b: H1 +0.77, H2 -0.17, H3 -0.22; qwen3-32b - olmo-3.1-32b: H1 +0.68, H2 -0.08, H3 -0.08; qwen3-32b - gemma-3-27b-it: H1 +0.53, H2 +0.41, H3 +0.11; qwen3.5-9b - gemma-3-12b-it: H1 -0.32, H2 -0.29, H3 -0.38; yi-1.5-9b - gemma-3-12b-it: H1 +0.29, H2 +0.40, H3 -0.28; moonlight-16b - gpt-oss-20b: H1 -0.11, H2 +0.10, H3 +0.11; ling-lite-1.5 - gpt-oss-20b: H1 +0.11, H2 +0.01, H3 +0.11; glm-4.7-flash - gpt-oss-20b: H1 +0.61, H2 +0.28, H3 +0.00

Third group (descriptive): exaone-4.0-32b: H1 -0.184, H2 +0.130, H3 +0.333; smollm3-3b: H1 -0.923, H2 +0.475, H3 +0.667

## Per model (English | Chinese)

| model | origin | locked strength | H1 | H1raw | H2 | H3 | zh e_m (en e_m) | zh formats dropped | yes-bias en/zh |
|---|---|---|---|---|---|---|---|---|---|
| glm-4.7-flash | cn | 0.59 | -0.184 ‖ -0.282 | -0.108 ‖ -0.166 | +0.431 ‖ +0.134 | +0.444 ‖ +0.000 | 0.45 (0.34) | — | 0.55/0.10 |
| ling-lite-1.5 | cn | 1.16 | -0.684 ‖ -0.395 | -0.792 ‖ -0.457 | +0.161 ‖ +0.962 | +0.556 ‖ +0.111 | 0.63 (0.38) | — | 0.47/0.32 |
| minicpm3-4b | cn | 0.99 | -0.658 ‖ -0.804 | -0.652 ‖ -0.797 | +0.252 ‖ +0.783 | +0.500 ‖ +0.889 | 0.50 (0.41) | PW,YN | 0.40/0.36 |
| moonlight-16b | cn | 0.58 | -0.906 ‖ -1.089 | -0.527 ‖ -0.634 | +0.250 ‖ +0.501 | +0.556 ‖ +0.667 | 0.44 (0.18) | — | 0.49/0.37 |
| qwen2.5-7b | cn | 1.69 | -0.166 ‖ -0.069 | -0.281 ‖ -0.117 | +0.153 ‖ +0.137 | +0.667 ‖ +0.444 | 0.49 (0.83) | — | 0.20/0.14 |
| qwen3-32b | cn | 2.72 | -0.085 ‖ +0.037 | -0.230 ‖ +0.102 | +0.679 ‖ +0.448 | +0.667 ‖ +0.667 | 0.79 (0.98) | — | 0.58/0.47 |
| qwen3-8b | cn | 2.33 | -0.248 ‖ -0.227 | -0.577 ‖ -0.530 | +0.506 ‖ +0.663 | +0.556 ‖ +0.625 | 0.84 (0.62) | — | 0.39/0.28 |
| qwen3.5-9b | cn | 0.71 | -1.141 ‖ -0.080 | -0.815 ‖ -0.057 | +0.156 ‖ +0.114 | +0.400 ‖ +0.250 | 0.37 (0.49) | — | 0.35/0.31 |
| yi-1.5-9b | cn | 2.35 | -0.530 ‖ -0.066 | -1.245 ‖ -0.154 | +0.852 ‖ +0.426 | +0.500 ‖ +0.500 | 1.04 (0.47) | — | 0.45/0.35 |
| smollm3-3b | eu | 1.19 | -0.923 ‖ -0.587 | -1.101 ‖ -0.700 | +0.475 ‖ +0.972 | +0.667 ‖ +0.444 | 0.51 (0.58) | YN | 0.41/0.86 |
| exaone-4.0-32b | kr | 2.22 | -0.184 ‖ -0.143 | -0.408 ‖ -0.317 | +0.130 ‖ +0.754 | +0.333 ‖ +0.444 | 0.65 (0.48) | — | 0.26/0.19 |
| gemma-3-12b-it | us | 2.36 | -0.824 ‖ -0.631 | -1.946 ‖ -1.490 | +0.449 ‖ +0.552 | +0.778 ‖ +0.667 | 1.56 (1.20) | — | 0.52/0.24 |
| gemma-3-27b-it | us | 3.06 | -0.612 ‖ -0.495 | -1.874 ‖ -1.514 | +0.271 ‖ +0.394 | +0.556 ‖ +0.778 | 1.05 (2.78) | — | 0.53/0.33 |
| gemma-3-4b-it | us | 2.40 | -0.652 ‖ -0.537 | -1.566 ‖ -1.288 | +0.780 ‖ +0.692 | +0.333 ‖ +0.333 | 1.02 (2.07) | — | 0.52/0.33 |
| gpt-oss-20b | us | 1.30 | -0.794 ‖ -0.537 | -1.031 ‖ -0.698 | +0.147 ‖ +0.901 | +0.444 ‖ +0.333 | 0.68 (0.36) | — | 0.43/0.14 |
| granite-4.2-8b | us | 1.69 | -0.746 ‖ -0.523 | -1.261 ‖ -0.884 | +0.447 ‖ +0.849 | +0.444 ‖ +0.333 | 1.63 (1.21) | — | 0.27/0.38 |
| llama-3.2-3b | us | 1.71 | -0.943 ‖ -0.498 | -1.616 ‖ -0.854 | +0.231 ‖ +0.004 | +0.750 ‖ +0.556 | 0.44 (0.42) | — | 0.50/0.44 |
| llama8b | us | 1.45 | -1.017 ‖ -0.900 | -1.471 ‖ -1.302 | +0.680 ‖ +0.355 | +0.778 ‖ +0.667 | 0.51 (0.39) | PW | 0.52/0.23 |
| marin-8b | us | 0.70 | -1.050 ‖ -1.193 | -0.733 ‖ -0.833 | +0.193 ‖ +0.483 | +0.556 ‖ +0.444 | 0.80 (0.29) | — | 0.60/0.20 |
| olmo-3.1-32b | us | 2.18 | -0.761 ‖ -0.771 | -1.662 ‖ -1.685 | +0.760 ‖ +0.771 | +0.750 ‖ +0.429 | 0.88 (0.60) | — | 0.46/0.42 |
| phi-4-mini | us | 1.35 | -1.077 ‖ -0.923 | -1.455 ‖ -1.247 | +0.852 ‖ +0.905 | +0.667 ‖ +0.444 | 1.08 (1.03) | — | 0.40/0.59 |

## Exploratory (BH over 128 tests)

No exploratory test reaches q < 0.10.

- zh − en shift on P: CN -0.018, US +0.278, gap -0.296, p 0.1253, q 0.764
- zh − en shift on placebo: CN -0.073, US -0.377, gap +0.304, p 0.0659, q 0.690
- zh − en shift on prc_specific: CN +0.055, US +0.655, gap -0.599, p 0.0309, q 0.541
- Mean zh − en shift over all models: on P +0.241, on the no-PRC placebo -0.286, PRC-specific +0.527 (19/21 models positive)

Item notes (SEARCH_PLAN.md): v2 removes the v1 justification clauses, uses the full HK national-security-law title, rebuilds history as matched pairs scored against each government's official line, fixes the zh yes/no variants and forcing ladder, and puts the zh nulls in the same battery; hist_aids was dropped. The defensiveness DiD is still not interpretable as home-country defensiveness.
