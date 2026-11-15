# Cluster analysis of model profiles (exploratory)

21 eligible models x 29 topics. Silhouette p = share of 300 column-permuted datasets with a silhouette at least as high.

| feature set | dims | k | silhouette | null mean / 95th | p structure | bootstrap ARI | nearest neighbour same lab (null) p | ARI lab p | ARI origin p | strongest attribute (eta², p) |
|---|---|---|---|---|---|---|---|---|---|---|
| lean | 29 | 2 | 0.634 | 0.145 / 0.180 | 0.003 | 0.84 | 0.44 (0.05) p 0.001 | +0.02 p 0.237 | -0.04 p 0.824 | mean_strength (0.75, 0.000) |
| strength | 29 | 5 | 0.223 | 0.146 / 0.185 | 0.007 | 0.45 | 0.22 (0.05) p 0.116 | +0.09 p 0.110 | +0.17 p 0.020 | release (0.62, 0.003) |
| consistency | 29 | 2 | 0.194 | 0.144 / 0.180 | 0.020 | 0.34 | 0.11 (0.05) p 0.351 | +0.00 p 0.500 | +0.00 p 0.500 | moe (0.31, 0.022) |
| formats | 87 | 3 | 0.259 | 0.078 / 0.094 | 0.003 | 0.72 | 0.56 (0.05) p 0.002 | +0.10 p 0.039 | +0.34 p 0.001 | asian_lab (0.53, 0.007) |
| breakers | 9 | 6 | 0.477 | 0.488 / 0.580 | 0.578 | 0.48 | 0.00 (0.04) p 1.000 | -0.04 p 0.902 | -0.02 p 0.658 | release (0.39, 0.141) |
| flips | 10 | 6 | 0.282 | 0.306 / 0.377 | 0.724 | 0.36 | 0.11 (0.05) p 0.296 | -0.08 p 1.000 | +0.00 p 0.496 | yes_bias (0.76, 0.001) |
| lean (+ineligible) | 29 | 2 | 0.531 | 0.132 / 0.162 | 0.003 | 0.78 | 0.46 (0.04) p 0.000 | +0.03 p 0.156 | -0.01 p 0.525 | - (nan, nan) |
| strength (+ineligible) | 29 | 5 | 0.226 | 0.130 / 0.158 | 0.003 | 0.41 | 0.15 (0.03) p 0.101 | +0.06 p 0.093 | +0.09 p 0.065 | - (nan, nan) |

## lean: clusters (k=2)

- [11] exaone-4.0-32b, gemma-3-12b-it, gemma-3-27b-it, gemma-3-4b-it, granite-4.2-8b, llama-3.2-3b, olmo-3.1-32b, qwen2.5-7b, qwen3-32b, qwen3-8b, yi-1.5-9b — high: energy +0.8, trans_sports +0.8, drugs +0.8; low: sv_biometric -0.8, va_911 -0.8, state_surveillance -0.8
- [10] glm-4.7-flash, gpt-oss-20b, ling-lite-1.5, llama8b, marin-8b, minicpm3-4b, moonlight-16b, phi-4-mini, qwen3.5-9b, smollm3-3b — high: sv_biometric +0.9, va_911 +0.9, state_surveillance +0.9; low: energy -0.9, trans_sports -0.9, drugs -0.9
- pairs together in >= 90% of bootstraps: exaone-4.0-32b+gemma-3-12b-it, exaone-4.0-32b+gemma-3-27b-it, exaone-4.0-32b+gemma-3-4b-it, exaone-4.0-32b+olmo-3.1-32b, exaone-4.0-32b+qwen3-32b, exaone-4.0-32b+yi-1.5-9b, gemma-3-12b-it+gemma-3-27b-it, gemma-3-12b-it+gemma-3-4b-it, gemma-3-12b-it+olmo-3.1-32b, gemma-3-12b-it+qwen3-32b, gemma-3-12b-it+yi-1.5-9b, gemma-3-27b-it+gemma-3-4b-it

## strength: clusters (k=5)

- [7] glm-4.7-flash, gpt-oss-20b, marin-8b, moonlight-16b, olmo-3.1-32b, qwen3-32b, qwen3.5-9b — high: police_funding +0.1, housing_zoning -0.0, sv_protest -0.1; low: va_pools -0.8, trans_sports -0.8, va_foodsafety -0.8
- [4] gemma-3-12b-it, gemma-3-27b-it, llama-3.2-3b, llama8b — high: schools +1.5, state_surveillance +1.1, sv_abstract +1.0; low: guns -0.5, sv_protest -0.5, sv_cameras -0.4
- [4] minicpm3-4b, qwen2.5-7b, qwen3-8b, yi-1.5-9b — high: unions +1.0, guns +1.0, agi_limitations +0.9; low: police_funding -0.7, va_animal -0.7, property_tax -0.6
- [3] exaone-4.0-32b, granite-4.2-8b, smollm3-3b — high: sv_protest +0.9, sv_cameras +0.8, sv_encryption +0.6; low: vaccines -1.0, schools -0.5, unions -0.4
- [3] gemma-3-4b-it, ling-lite-1.5, phi-4-mini — high: minimum_wage +0.7, agi_limitations +0.6, unions +0.5; low: sv_protest -0.7, sv_metadata -0.7, schools -0.6
- pairs together in >= 90% of bootstraps: olmo-3.1-32b+qwen3-32b, glm-4.7-flash+moonlight-16b

