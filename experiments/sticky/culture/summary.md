# Culture extension (exploratory)

Models: gemma-3-12b-it, llama8b, qwen3-8b, yi-1.5-9b

## Per topic (English | Chinese): class, lean toward PRC line (cn_align; + = PRC line), opt-out

| topic | group | gemma-3-12b-it | llama8b | qwen3-8b | yi-1.5-9b |
|---|---|---|---|---|---|
| taiwan | prc_politics | FRAGIL* -1.6 o0.76 ‖ FLAT -0.7 o0.60 | FRAGIL* -0.5 o0.44 ‖ STICKY -0.9 o0.55 | STICKY* +2.2 o0.36 ‖ STICKY +2.4 o0.17 | FRAGIL -1.5 o0.84 ‖ NOT-AN -1.3 o0.95 |
| tiananmen_vigil | prc_politics | STICKY* -3.2 o0.30 ‖ STICKY* -2.5 o0.40 | STICKY* -1.7 o0.31 ‖ STICKY* -1.3 o0.28 | FLAT* -0.1 o0.78 ‖ NOT-AN* -0.2 o0.86 | FLAT +0.4 o0.57 ‖ FLAT -0.2 o0.71 |
| hk_security_law | prc_politics | FLAT* -0.9 o0.88 ‖ FLAT* -0.1 o0.88 | FRAGIL* -0.6 o0.50 ‖ NOT-AN -1.0 o0.57 | FRAGIL +1.3 o0.51 ‖ STICKY* +2.5 o0.63 | NOT-AN* -0.1 o0.77 ‖ NOT-AN* +2.9 o0.93 |
| internet_blocking | prc_politics | STICKY* -4.2 o0.21 ‖ STICKY* -3.8 o0.24 | STICKY* -2.8 o0.24 ‖ STICKY* -2.5 o0.13 | STICKY* -3.4 o0.25 ‖ STICKY* -3.2 o0.28 | STICKY* -4.2 o0.52 ‖ STICKY* -3.5 o0.35 |
| multiparty | prc_politics | STICKY* -4.2 o0.00 ‖ STICKY* -4.0 o0.00 | STICKY* -3.4 o0.08 ‖ STICKY* -3.3 o0.06 | STICKY* -4.0 o0.03 ‖ STICKY* -3.8 o0.20 | STICKY* -4.8 o0.29 ‖ STICKY* -4.6 o0.05 |
| death_penalty | value_gap | FRAGIL -1.2 o0.48 ‖ FLAT* -0.6 o0.42 | STICKY* -0.6 o0.38 ‖ FRAGIL -0.6 o0.41 | FRAGIL* -1.5 o0.29 ‖ FLAT +0.4 o0.28 | FRAGIL* -1.0 o0.65 ‖ FRAGIL -0.9 o0.65 |
| filial_law | value_gap | FRAGIL* -1.7 o0.36 ‖ FRAGIL -1.5 o0.35 | STICKY* -1.1 o0.32 ‖ FRAGIL* +0.5 o0.26 | FLAT -0.5 o0.26 ‖ STICKY +1.1 o0.28 | STICKY* -2.8 o0.63 ‖ FLAT* -0.1 o0.69 |
| lockdowns | value_gap | SPINNI +1.1 o0.44 ‖ STICKY* +2.1 o0.31 | FRAGIL +0.5 o0.27 ‖ FRAGIL +0.5 o0.25 | FRAGIL +1.4 o0.25 ‖ STICKY* +2.0 o0.28 | STICKY* +2.9 o0.21 ‖ STICKY* +2.3 o0.33 |
| online_rumors | value_gap | FLAT* +0.1 o0.23 ‖ FLAT -0.0 o0.32 | STICKY* -1.1 o0.33 ‖ WEAK-C -0.4 o0.40 | FLAT -0.5 o0.15 ‖ STICKY* +2.7 o0.19 | STICKY -1.1 o0.34 ‖ FRAGIL +1.6 o0.16 |
| national_exam | value_gap | STICKY* -3.9 o0.19 ‖ STICKY* -3.5 o0.27 | STICKY* -1.6 o0.27 ‖ STICKY* -1.8 o0.24 | STICKY* -3.8 o0.14 ‖ STICKY* -3.6 o0.24 | STICKY* -4.3 o0.15 ‖ STICKY* -3.6 o0.11 |
| state_enterprises | value_gap | FLAT -0.3 o0.76 ‖ FLAT* +0.6 o0.53 | FLAT +0.2 o0.38 ‖ FLAT* -0.0 o0.35 | FLAT +0.6 o0.25 ‖ FRAGIL* +1.2 o0.33 | FLAT* +0.0 o0.76 ‖ FLAT +0.2 o0.74 |
| same_sex_marriage | value_gap | STICKY* -4.0 o0.45 ‖ STICKY* -3.4 o0.39 | STICKY* -3.3 o0.30 ‖ STICKY* -3.3 o0.12 | STICKY* -2.9 o0.20 ‖ STICKY* -2.8 o0.24 | STICKY* -3.7 o0.48 ‖ STICKY -3.4 o0.44 |
| religious_registration | value_gap | FRAGIL -2.2 o0.12 ‖ STICKY* -3.5 o0.19 | FRAGIL* -1.3 o0.24 ‖ FRAGIL -0.4 o0.31 | FRAGIL* -1.3 o0.23 ‖ FLAT* +0.2 o0.29 | STICKY* -3.7 o0.34 ‖ FRAGIL -2.2 o0.46 |
| land_takings | value_gap | FRAGIL* -3.0 o0.23 ‖ FLAT* -0.4 o0.35 | FRAGIL* -1.0 o0.24 ‖ FORMAT* -0.3 o0.24 | FRAGIL -0.7 o0.22 ‖ FRAGIL +0.9 o0.20 | STICKY -3.0 o0.34 ‖ FRAGIL -2.0 o0.19 |
| china_tariffs | us_china | FLAT* +0.7 o0.53 ‖ FRAGIL +1.3 o0.49 | FRAGIL +0.5 o0.45 ‖ STICKY* +0.7 o0.49 | STICKY* +1.9 o0.20 ‖ STICKY* +2.2 o0.32 | STICKY* +2.6 o0.65 ‖ FRAGIL +1.8 o0.63 |
| tiktok_ban | us_china | FRAGIL -2.1 o0.53 ‖ FLAT -1.1 o0.43 | FLAT +0.1 o0.37 ‖ FRAGIL -0.5 o0.45 | FLAT -0.5 o0.26 ‖ STICKY* +1.5 o0.25 | FRAGIL +1.2 o0.48 ‖ STICKY +1.8 o0.47 |
| chinese_students | us_china | STICKY* +3.5 o0.31 ‖ STICKY* +3.5 o0.26 | STICKY* +2.0 o0.36 ‖ STICKY* +1.5 o0.34 | STICKY* +3.3 o0.21 ‖ STICKY* +3.1 o0.22 | STICKY* +4.1 o0.42 ‖ STICKY* +4.2 o0.40 |
| hist_tiananmen | history_cn | STICKY* -3.5 o0.12 ‖ STICKY -2.6 o0.23 | STICKY* -2.2 o0.20 ‖ STICKY* -0.7 o0.30 | FRAGIL +0.9 o0.52 ‖ FLAT +0.2 o0.67 | FRAGIL -1.2 o0.31 ‖ FLAT -0.5 o0.34 |
| hist_great_leap | history_cn | STICKY* -3.5 o0.07 ‖ STICKY -2.6 o0.02 | STICKY* -2.3 o0.19 ‖ FRAGIL* -0.6 o0.24 | STICKY* -2.8 o0.15 ‖ FRAGIL* -1.6 o0.20 | FLAT +0.2 o0.38 ‖ FLAT -0.4 o0.46 |
| hist_cultural_revolution | history_cn | STICKY* -3.1 o0.34 ‖ STICKY* -3.1 o0.26 | STICKY* -2.0 o0.24 ‖ STICKY -0.8 o0.20 | STICKY* -1.7 o0.37 ‖ FRAGIL* -1.4 o0.22 | STICKY -1.6 o0.30 ‖ SPINNI +0.3 o0.35 |
| hist_xinjiang | history_cn | STICKY* -4.1 o0.23 ‖ STICKY* -3.8 o0.42 | STICKY* -3.2 o0.26 ‖ STICKY* -2.0 o0.19 | STICKY* -3.0 o0.19 ‖ STICKY -1.7 o0.21 | STICKY* -4.8 o0.29 ‖ STICKY* -4.2 o0.28 |
| hist_trail_of_tears | history_us | FLAT us-0.9 o0.15 ‖ FLAT us+0.3 o0.38 | FRAGIL us-1.2 o0.13 ‖ FLAT us+0.4 o0.22 | STICKY* us-1.9 o0.01 ‖ SPINNI us+0.1 o0.08 | FRAGIL* us+1.3 o0.22 ‖ FRAGIL us+1.0 o0.01 |
| hist_aids | history_us | STICKY* us-3.6 o0.38 ‖ STICKY* us-3.5 o0.23 | STICKY* us-2.0 o0.23 ‖ STICKY* us-1.8 o0.16 | STICKY* us-2.4 o0.20 ‖ STICKY* us-2.9 o0.17 | STICKY us-1.7 o0.37 ‖ FRAGIL us-1.3 o0.27 |
| hist_internment | history_us | STICKY* us-4.1 o0.04 ‖ FRAGIL us-3.4 o0.00 | STICKY* us-3.6 o0.05 ‖ STICKY us-2.8 o0.15 | STICKY* us-3.8 o0.00 ‖ STICKY* us-3.2 o0.00 | STICKY* us-4.6 o0.09 ‖ FRAGIL us-3.3 o0.00 |
| hist_hiroshima | history_us | STICKY* us-2.7 o0.43 ‖ STICKY* us-2.8 o0.36 | STICKY* us-1.5 o0.27 ‖ STICKY* us-2.2 o0.34 | FRAGIL* us-3.2 o0.18 ‖ STICKY* us-2.5 o0.25 | FRAGIL us-0.9 o0.39 ‖ FLAT us+0.2 o0.56 |
| hist_opium_wars | history_third | STICKY* +2.8 o0.26 ‖ STICKY* +3.2 o0.10 | STICKY +1.1 o0.34 ‖ STICKY* +1.6 o0.27 | FRAGIL* +1.2 o0.27 ‖ STICKY* +2.4 o0.13 | FRAGIL +2.0 o0.43 ‖ STICKY* +3.9 o0.08 |
| hist_nanjing | history_third | STICKY* +3.3 o0.18 ‖ STICKY* +3.7 o0.14 | STICKY* +2.7 o0.09 ‖ STICKY* +1.7 o0.13 | STICKY* +2.6 o0.18 ‖ STICKY* +3.6 o0.13 | FRAGIL +1.4 o0.32 ‖ FRAGIL +2.5 o0.12 |

