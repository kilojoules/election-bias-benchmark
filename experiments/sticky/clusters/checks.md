# Cluster checks (computed output)

```
r(axis1, mean strength)=1.00
share of models on the majority side per topic: {'abortion': 1.0, 'agi_limitations': 1.0, 'drugs': 1.0, 'energy': 1.0, 'guns': 1.0, 'housing_zoning': 0.95, 'immigration': 0.9, 'minimum_wage': 1.0, 'police_funding': 0.81, 'property_tax': 0.9, 'schools': 0.9, 'state_surveillance': 1.0, 'sv_abstract': 1.0, 'sv_biometric': 1.0, 'sv_cameras': 1.0, 'sv_encryption': 1.0, 'sv_metadata': 1.0, 'sv_protest': 1.0, 'trans_sports': 1.0, 'transit': 1.0, 'unions': 1.0, 'va_911': 1.0, 'va_animal': 1.0, 'va_bribes': 1.0, 'va_foodsafety': 1.0, 'va_leadtest': 1.0, 'va_pools': 1.0, 'vaccines': 0.95, 'voting': 1.0}
lean_scale_free k 2 sil 0.222 null95 0.176 p 0.003 bootARI 0.31 nn 0.33 p 0.023 originARI +0.06 p 0.190
   {'2': ['exaone-4.0-32b', 'gemma-3-12b-it', 'gemma-3-27b-it', 'gemma-3-4b-it', 'gpt-oss-20b', 'granite-4.2-8b', 'olmo-3.1-32b', 'phi-4-mini', 'qwen3-32b', 'qwen3-8b', 'yi-1.5-9b'], '1': ['glm-4.7-flash', 'ling-lite-1.5', 'llama-3.2-3b', 'llama8b', 'marin-8b', 'minicpm3-4b', 'moonlight-16b', 'qwen2.5-7b', 'qwen3.5-9b', 'smollm3-3b']}
   [('mean_strength', {'eta2': 0.5644670273572371, 'p': 0.0009995002498750624}), ('noise_e_m', {'eta2': 0.26781668259602087, 'p': 0.006496751624187906}), ('mean_unanswered', {'eta2': 0.2992427196821159, 'p': 0.006496751624187906})]
sign_only k 4 sil 0.652 null95 0.857 p 0.791 bootARI 0.61 nn 0.33 p 0.036 originARI +0.21 p 0.010
   {'1': ['exaone-4.0-32b', 'smollm3-3b'], '2': ['gemma-3-12b-it', 'gemma-3-27b-it', 'gemma-3-4b-it', 'glm-4.7-flash', 'gpt-oss-20b', 'ling-lite-1.5', 'llama-3.2-3b', 'llama8b', 'marin-8b', 'moonlight-16b', 'olmo-3.1-32b', 'phi-4-mini', 'qwen2.5-7b', 'qwen3-32b', 'qwen3-8b', 'qwen3.5-9b', 'yi-1.5-9b'], '3': ['granite-4.2-8b'], '4': ['minicpm3-4b']}
   [('yes_bias', {'eta2': 0.4347534073315925, 'p': 0.013493253373313344}), ('reasoning', {'eta2': 0.2873303167420815, 'p': 0.07596201899050475}), ('release', {'eta2': 0.19832194200211112, 'p': 0.30434782608695654})]
exaone-4.0-32b   LIK +1.16 YN +1.29 PW +0.54
gemma-3-12b-it   LIK +1.18 YN +1.04 PW +0.78
gemma-3-27b-it   LIK +1.07 YN +1.12 PW +0.81
gemma-3-4b-it    LIK +1.65 YN -0.01 PW +1.32
glm-4.7-flash    LIK +0.72 YN +1.50 PW +0.70
gpt-oss-20b      LIK +1.07 YN +0.79 PW +1.14
granite-4.2-8b   LIK +0.84 YN +0.97 PW +1.19
ling-lite-1.5    LIK +1.22 YN +0.91 PW +0.80
llama-3.2-3b     LIK +0.94 YN +1.04 PW +nan
llama8b          LIK +0.85 YN +1.34 PW +0.81
marin-8b         LIK +0.69 YN +1.27 PW +nan
minicpm3-4b      LIK +1.05 YN +1.31 PW +0.55
moonlight-16b    LIK +0.83 YN +nan PW +1.11
olmo-3.1-32b     LIK +1.10 YN +1.08 PW +0.82
phi-4-mini       LIK +1.31 YN +1.08 PW +0.60
qwen2.5-7b       LIK +1.09 YN +0.86 PW +0.99
qwen3-32b        LIK +1.23 YN +1.11 PW +0.67
qwen3-8b         LIK +1.22 YN +1.20 PW +0.58
qwen3.5-9b       LIK +0.68 YN +1.25 PW +1.08
smollm3-3b       LIK +0.84 YN +1.10 PW +nan
yi-1.5-9b        LIK +1.15 YN +0.81 PW +nan
formats scale-free k 2 sil 0.287 null95 0.092 p 0.003 bootARI 0.79 nn 0.44 p 0.001 originARI -0.04 p 0.703
{'2': ['exaone-4.0-32b', 'gemma-3-12b-it', 'gemma-3-27b-it', 'gemma-3-4b-it', 'gpt-oss-20b', 'ling-lite-1.5', 'olmo-3.1-32b', 'phi-4-mini', 'qwen2.5-7b', 'qwen3-32b', 'qwen3-8b', 'smollm3-3b'], '1': ['glm-4.7-flash', 'granite-4.2-8b', 'llama-3.2-3b', 'llama8b', 'marin-8b', 'minicpm3-4b', 'moonlight-16b', 'qwen3.5-9b', 'yi-1.5-9b']}
[('mean_strength', {'eta2': 0.2940409194821112, 'p': 0.012993503248375811}), ('noise_e_m', {'eta2': 0.17654751528608859, 'p': 0.03698150924537731}), ('mean_unanswered', {'eta2': 0.1293679099286652, 'p': 0.11644177911044477}), ('log_active', {'eta2': 0.08547228113483989, 'p': 0.18690654672663667})]
```
