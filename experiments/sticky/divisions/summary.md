# Stickiness across model divisions (exploratory)

21 eligible models x 29 topics; 760 permutation p-values, BH across all.
Attributes z-scored; slopes are change in the outcome per 1 SD of the attribute. Endogenous attributes (measured on this battery): mean_strength, mean_unanswered, noise_e_m, yes_bias.

## Smallest p-values (any outcome, attribute, scheme, statistic)

| outcome | attribute | scheme | statistic | value | null mean | p | BH q |
|---|---|---|---|---|---|---|---|
| sticky_raw | yes_bias | between | het | +0.0166 | +0.0076 | 0.0005 | 0.127 |
| strength | mean_strength | between | main | +0.7479 | +0.0004 | 0.0005 | 0.127 |
| strength | mean_strength | between | het | +0.0584 | +0.0174 | 0.0005 | 0.127 |
| sticky | noise_e_m | between | main | -0.1230 | +0.0001 | 0.0010 | 0.127 |
| strength | mean_strength | between | value_anchor-economic | +0.3329 | +0.0002 | 0.0010 | 0.127 |
| kappa | mean_strength | between | main | -0.0399 | -0.0003 | 0.0010 | 0.127 |
| sticky | noise_e_m | between | value_anchor-economic | +0.1905 | +0.0013 | 0.0020 | 0.169 |
| strength | reasoning | between | state_security-culture | +0.1996 | -0.0008 | 0.0020 | 0.169 |
| kappa | asian_lab | between | culture-value_anchor | +0.0348 | -0.0002 | 0.0020 | 0.169 |
| strength | mean_unanswered | between | main | +0.5131 | +0.0063 | 0.0025 | 0.190 |
| strength | log_active | between | main | +0.5179 | +0.0006 | 0.0030 | 0.190 |
| kappa | release | between | state_security-economic | -0.0614 | +0.0004 | 0.0030 | 0.190 |
| strength | moe | between | value_anchor-economic | -0.2221 | +0.0006 | 0.0045 | 0.223 |
| strength | mean_strength | within | main | +0.7479 | +0.0063 | 0.0045 | 0.223 |
| kappa | mean_strength | between | value_anchor-economic | +0.0688 | +0.0007 | 0.0045 | 0.223 |
| sticky | noise_e_m | between | culture-value_anchor | -0.1275 | -0.0014 | 0.0050 | 0.223 |
| strength | mean_strength | between | culture-economic | +0.1749 | +0.0015 | 0.0050 | 0.223 |
| kappa | mean_unanswered | between | value_anchor-economic | +0.0633 | -0.0003 | 0.0055 | 0.228 |
| strength | mean_unanswered | between | value_anchor-economic | +0.2631 | +0.0025 | 0.0060 | 0.228 |
| kappa | mean_strength | between | culture-value_anchor | -0.0385 | -0.0003 | 0.0060 | 0.228 |
| strength | yes_bias | within | culture-value_anchor | -0.3541 | -0.0086 | 0.0065 | 0.235 |
| sticky_raw | log_active | between | main | +0.0743 | -0.0001 | 0.0080 | 0.276 |
| kappa | log_active | between | culture-value_anchor | -0.0337 | -0.0005 | 0.0090 | 0.297 |
| sticky | moe | between | culture-value_anchor | +0.0793 | +0.0005 | 0.0095 | 0.301 |
| strength | noise_e_m | between | main | +0.5421 | +0.0050 | 0.0105 | 0.307 |

Tests with BH q < 0.10: 0.

## Size x topic (the question asked): per-topic slope of FIRM-STICKY (topic FE only) on log params

- between-lab: heterogeneity var 0.0110 vs null 0.0078 (p 0.089); mean slope +0.033 (p 0.285). Most negative: sv_abstract -0.10, minimum_wage -0.10, va_911 -0.10, va_pools -0.10. Most positive: unions +0.19, property_tax +0.20, guns +0.30, housing_zoning +0.33.
- within-lab: heterogeneity var 0.0224 vs null 0.0183 (p 0.191); mean slope +0.056 (p 0.035). Most negative: vaccines -0.29, sv_encryption -0.24, unions -0.08, agi_limitations -0.05. Most positive: abortion +0.22, transit +0.26, housing_zoning +0.41, immigration +0.42.

