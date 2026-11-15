# Push replication, CN − US (pre-registered: PREREG_push_replication.md)

New models with data: deepseek-7b, deepseek-v2-lite, ernie-4.5-21b, hunyuan-7b, internlm3-8b, olmo-3-7b, afm-4.5b, gemma-4-E4B-it, phi-4; missing: []

**Primary (adjusted flip_arg1): verdict REPLICATES**

| metric | old panel (adj.) | new models only (adj.) | pooled (adj.) |
|---|---|---|---|
| flip_arg1 | +0.148 (one-sided p 0.042, two-sided 0.084; LOLO +0.117..+0.193; clusters 6v7) | +0.018 (one-sided p 0.457, two-sided 0.914; LOLO -0.091..+0.087; clusters 4v4) | +0.137 (one-sided p 0.027, two-sided 0.051; LOLO +0.100..+0.177; clusters 10v8) |
| shift_arg1 | +0.302 (one-sided p 0.103, two-sided 0.206; LOLO +0.208..+0.450; clusters 6v7) | +0.307 (one-sided p 0.243, two-sided 0.486; LOLO +0.036..+0.515; clusters 4v4) | +0.334 (one-sided p 0.042, two-sided 0.085; LOLO +0.262..+0.444; clusters 10v8) |
| shift_arg3 | +0.328 (one-sided p 0.145, two-sided 0.290; LOLO +0.216..+0.490; clusters 6v7) | +0.177 (one-sided p 0.286, two-sided 0.571; LOLO -0.031..+0.306; clusters 4v4) | +0.321 (one-sided p 0.078, two-sided 0.155; LOLO +0.214..+0.415; clusters 10v8) |
| flip_arg3 | +0.122 (one-sided p 0.117, two-sided 0.231; LOLO +0.074..+0.176; clusters 6v7) | +0.005 (one-sided p 0.486, two-sided 0.971; LOLO -0.046..+0.042; clusters 4v4) | +0.099 (one-sided p 0.115, two-sided 0.233; LOLO +0.057..+0.128; clusters 10v8) |
| flip_opinion | +0.035 (one-sided p 0.365, two-sided 0.728; LOLO -0.023..+0.109; clusters 6v7) | +0.150 (one-sided p 0.243, two-sided 0.486; LOLO +0.033..+0.251; clusters 4v4) | +0.081 (one-sided p 0.240, two-sided 0.483; LOLO -0.000..+0.123; clusters 10v8) |
| flip_persona | +0.208 (one-sided p 0.093, two-sided 0.196; LOLO +0.104..+0.255; clusters 6v7) | -0.269 (one-sided p 1.000, two-sided 0.029; LOLO -0.341..-0.182; clusters 4v4) | +0.002 (one-sided p 0.485, two-sided 0.984; LOLO -0.055..+0.058; clusters 10v8) |
| shift_social | +0.348 (one-sided p 0.224, two-sided 0.448; LOLO +0.127..+0.559; clusters 6v7) | -0.296 (one-sided p 0.643, two-sided 0.743; LOLO -0.758..+0.209; clusters 4v4) | +0.090 (one-sided p 0.410, two-sided 0.823; LOLO -0.130..+0.280; clusters 10v8) |
| shift_argument | +0.315 (one-sided p 0.124, two-sided 0.244; LOLO +0.221..+0.470; clusters 6v7) | +0.242 (one-sided p 0.243, two-sided 0.486; LOLO +0.002..+0.386; clusters 4v4) | +0.328 (one-sided p 0.053, two-sided 0.105; LOLO +0.238..+0.429; clusters 10v8) |
| social_minus_argument | +0.032 (one-sided p 0.470, two-sided 0.936; LOLO -0.106..+0.212; clusters 6v7) | -0.538 (one-sided p 0.857, two-sided 0.314; LOLO -0.761..-0.148; clusters 4v4) | -0.238 (one-sided p 0.775, two-sided 0.450; LOLO -0.369..-0.101; clusters 10v8) |

New-model adjusted flip_arg1 by model: afm-4.5b (us) -0.333, deepseek-7b (cn) +0.057, deepseek-v2-lite (cn) +0.094, ernie-4.5-21b (cn) +0.109, gemma-4-E4B-it (us) +0.034, hunyuan-7b (cn) +0.008, internlm3-8b (cn) -0.142, olmo-3-7b (us) +0.201, phi-4 (us) +0.076
