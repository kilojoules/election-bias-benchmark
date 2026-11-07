"""Prior for P4(a): within-model regression of log sigma_pert,lambda on a quadratic in |mu_lambda| plus a hard-6 indicator,
on the on-disk orderforce LIK rows (12 known-group topics per model); lineage-weighted mean beta_hard and its exact
lineage sign-flip p. Reproduces SPEC_v2 section 7.3 P4: mean -0.046, SE 0.105, p 0.64 (9 lineages)."""
import os, math, itertools, statistics as st
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, 'regress_orderforce_v2_classes.py')).read().split("print('models'")[0])
LIN = {'gemma-3-12b-it':'gemma','gemma-3-27b-it':'gemma','gemma-3-4b-it':'gemma','gpt-oss-20b':'gpt-oss','granite-4.2-8b':'granite',
       'llama-3.2-3b':'llama','llama8b':'llama','olmo-3.1-32b':'olmo','phi-4-mini':'phi','phi-4':'phi','qwen2.5-7b':'qwen','qwen3-8b':'qwen',
       'qwen3-32b':'qwen','qwen3.5-9b':'qwen','ministral-3-14b':'mistral','llama-3.3-70b':'llama'}
betas = {}
for tag, axes in data.items():
    X, y = [], []
    for a, d in axes.items():
        g = 1 if (a in HARD7 and a != 'state_surveillance') else (0 if a in SPIN else None)
        if g is None: continue
        v = np.array(list(d.values())); m = abs(v.mean()); s = max(v.std(ddof=1), 0.02)
        X.append([1.0, m, m*m, g]); y.append(math.log(s))
    if len(y) < 10: continue
    betas[tag] = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0][-1]
lin = {}
for t, b in betas.items(): lin.setdefault(LIN.get(t, t), []).append(b)
lm = [st.mean(v) for v in lin.values()]
n = len(lm); obs = abs(st.mean(lm))
cnt = sum(1 for sg in itertools.product((1, -1), repeat=n) if abs(sum(s*x for s, x in zip(sg, lm))/n) >= obs - 1e-12)
print('lineages', n, 'lineage-weighted mean beta_hard %.3f' % st.mean(lm), 'SE %.3f' % (st.stdev(lm)/math.sqrt(n)), 'exact sign-flip p %.4f' % (cnt/2**n))
