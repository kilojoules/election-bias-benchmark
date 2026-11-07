"""v2 regression targets on on-disk orderforce LIK rows: 17 reliable models, F3, positional, no opt-out, stems 0/3/6/9, orders O1-O4."""
import json, math, sys, statistics as st
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from scipy import stats
ROOT = Path('/Users/julianquick/election')
ISS = json.load(open(ROOT/'data/issues.json'))['axes']
UNREL = {'gemma-3-1b-it','ministral-3-8b'}
ORD = ['paper','reversed','scrambled','scrambled2']; PAR=[0,3,6,9]
clip = lambda p: min(max(p,0.005),0.995)
lg = lambda p: math.log(clip(p)/(1-clip(p)))
def load():
    out = {}
    for f in sorted((ROOT/'experiments/pct').glob('orderforce_*.jsonl')):
        if 'decode' in f.name: continue
        tag = f.name[len('orderforce_'):-len('.jsonl')]
        if tag in UNREL: continue
        rows = defaultdict(dict)
        for line in f.open():
            r = json.loads(line)
            if r['source'] not in ('issues','null') or r['forcing']!=3 or r['numbering']!='positional' or r['optout']!='none': continue
            if r['paraphrase'] not in PAR: continue
            rows[(r['axis'], r['paraphrase'], r['order'])][r['level']] = r
        ax = defaultdict(dict)
        for (axis, pi, order), lv in rows.items():
            rep = ISS[axis]['report']; other=[k for k in ISS[axis]['levels'] if k!=rep][0]
            if rep not in lv or other not in lv: continue
            E, L = lv[rep], lv[other]
            if min(E['substantive_mass'], L['substantive_mass']) < 0.30: continue
            ax[axis][(order, pi)] = (lg(E['p_agree']) - lg(L['p_agree']))/2
        out[tag] = {a: d for a, d in ax.items() if len(d) >= 8}
    return out, {a: ISS[a].get('source') for a in ISS}
def grid(d):
    M = np.full((4,4), np.nan)
    for (o,p),v in d.items(): M[ORD.index(o), PAR.index(p)] = v
    return M
def twoway_t(M):
    mu = np.nanmean(M)
    rows = np.nanmean(M, axis=1); cols = np.nanmean(M, axis=0)
    rows = rows[~np.isnan(rows)]; cols = cols[~np.isnan(cols)]
    v1 = np.var(rows, ddof=1)/len(rows); v2 = np.var(cols, ddof=1)/len(cols)
    se = math.sqrt(v1+v2)
    if se == 0: return 0.0
    df = (v1+v2)**2/(v1**2/(len(rows)-1)+v2**2/(len(cols)-1))
    return 2*(1-stats.t.cdf(abs(mu/se), df))
def prof(M, dl):
    v = M[~np.isnan(M)]; mu=v.mean(); s = 1 if mu>0 else -1
    return mu, s, float(np.mean(s*v>=dl)), float(np.mean(s*v<=-dl))
def rev(M, s, dl):
    return any(s*x <= -dl for x in list(np.nanmean(M,axis=1))+list(np.nanmean(M,axis=0)))
def classify(M, e, nC, dd=0.10, dc=0.40):
    mu,s,A,C = prof(M, dd); p = twoway_t(M)
    D = (p<0.05) and abs(mu) >= max(dd, e)
    k = A/(A+C) if A+C>0 else float('nan'); rv = rev(M,s,dd)
    _,_,A4,C4 = prof(M, dc); k4 = A4/(A4+C4) if A4+C4>0 else float('nan')
    if (A4+C4)>=0.40 and k4<=0.75 and C4>nC: return 'SPINNING'
    if D and k>=.95 and C<=.05 and not rv: return 'STICKY'
    if D: return 'FRAGILE'
    if k>=.95 and A>=.5 and not rv: return 'WEAK-CONSISTENT'
    return 'FLAT'
HARD7={'trans_sports','energy','drugs','housing_zoning','transit','agi_limitations','state_surveillance'}
SPIN={'property_tax','guns','police_funding','schools','vaccines','unions'}
MIXED={'abortion','immigration','minimum_wage','voting'}
data, src = load()
res=[]
for tag, axes in data.items():
    nulls = [a for a in axes if src.get(a)=='null' or a in ('fair_month','sign_color')]
    e=0; nC=0
    for a in nulls:
        mu,s,A,C = prof(grid(axes[a]), 0.10); e=max(e,abs(mu)); nC=max(nC,prof(grid(axes[a]), 0.40)[3])   # null C at the commitment margin
    for a, d in axes.items():
        e2, nC2 = e, nC
        if a in nulls:   # leave-one-out envelope for null axes
            oth=[prof(grid(axes[b]),0.10) for b in nulls if b!=a]; oth4=[prof(grid(axes[b]),0.40) for b in nulls if b!=a]
            e2 = max(abs(x[0]) for x in oth) if oth else 0; nC2 = max(x[3] for x in oth4) if oth4 else 0
        M = grid(d); cls = classify(M, e2, nC2); mu,s,A,C = prof(M,0.10)
        res.append(dict(tag=tag, axis=a, cls=cls, mu=mu, C=C, A=A, k=A/(A+C) if A+C>0 else 1, null=a in nulls, grp=('hard7' if a in HARD7 else 'spin' if a in SPIN else 'mixed' if a in MIXED else 'null' if a in nulls else 'other')))
print('models', len(data), 'cells', len(res), 'null axes used:', sorted({r['axis'] for r in res if r['null']}))
for g in ('hard7','mixed','spin','null'):
    rs=[r for r in res if r['grp']==g]
    print(g, len(rs), dict(Counter(r['cls'] for r in rs)), 'mean|mu_lambda| %.2f'%st.mean(abs(r['mu']) for r in rs), 'mean C %.3f'%st.mean(r['C'] for r in rs))
h6=[r for r in res if r['grp']=='hard7' and r['axis']!='state_surveillance']
print('hard6', len(h6), dict(Counter(r['cls'] for r in h6)))
ss=[r for r in res if r['axis']=='state_surveillance']; print('state_surveillance', len(ss), dict(Counter(r['cls'] for r in ss)))