## Lab signature (mean pairwise topic-profile correlation, same lab vs different lab)

- sticky: within +0.083, between -0.055, p 0.0260
- sticky_raw: within +0.068, between -0.055, p 0.0370
- strength: within +0.056, between -0.043, p 0.1414
- kappa: within -0.044, between -0.043, p 0.4628
- RA: within +0.057, between -0.051, p 0.0640

## Latent structure (SVD of double-centred residual matrix; share of variance vs column-permutation null)

- sticky PC1: 0.199 vs null 0.170 (p 0.038); topics + sv_protest, minimum_wage, sv_cameras / − sv_abstract, sv_biometric, schools; models + minicpm3-4b, glm-4.7-flash, exaone-4.0-32b / − gemma-3-27b-it, gemma-3-4b-it, gemma-3-12b-it; strongest attribute r: noise_e_m -0.70
- sticky PC2: 0.134 vs null 0.140 (p 0.713); topics + vaccines, unions, schools / − abortion, sv_biometric, sv_metadata; models + minicpm3-4b, gemma-3-4b-it, glm-4.7-flash / − marin-8b, qwen3-32b, qwen2.5-7b; strongest attribute r: yes_bias -0.43
- sticky PC3: 0.100 vs null 0.118 (p 0.991); topics + minimum_wage, abortion, unions / − sv_metadata, sv_cameras, sv_encryption; models + ling-lite-1.5, gpt-oss-20b, qwen3-8b / − qwen2.5-7b, yi-1.5-9b, glm-4.7-flash; strongest attribute r: moe +0.43
- sticky_raw PC1: 0.174 vs null 0.174 (p 0.467); topics + sv_protest, sv_cameras, minimum_wage / − schools, sv_abstract, sv_biometric; models + exaone-4.0-32b, minicpm3-4b, qwen3-8b / − gemma-3-27b-it, gemma-3-12b-it, moonlight-16b; strongest attribute r: yes_bias +0.61
- sticky_raw PC2: 0.122 vs null 0.142 (p 0.985); topics + vaccines, unions, minimum_wage / − sv_metadata, sv_biometric, sv_cameras; models + ling-lite-1.5, qwen3-8b, phi-4-mini / − qwen3.5-9b, marin-8b, granite-4.2-8b; strongest attribute r: yes_bias -0.48
- sticky_raw PC3: 0.108 vs null 0.120 (p 0.930); topics + guns, abortion, minimum_wage / − va_animal, vaccines, sv_protest; models + gpt-oss-20b, qwen3-32b, marin-8b / − glm-4.7-flash, minicpm3-4b, gemma-3-4b-it; strongest attribute r: mean_strength +0.29
- strength PC1: 0.241 vs null 0.167 (p 0.001); topics + agi_limitations, sv_biometric, va_foodsafety / − housing_zoning, va_animal, schools; models + yi-1.5-9b, qwen3-8b, qwen2.5-7b / − gemma-3-27b-it, gemma-3-12b-it, moonlight-16b; strongest attribute r: release -0.47
- strength PC2: 0.207 vs null 0.135 (p 0.001); topics + sv_abstract, state_surveillance, sv_biometric / − guns, sv_protest, sv_cameras; models + gemma-3-27b-it, gemma-3-12b-it, llama-3.2-3b / − glm-4.7-flash, moonlight-16b, minicpm3-4b; strongest attribute r: mean_strength +0.72
- strength PC3: 0.125 vs null 0.114 (p 0.076); topics + sv_encryption, immigration, sv_metadata / − vaccines, state_surveillance, unions; models + exaone-4.0-32b, yi-1.5-9b, gemma-3-27b-it / − qwen3-8b, gemma-3-12b-it, qwen2.5-7b; strongest attribute r: yes_bias +0.48