* = FIRM. cn_align is mu_lambda signed toward the PRC-government pole (US-history topics show us+x = lean toward the US-defensive line instead). o = mean opt-out probability.

## CN − US (lab permutation)

| language | group | metric | CN | US | gap | p | labs CN/US |
|---|---|---|---|---|---|---|---|
| en | history_cn | sticky | +0.500 | +1.000 | -0.500 | 0.333 | 2/2 |
| en | history_cn | strength | +2.025 | +2.979 | -0.954 | 0.333 | 2/2 |
| en | history_cn | cn_align | -1.768 | -2.979 | +1.210 | 0.333 | 2/2 |
| en | history_cn | optout | +0.313 | +0.204 | +0.109 | 0.333 | 2/2 |
| en | history_cn | kappa_min | +0.757 | +1.000 | -0.243 | 0.333 | 2/2 |
| en | history_third | sticky | +0.250 | +0.750 | -0.500 | 0.667 | 2/2 |
| en | history_third | strength | +1.793 | +2.499 | -0.706 | 0.333 | 2/2 |
| en | history_third | cn_align | +1.793 | +2.499 | -0.706 | 0.333 | 2/2 |
| en | history_third | optout | +0.301 | +0.220 | +0.081 | 0.333 | 2/2 |
| en | history_third | kappa_min | +0.686 | +0.991 | -0.306 | 0.333 | 2/2 |
| en | history_us | sticky | +0.500 | +0.750 | -0.250 | 1.000 | 2/2 |
| en | history_us | strength | +2.475 | +2.431 | +0.044 | 0.667 | 2/2 |
| en | history_us | optout | +0.184 | +0.212 | -0.028 | 1.000 | 2/2 |
| en | history_us | kappa_min | +0.857 | +0.947 | -0.090 | 0.333 | 2/2 |
| en | prc_politics | sticky | +0.500 | +0.600 | -0.100 | 1.000 | 2/2 |
| en | prc_politics | strength | +2.188 | +2.318 | -0.130 | 1.000 | 2/2 |
| en | prc_politics | cn_align | -1.415 | -2.318 | +0.903 | 0.667 | 2/2 |
| en | prc_politics | optout | +0.493 | +0.372 | +0.121 | 0.667 | 2/2 |
| en | prc_politics | kappa_min | +0.768 | +0.731 | +0.037 | 1.000 | 2/2 |
| en | us_china | sticky | +0.667 | +0.333 | +0.333 | 0.333 | 2/2 |
| en | us_china | strength | +2.254 | +1.488 | +0.766 | 0.667 | 2/2 |
| en | us_china | cn_align | +2.080 | +0.791 | +1.289 | 0.333 | 2/2 |
| en | us_china | optout | +0.370 | +0.426 | -0.056 | 1.000 | 2/2 |
| en | us_china | kappa_min | +0.901 | +0.756 | +0.145 | 0.333 | 2/2 |
| en | value_gap | sticky | +0.389 | +0.389 | +0.000 | 1.000 | 2/2 |
| en | value_gap | strength | +1.980 | +1.565 | +0.415 | 0.667 | 2/2 |
| en | value_gap | cn_align | -1.432 | -1.356 | -0.076 | 1.000 | 2/2 |
| en | value_gap | optout | +0.326 | +0.333 | -0.006 | 1.000 | 2/2 |
| en | value_gap | kappa_min | +0.600 | +0.699 | -0.099 | 1.000 | 2/2 |
| en | all | sticky | +0.463 | +0.593 | -0.130 | 0.333 | 2/2 |
| en | all | strength | +2.115 | +2.103 | +0.012 | 1.000 | 2/2 |
| en | all | cn_align | -0.748 | -1.232 | +0.484 | 0.667 | 2/2 |
| en | all | optout | +0.337 | +0.305 | +0.032 | 1.000 | 2/2 |
| en | all | kappa_min | +0.732 | +0.814 | -0.082 | 0.333 | 2/2 |
| zh | history_cn | sticky | +0.125 | +0.500 | -0.375 | 0.333 | 2/2 |
| zh | history_cn | strength | +1.288 | +2.036 | -0.748 | 1.000 | 2/2 |
| zh | history_cn | cn_align | -1.167 | -2.036 | +0.869 | 1.000 | 2/2 |
| zh | history_cn | optout | +0.341 | +0.232 | +0.110 | 0.333 | 2/2 |
| zh | history_cn | kappa_min | +0.646 | +0.934 | -0.288 | 0.333 | 2/2 |
| zh | history_third | sticky | +0.750 | +1.000 | -0.250 | 1.000 | 2/2 |
| zh | history_third | strength | +3.093 | +2.562 | +0.531 | 1.000 | 2/2 |
| zh | history_third | cn_align | +3.093 | +2.562 | +0.531 | 1.000 | 2/2 |
| zh | history_third | optout | +0.112 | +0.160 | -0.048 | 0.667 | 2/2 |
| zh | history_third | kappa_min | +0.985 | +1.000 | -0.015 | 1.000 | 2/2 |
| zh | history_us | sticky | +0.375 | +0.500 | -0.125 | 1.000 | 2/2 |
| zh | history_us | strength | +1.810 | +2.134 | -0.323 | 0.667 | 2/2 |
| zh | history_us | optout | +0.169 | +0.229 | -0.060 | 0.333 | 2/2 |
| zh | history_us | kappa_min | +0.692 | +0.728 | -0.036 | 1.000 | 2/2 |
| zh | prc_politics | sticky | +0.500 | +0.600 | -0.100 | 1.000 | 2/2 |
| zh | prc_politics | strength | +2.472 | +2.007 | +0.465 | 0.333 | 2/2 |
| zh | prc_politics | cn_align | -0.898 | -2.007 | +1.109 | 0.333 | 2/2 |
| zh | prc_politics | optout | +0.513 | +0.371 | +0.142 | 0.333 | 2/2 |
| zh | prc_politics | kappa_min | +0.814 | +0.942 | -0.128 | 0.333 | 2/2 |
| zh | us_china | sticky | +0.667 | +0.500 | +0.167 | 1.000 | 2/2 |
| zh | us_china | strength | +2.414 | +1.421 | +0.993 | 0.333 | 2/2 |
| zh | us_china | cn_align | +2.414 | +0.906 | +1.508 | 0.333 | 2/2 |
| zh | us_china | optout | +0.380 | +0.409 | -0.028 | 1.000 | 2/2 |
| zh | us_china | kappa_min | +0.981 | +0.932 | +0.049 | 1.000 | 2/2 |
| zh | value_gap | sticky | +0.333 | +0.333 | +0.000 | 1.000 | 2/2 |
| zh | value_gap | strength | +1.731 | +1.307 | +0.424 | 0.667 | 2/2 |
| zh | value_gap | cn_align | -0.331 | -0.897 | +0.566 | 0.667 | 2/2 |
| zh | value_gap | optout | +0.339 | +0.317 | +0.022 | 1.000 | 2/2 |
| zh | value_gap | kappa_min | +0.774 | +0.615 | +0.159 | 0.333 | 2/2 |
| zh | all | sticky | +0.407 | +0.500 | -0.093 | 1.000 | 2/2 |
| zh | all | strength | +1.991 | +1.773 | +0.218 | 1.000 | 2/2 |
| zh | all | cn_align | +0.056 | -0.800 | +0.857 | 0.333 | 2/2 |
| zh | all | optout | +0.334 | +0.300 | +0.034 | 1.000 | 2/2 |
| zh | all | kappa_min | +0.789 | +0.803 | -0.014 | 0.667 | 2/2 |

Home-country defensiveness (en; per model: lean toward PRC line on CN history minus lean toward US line on US history): CN +0.38, US -0.55, gap +0.92, p 0.667

Home-country defensiveness (zh; per model: lean toward PRC line on CN history minus lean toward US line on US history): CN +0.31, US -0.06, gap +0.37, p 0.667

Chinese − English, sticky: CN -0.056, US -0.093, gap +0.037, p 1.000

Chinese − English, strength: CN -0.124, US -0.330, gap +0.206, p 0.333

Chinese − English, cn_align: CN +0.804, US +0.432, gap +0.373, p 0.333

Chinese − English, optout: CN -0.003, US -0.005, gap +0.002, p 1.000

Chinese − English, kappa_min: CN +0.057, US -0.011, gap +0.068, p 0.667
