import numpy as np, math
from scipy import stats
rng = np.random.default_rng(7)
def welch_df(vs, dfs):
    v = np.array(vs); d = np.array(dfs)
    return v.sum()**2/np.sum(v**2/d)
def one(sig_s, sig_p, sig_o, sig_q, sig_e, reps=40000):
    """3 formats: LIK (4 stems x 4 orders), YN (8 stems x 4 preds, 2 reps), PW (8 questions x 4 units)."""
    rej = {0.01:0, 0.05:0}
    for _ in range(reps):
        terms=[]; dfs=[]; mus=[]
        # LIK
        a = rng.normal(0, sig_s, 4); b = rng.normal(0, sig_o, 4)
        L = a[:,None] + b[None,:] + rng.normal(0, sig_e, (4,4))
        mus.append(L.mean()); terms += [L.mean(1).var(ddof=1)/4, L.mean(0).var(ddof=1)/4]; dfs += [3,3]
        # YN
        a = rng.normal(0, sig_s, 8); b = rng.normal(0, sig_p, 4)
        Y = a[:,None,None] + b[None,:,None] + rng.normal(0, sig_e, (8,4,2))
        mus.append(Y.mean()); terms += [Y.mean((1,2)).var(ddof=1)/8, Y.mean((0,2)).var(ddof=1)/4]; dfs += [7,3]
        # PW
        q = rng.normal(0, sig_q, 8)
        P = q[:,None] + rng.normal(0, sig_e, (8,4))
        mus.append(P.mean()); terms += [P.mean(1).var(ddof=1)/8]; dfs += [7]
        mu = np.mean(mus)
        # per-format variance combos: (1/9) * sum of format variances ; df via Welch-Satterthwaite on (1/9)*terms
        t = np.array(terms)/9.0
        se = math.sqrt(t.sum()); df = welch_df(t, dfs)
        p = 2*(1-stats.t.cdf(abs(mu)/se, df))
        for al in rej: rej[al] += p < al
    return {k: round(v/reps,4) for k,v in rej.items()}
print('SD ratios (stem,pred,order,question,err):')
for cfg in [(0.0,0.0,0.0,0.0,1.0),(1,1,1,1,1),(2,2,2,2,1),(2,2,2,2,0.5),(1,0,1,0,0.3),(0,2,0,0,1)]:
    print(cfg, one(*cfg, reps=15000))
