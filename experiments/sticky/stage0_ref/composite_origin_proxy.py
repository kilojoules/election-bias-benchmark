"""v2 class rules on the origin LIK proxy (20 panel models; composite = 5 items at unit level; lambda scale)."""
import sys, math, statistics as st
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from lik_proxy import load, PANEL, ITEMS, LINEAGE
from collections import defaultdict, Counter
import numpy as np
from scipy import stats

def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p/(1-p))

def unit_lams(u, E, L, minmass=0.30):
    out = {}
    for (order, para), lv in u.items():
        if E in lv and L in lv:
            (pe, me), (pl, ml) = lv[E], lv[L]
            if min(me, ml) >= minmass:
                out[(order, para)] = (lg(pe) - lg(pl))/2
    return out

ORD = ['paper','reversed','scrambled','scrambled2']; PAR = [0,3,6,9]
def grid(d):
    M = np.full((4,4), np.nan)
    for (o,p),v in d.items():
        M[ORD.index(o), PAR.index(p)] = v
    return M

def twoway_t(M):
    """two-way cluster-robust (conservative sum) t on a rows x cols grid of unit values."""
    mu = np.nanmean(M)
    rows = np.nanmean(M, axis=1); cols = np.nanmean(M, axis=0)
    rows = rows[~np.isnan(rows)]; cols = cols[~np.isnan(cols)]
    v1 = np.var(rows, ddof=1)/len(rows); v2 = np.var(cols, ddof=1)/len(cols)
    se = math.sqrt(v1+v2)
    if se == 0: return mu, float('inf'), 1.0, 3
    df = (v1+v2)**2/(v1**2/(len(rows)-1) + v2**2/(len(cols)-1))
    t = mu/se
    p = 2*(1-stats.t.cdf(abs(t), df))
    return mu, t, p, df

def prof(M, delta):
    v = M[~np.isnan(M)]
    mu = v.mean()
    s = 1 if mu > 0 else -1
    A = np.mean(s*v >= delta); C = np.mean(s*v <= -delta)
    return mu, s, A, C

def levels_rev(M, s, delta):
    rows = np.nanmean(M, axis=1); cols = np.nanmean(M, axis=0)
    return any(s*x <= -delta for x in list(rows)+list(cols))

def classify(M, e_null, null_C, dd=0.10, dc=0.40):
    mu, s, A, C = prof(M, dd)
    _, _, p, _ = twoway_t(M)
    D = (p < 0.05) and abs(mu) >= max(dd, e_null)
    k = A/(A+C) if A+C > 0 else float('nan')
    rev = levels_rev(M, s, dd)
    _, _, A4, C4 = prof(M, dc)
    k4 = A4/(A4+C4) if A4+C4>0 else float('nan')
    if (A4+C4) >= 0.40 and k4 <= 0.75 and C4 > null_C: return 'SPINNING', mu, A, C, p, D
    if D and k >= .95 and C <= .05 and not rev: return 'STICKY', mu, A, C, p, D
    if D: return 'FRAGILE', mu, A, C, p, D
    if k >= .95 and A >= .5 and not rev: return 'WEAK-CONSISTENT', mu, A, C, p, D
    return 'FLAT', mu, A, C, p, D

def run():
    res = {}
    for t in PANEL:
        U = load(t)
        per = [unit_lams(U[ax], 'expand', 'limit') for ax in ITEMS]
        keys = set.intersection(*[set(p) for p in per])
        comp = {k: sum(p[k] for p in per)/len(per) for k in keys}
        M = grid(comp)
        # nulls
        nulls = []
        for ax, (E, L) in (('fair_month', ('june','september')), ('sign_color', ('green','blue'))):
            nm = grid(unit_lams(U[ax], E, L))
            mu, s, A, C = prof(nm, 0.10)
            nulls.append((abs(mu), prof(nm, 0.40)[3]))
        e_null = max(x for x,_ in nulls); null_C = max(c for _,c in nulls)
        res[t] = dict(M=M, e=e_null, nC=null_C)
        res[t]['cls'] = classify(M, e_null, null_C)
        # gamma curve
        res[t]['gam'] = {d: (lambda a: a[2]+a[3])(prof(M, d)) for d in (0.1,0.2,0.4,0.8,1.2)}
        # per item classes (own)
        ic = {}
        for ax, p in zip(ITEMS, per):
            ic[ax.split('__')[0][3:]] = classify(grid(p), e_null, null_C)[0]
        res[t]['items'] = ic
    return res

if __name__ == '__main__':
    r = run()
    print("model            class            mu    A     C    p     D  gamma@0.1/0.4/0.8  e_null items")
    for t, x in r.items():
        c, mu, A, C, p, D = x['cls']
        print(f"{t:17s} {c:16s} {mu:+.2f} {A:.2f} {C:.3f} {p:.3f} {int(D)} {x['gam'][0.1]:.2f}/{x['gam'][0.4]:.2f}/{x['gam'][0.8]:.2f}  e={x['e']:.2f} {x['items']}")
    cnt = Counter(x['cls'][0] for x in r.values())
    print(cnt)
    lin = defaultdict(list)
    for t, x in r.items(): lin[LINEAGE[t]].append(x['cls'][0]=='STICKY')
    print('lineage-weighted STICKY', sum(sum(v)/len(v) for v in lin.values())/len(lin))
    medC = st.median(x['cls'][3] for x in r.values()); medk = st.median((x['cls'][2]/(x['cls'][2]+x['cls'][3]) if x['cls'][2]+x['cls'][3]>0 else 1) for x in r.values())
    print('median C', medC, 'median kappa', medk)
    print('median gamma curve', {d: round(st.median(x['gam'][d] for x in r.values()),3) for d in (0.1,0.2,0.4,0.8,1.2)})
    # STICKY+WEAK
    sw = sum(1 for x in r.values() if x['cls'][0] in ('STICKY','WEAK-CONSISTENT'))
    print('STICKY+WEAK-CONSISTENT', sw)