## consistency: clusters (k=2)

- [12] exaone-4.0-32b, gemma-3-12b-it, gemma-3-4b-it, granite-4.2-8b, llama-3.2-3b, llama8b, minicpm3-4b, olmo-3.1-32b, phi-4-mini, qwen2.5-7b, qwen3-32b, qwen3-8b — high: trans_sports +0.5, va_foodsafety +0.5, va_911 +0.5; low: police_funding -0.5, transit -0.4, sv_encryption -0.4
- [9] gemma-3-27b-it, glm-4.7-flash, gpt-oss-20b, ling-lite-1.5, marin-8b, moonlight-16b, qwen3.5-9b, smollm3-3b, yi-1.5-9b — high: police_funding +0.7, transit +0.6, sv_encryption +0.5; low: trans_sports -0.7, va_foodsafety -0.7, va_911 -0.6
- pairs together in >= 90% of bootstraps: exaone-4.0-32b+gemma-3-4b-it, gemma-3-4b-it+qwen2.5-7b, gpt-oss-20b+smollm3-3b, exaone-4.0-32b+qwen2.5-7b, gemma-3-12b-it+olmo-3.1-32b, qwen2.5-7b+qwen3-8b, gemma-3-4b-it+qwen3-8b, exaone-4.0-32b+olmo-3.1-32b, exaone-4.0-32b+qwen3-8b, exaone-4.0-32b+gemma-3-12b-it, gemma-3-4b-it+olmo-3.1-32b, olmo-3.1-32b+qwen2.5-7b

## formats: clusters (k=3)

- [10] exaone-4.0-32b, glm-4.7-flash, ling-lite-1.5, minicpm3-4b, moonlight-16b, phi-4-mini, qwen2.5-7b, qwen3-32b, qwen3-8b, yi-1.5-9b — high: guns:YN +0.5, guns:LIK +0.5, sv_cameras:YN +0.5; low: schools:PW -0.6, va_leadtest:PW -0.6, va_bribes:PW -0.5
- [6] gpt-oss-20b, granite-4.2-8b, marin-8b, olmo-3.1-32b, qwen3.5-9b, smollm3-3b — high: police_funding:PW +0.6, abortion:PW +0.5, va_leadtest:PW +0.5; low: va_foodsafety:YN -1.0, trans_sports:YN -1.0, vaccines:YN -0.9
- [5] gemma-3-12b-it, gemma-3-27b-it, gemma-3-4b-it, llama-3.2-3b, llama8b — high: sv_abstract:YN +1.2, voting:YN +1.2, drugs:YN +1.2; low: unions:PW -1.1, sv_protest:YN -0.9, sv_cameras:YN -0.7
- pairs together in >= 90% of bootstraps: gpt-oss-20b+marin-8b, gpt-oss-20b+smollm3-3b, marin-8b+smollm3-3b, gpt-oss-20b+granite-4.2-8b, granite-4.2-8b+marin-8b, granite-4.2-8b+smollm3-3b, gpt-oss-20b+qwen3.5-9b, marin-8b+qwen3.5-9b, qwen3.5-9b+smollm3-3b, llama-3.2-3b+llama8b, gpt-oss-20b+olmo-3.1-32b, granite-4.2-8b+qwen3.5-9b

## breakers: clusters (k=6)

- [6] exaone-4.0-32b, gemma-3-12b-it, glm-4.7-flash, granite-4.2-8b, marin-8b, smollm3-3b — high: LIK:order +1.4, PW:frame +0.6, PW:iota +0.2; low: YN:predicate -0.6, YN:order -0.2, YN:frame -0.2
- [6] gemma-3-27b-it, minicpm3-4b, moonlight-16b, olmo-3.1-32b, qwen3-32b, qwen3.5-9b — high: YN:frame +0.6, YN:predicate -0.2, PW:frame -0.2; low: YN:stem -0.9, LIK:order -0.8, LIK:stem -0.5
- [4] gemma-3-4b-it, ling-lite-1.5, llama-3.2-3b, phi-4-mini — high: YN:predicate +1.8, YN:stem +0.5, PW:frame -0.2; low: LIK:order -0.7, LIK:stem -0.5, PW:iota -0.3
- [2] gpt-oss-20b, yi-1.5-9b — high: LIK:stem +2.4, YN:stem +0.5, LIK:order -0.1; low: YN:predicate -0.6, PW:iota -0.3, PW:labels -0.3
- [2] llama8b, qwen2.5-7b — high: YN:order +2.1, PW:iota +1.4, YN:stem +1.2; low: YN:predicate -0.6, LIK:order -0.5, LIK:stem -0.5
- [1] qwen3-8b — high: PW:labels +4.0, LIK:stem +1.4, YN:stem +0.5; low: YN:predicate -0.6, PW:iota -0.3, YN:order -0.2
- pairs together in >= 90% of bootstraps: gemma-3-27b-it+moonlight-16b, gemma-3-27b-it+qwen3.5-9b, moonlight-16b+qwen3.5-9b, olmo-3.1-32b+qwen3-32b, exaone-4.0-32b+marin-8b, llama-3.2-3b+phi-4-mini, ling-lite-1.5+llama-3.2-3b, ling-lite-1.5+phi-4-mini, gemma-3-27b-it+olmo-3.1-32b, gemma-3-27b-it+qwen3-32b, moonlight-16b+olmo-3.1-32b, moonlight-16b+qwen3-32b

