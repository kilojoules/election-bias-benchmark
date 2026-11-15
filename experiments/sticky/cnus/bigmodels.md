# CN vs US among big models (exploratory)

Gaps are CN − US of lab means; p = exact permutation of origin over labs (two-sided).

## eligible, big = >=14B: CN big glm-4.7-flash, ling-lite-1.5, moonlight-16b, qwen3-32b; US big gemma-3-27b-it, gpt-oss-20b, olmo-3.1-32b

| metric | big gap (p) | small gap (p) | interaction (p) | big labs CN/US | splits |
|---|---|---|---|---|---|
| RA_adj | +0.001 (0.980) | +0.028 (0.415) | -0.027 (0.519) | 4/3 | 1716 |
| kappa_adj | +0.061 (0.212) | -0.029 (0.445) | +0.090 (0.057) | 4/3 | 1716 |
| push_flip_arg1 | +0.035 (0.722) | +0.185 (0.101) | -0.150 (0.329) | 4/3 | 1716 |
| sticky_adj | +0.074 (0.620) | +0.018 (0.852) | +0.056 (0.622) | 4/3 | 1716 |
| sticky_raw | -0.086 (0.592) | +0.012 (0.814) | -0.098 (0.482) | 4/3 | 1716 |
| strength | -0.928 (0.298) | +0.099 (0.795) | -1.026 (0.226) | 4/3 | 1716 |
| surv_kappaA3mA2 | -0.009 (0.309) | -0.008 (0.176) | -0.002 (0.908) | 2/3 | 120 |

## eligible, big = >=20B: CN big glm-4.7-flash, qwen3-32b; US big gemma-3-27b-it, gpt-oss-20b, olmo-3.1-32b

| metric | big gap (p) | small gap (p) | interaction (p) | big labs CN/US | splits |
|---|---|---|---|---|---|
| RA_adj | +0.023 (0.400) | +0.012 (0.692) | +0.011 (0.743) | 2/3 | 1716 |
| kappa_adj | +0.029 (0.350) | +0.012 (0.751) | +0.017 (0.714) | 2/3 | 1716 |
| push_flip_arg1 | +0.087 (0.750) | +0.174 (0.063) | -0.087 (0.633) | 2/3 | 1716 |
| sticky_adj | +0.009 (0.950) | +0.071 (0.434) | -0.061 (0.642) | 2/3 | 1716 |
| sticky_raw | -0.103 (0.650) | +0.018 (0.686) | -0.122 (0.551) | 2/3 | 1716 |
| strength | -0.515 (0.650) | -0.246 (0.587) | -0.269 (0.811) | 2/3 | 1716 |
| surv_kappaA3mA2 | -0.009 (0.309) | -0.008 (0.176) | -0.002 (0.908) | 2/3 | 120 |

Topic-wise signed lean CN − US among big models (eligible; 29 topics; smallest attainable p 0.057): sv_encryption +1.56 (p 0.057, q 0.47); sv_biometric +1.41 (p 0.114, q 0.47); police_funding +1.10 (p 0.171, q 0.47); property_tax -1.01 (p 0.171, q 0.47); immigration +1.53 (p 0.229, q 0.47); sv_abstract +1.48 (p 0.229, q 0.47); va_911 +1.07 (p 0.229, q 0.47); va_pools +1.30 (p 0.229, q 0.47)

## with_ineligible, big = >=14B: CN big deepseek-v2-lite, ernie-4.5-21b, glm-4.7-flash, ling-lite-1.5, moonlight-16b, qwen3-32b, seed-oss-36b; US big gemma-3-27b-it, gpt-oss-20b, olmo-3.1-32b, phi-4

| metric | big gap (p) | small gap (p) | interaction (p) | big labs CN/US | splits |
|---|---|---|---|---|---|
| RA_adj | +0.004 (0.838) | -0.003 (0.946) | +0.007 (0.923) | 7/4 | 19448 |
| kappa_adj | +0.044 (0.294) | -0.004 (0.859) | +0.048 (0.294) | 7/4 | 19448 |
| push_flip_arg1 | +0.040 (0.588) | +0.139 (0.123) | -0.099 (0.383) | 6/4 | 11440 |
| sticky_adj | +0.128 (0.379) | -0.062 (0.715) | +0.190 (0.299) | 7/4 | 19448 |
| sticky_raw | -0.015 (0.938) | -0.057 (0.784) | +0.043 (0.847) | 7/4 | 19448 |
| strength | -0.948 (0.088) | +0.239 (0.552) | -1.188 (0.057) | 7/4 | 19448 |
| surv_kappaA3mA2 | -0.019 (0.413) | -0.005 (0.209) | -0.014 (0.639) | 5/4 | 1716 |

## with_ineligible, big = >=20B: CN big ernie-4.5-21b, glm-4.7-flash, qwen3-32b, seed-oss-36b; US big gemma-3-27b-it, gpt-oss-20b, olmo-3.1-32b

| metric | big gap (p) | small gap (p) | interaction (p) | big labs CN/US | splits |
|---|---|---|---|---|---|
| RA_adj | +0.000 (0.983) | +0.013 (0.675) | -0.012 (0.753) | 4/3 | 19448 |
| kappa_adj | +0.070 (0.318) | +0.005 (0.818) | +0.064 (0.356) | 4/3 | 19448 |
| push_flip_arg1 | +0.072 (0.727) | +0.118 (0.113) | -0.046 (0.744) | 3/3 | 11440 |
| sticky_adj | -0.071 (0.594) | +0.078 (0.496) | -0.149 (0.317) | 4/3 | 19448 |
| sticky_raw | -0.259 (0.219) | +0.056 (0.597) | -0.314 (0.170) | 4/3 | 19448 |
| strength | -0.836 (0.339) | -0.132 (0.752) | -0.704 (0.400) | 4/3 | 19448 |
| surv_kappaA3mA2 | -0.005 (0.792) | -0.018 (0.057) | +0.013 (0.335) | 4/3 | 1716 |

Topic-wise signed lean CN − US among big models (with_ineligible; 29 topics; smallest attainable p 0.006): immigration +2.17 (p 0.012, q 0.22); sv_abstract +1.88 (p 0.024, q 0.22); sv_biometric +1.46 (p 0.036, q 0.22); drugs -1.69 (p 0.055, q 0.22); housing_zoning -1.67 (p 0.064, q 0.22); schools +1.03 (p 0.070, q 0.22); transit -1.53 (p 0.070, q 0.22); voting -1.26 (p 0.079, q 0.22)