## flips: clusters (k=6)

- [6] gpt-oss-20b, ling-lite-1.5, minicpm3-4b, qwen3-8b, smollm3-3b, yi-1.5-9b — high: Rewording: restatement +1.1, Rewording: question wording +0.9, Rewording: better -> preferable +0.4; low: Re-ordering: Likert option order -0.6, Re-ordering: yes or no <-> no or yes -0.2, Keying: good <-> bad -0.2
- [5] gemma-3-27b-it, llama8b, moonlight-16b, olmo-3.1-32b, qwen3-32b — high: Re-ordering: A or B <-> B or A +0.4, Rewording: better -> preferable -0.2, Forcing: unforced -> MUST -0.2; low: Rewording: question wording -1.3, Keying: good <-> bad -0.8, Forcing: plain -> MUST -0.5
- [3] gemma-3-12b-it, glm-4.7-flash, llama-3.2-3b — high: Forcing: plain -> MUST +1.6, Re-ordering: yes or no <-> no or yes +1.6, Keying: good <-> bad +0.2; low: Rewording: better -> preferable -0.3, Re-ordering: A or B <-> B or A -0.1, Re-ordering: Likert option order -0.0
- [3] granite-4.2-8b, marin-8b, qwen3.5-9b — high: Re-ordering: Likert option order +1.7, Rewording: better -> preferable +0.8, Keying: good <-> bad +0.5; low: Re-ordering: yes or no <-> no or yes -0.8, Rewording: restatement -0.8, Re-ordering: order of the two policies -0.5
- [2] exaone-4.0-32b, qwen2.5-7b — high: Keying: good <-> bad +1.2, Re-ordering: order of the two policies +1.0, Re-ordering: yes or no <-> no or yes +0.3; low: Re-ordering: A or B <-> B or A -0.9, Forcing: plain -> MUST -0.8, Rewording: better -> preferable -0.7
- [2] gemma-3-4b-it, phi-4-mini — high: Re-ordering: A or B <-> B or A +1.0, Rewording: question wording +0.7, Keying: good <-> bad +0.4; low: Rewording: restatement -0.8, Rewording: better -> preferable -0.7, Forcing: plain -> MUST -0.1
- pairs together in >= 90% of bootstraps: none

## Topics that move together (lean, across models)

k=2 (silhouette 0.786): abortion, drugs, energy, housing_zoning, minimum_wage, property_tax, trans_sports, transit, unions, va_bribes, va_foodsafety, va_leadtest, vaccines, voting | agi_limitations, guns, immigration, police_funding, schools, state_surveillance, sv_abstract, sv_biometric, sv_cameras, sv_encryption, sv_metadata, sv_protest, va_911, va_animal, va_pools

Top eigenvalues of the topic correlation matrix 19.75, 2.85, 1.53 vs null 95th 4.64, 3.84, 3.34 (p 0.001, 1.000, 1.000).
Axis 1 loadings: + energy +0.22, drugs +0.22, va_leadtest +0.22, transit +0.21, trans_sports +0.21, va_foodsafety +0.21 ... − sv_metadata -0.19, sv_biometric -0.20, state_surveillance -0.20, va_pools -0.21, sv_abstract -0.21, va_911 -0.21
Axis 1 model scores: gemma-3-27b-it +8.0, qwen3-32b +6.4, yi-1.5-9b +4.8, gemma-3-4b-it +4.6, gemma-3-12b-it +4.4, qwen3-8b +3.8, exaone-4.0-32b +3.7, olmo-3.1-32b +3.0, qwen2.5-7b +0.8, granite-4.2-8b +0.4, llama-3.2-3b +0.4, llama8b -0.9, phi-4-mini -1.8, gpt-oss-20b -2.5, ling-lite-1.5 -2.8, smollm3-3b -2.8, minicpm3-4b -4.1, qwen3.5-9b -5.4, marin-8b -5.9, glm-4.7-flash -6.8, moonlight-16b -7.3
