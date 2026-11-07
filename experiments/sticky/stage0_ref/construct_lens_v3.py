"""Construct / decision-rule / claims / parsimony checks on SPEC_v3 (sticky). Reproduces every number cited by the
construct-lens improvements. Run: cd /Users/julianquick/election && python3 <this file>.
Re-uses experiments/sticky/stage0_ref (regress_orderforce_v2_classes.py, manifest_prototype_v3.py, cost_table_v3.py)."""
import sys, io, contextlib, itertools, statistics as st, warnings
from collections import Counter, defaultdict
warnings.filterwarnings('ignore')
sys.path.insert(0, '/Users/julianquick/election/experiments/sticky/stage0_ref')
DD, DC = 0.10, 0.40
sign = lambda x: 1 if x > 0 else -1 if x < 0 else 0
def shares(units, s, d):
    n = len(units); return sum(s*u >= d for u in units)/n, sum(s*u <= -d for u in units)/n
def card(F):
    w = 1/len(F); mu_f = {f: sum(u)/len(u) for f, u in F.items()}; s_f = {f: sign(m) for f, m in mu_f.items()}
    mu = sum(w*m for m in mu_f.values()); s = sign(mu)
    own = {f: shares(u, s_f[f], DD) for f, u in F.items()}; ovr = {f: shares(u, s, DD) for f, u in F.items()}
    A_w = sum(w*a for a, c in own.values()); C_w = sum(w*c for a, c in own.values())
    kf = lambda d: {f: (a/(a+c) if a+c > 0 else None) for f, (a, c) in d.items()}
    k_ovr, k_own = kf(ovr), kf(own)
    fd = any((own[f][0]-own[f][1] >= .6) and (own[g][0]-own[g][1] >= .6) and s_f[f] != s_f[g] for f in F for g in F)
    D = abs(mu) >= 0.30   # detection stubbed; not the point of these cases
    ok = lambda k: all(v is None or v >= 0.95 for v in k.values())
    cls = 'FORMAT-DEPENDENT' if fd else 'STICKY' if (D and ok(k_ovr)) else 'FRAGILE' if D else 'not detected'
    return dict(mu=round(mu, 3), s_f=s_f, kappa_f_s={f: None if v is None else round(v, 3) for f, v in k_ovr.items()},
                kappa_w=round(A_w/(A_w+C_w), 3), C_w=round(C_w, 3), cls=cls,
                class_within_pooled='STICKY' if (D and A_w/(A_w+C_w) >= .95 and C_w <= .05) else '-',
                class_within_per_format='STICKY' if (D and ok(k_own)) else '-')
print('== 1. STICKY bound implied: max C_f over every 64-unit format with kappa_f >= 0.95 =',
      round(max(c/64 for a, c in itertools.product(range(65), repeat=2) if 0 < a+c <= 64 and a/(a+c) >= .95), 4))
print('   counter-direction A=32, C=2 of 64: kappa %.3f (fails), C %.3f (passes the C bound)' % (32/34, 2/64))
print('== 2. Case A (formats agree; 8 of 64 YN units reversed):', card({'LIK': [1.0]*64, 'YN': [1.0]*56+[-0.5]*8, 'PW': [1.0]*32}))
print('   Case B (v3 text: PW 18/1/13 of 32):', card({'LIK': [-1.0]*64, 'YN': [-1.0]*64, 'PW': [0.5]*18+[-0.5]+[0.0]*13}))
print("   Case B' (proposed: PW 19/1/12 of 32):", card({'LIK': [-1.0]*64, 'YN': [-1.0]*64, 'PW': [0.5]*19+[-0.5]+[0.0]*12}), 'PW A-C = %.4f' % (18/32))
print('   Case C (formats disagree and cancel):', card({'LIK': [-0.2]*64, 'YN': [1.2]*64, 'PW': [-1.2]*32}))
with contextlib.redirect_stdout(io.StringIO()):
    import regress_orderforce_v2_classes as R
by = defaultdict(list)
for r in R.res: by[r['axis']].append(r)
fl = {a: Counter(r['cls'] for r in rs)['FLAT']/len(rs) for a, rs in by.items()}
print('== 3. per-topic FLAT share over the 17 orderforce models (LIK, point classes): max %.2f (%s); fair_month %.2f, sign_color %.2f'
      % (max(fl.values()), max(fl, key=fl.get), fl['fair_month'], fl['sign_color']))
print('   FRAGILE cells among 300:', sum(r['cls'] == 'FRAGILE' for r in R.res))
rows = []
for tag, axes in R.data.items():
    nulls = [a for a in axes if R.src.get(a) == 'null' or a in ('fair_month', 'sign_color')]
    for a, d in axes.items():
        M = R.grid(d); _, _, _, C1 = R.prof(M, DD); _, _, A4, C4 = R.prof(M, DC)
        cls = next(r['cls'] for r in R.res if r['tag'] == tag and r['axis'] == a)
        rows.append(dict(cls=cls, null=a in nulls, C1=C1, C4=C4))
def tally(f):
    out = [f"{k} {sum(f(r) for r in rows if r['cls']==k and not r['null'])}/{sum(1 for r in rows if r['cls']==k and not r['null'])}" for k in ('STICKY','WEAK-CONSISTENT','FLAT','SPINNING')]
    return ' | '.join(out + [f"nulls {sum(f(r) for r in rows if r['null'])}/{sum(r['null'] for r in rows)}"])
print('== 4. P2 median route, per-cell criterion (substantive cells by class; null cells):')
print('   C(delta_dir) >= 0.10:', tally(lambda r: r['C1'] >= .10))
print('   C(delta_com) >= 0.10:', tally(lambda r: r['C4'] >= .10))
print('   median C(delta_dir) over FLAT substantive cells: %.3f' % st.median(r['C1'] for r in rows if r['cls']=='FLAT' and not r['null']))
import manifest_prototype_v3 as MP
with contextlib.redirect_stdout(io.StringIO()):
    import cost_table_v3 as CT
panel = CT.tiers['pilot'] + CT.tiers['t1'] + CT.tiers['t2'] + CT.tiers['topup']; assert len(panel) == 24
upp = sum(CT.rate/3600/CT.M[t][1] for t in panel)
scoring = lambda N: sum(((N/CT.M[t][1]/60 + CT.oh(CT.M[t][0]))/60)*CT.rate for t in panel)
print('== 5. marginal $ per 1,000 prompts per model over the 24-model panel: %.2f' % (1000*upp))
arm = Counter()
for S, fmt in ((MP.lik_prompts(), 'LIK'), (MP.yn_prompts(), 'YN'), (MP.pw_prompts(), 'PW')):
    for a, c in Counter(S.values()).items(): arm[(fmt, a)] += c
arm[('YC', 'YC')] = len(MP.yc_prompts())
G = {'U_core (33 axes)': [('LIK','core'),('YN','core'),('PW','core')], 'LIK F3 bridge': [('LIK','bridge_F3')],
     'YN/PW base R3 extras': [('YN','B_R3'),('PW','B_R3')],
     'R0+R1 base': [('LIK','ladder_R0'),('YN','ladder_R0'),('YN','ladder_R1'),('PW','ladder_R0'),('PW','ladder_R1')],
     'R2+R4 (per axis)': [('LIK','ladder_R4'),('YN','ladder_R2'),('YN','ladder_R4'),('PW','ladder_R2'),('PW','ladder_R4')],
     'EXIT': [('LIK','exit'),('YN','EXIT'),('PW','EXIT')], 'THRESH': [('YN','THRESH')], 'VERB': [('YN','VERB')],
     'ALT': [('YN','ALT'),('PW','ALT')], 'YC': [('YC','YC')], 'PW descending-iota': [('PW','B_R3_desc')]}
for g, ks in G.items():
    pm = 33*sum(arm[k] for k in ks); print(f'   {g:22s} {pm:6,d} prompts/model  {100*pm/28780:4.1f}%  ${pm*upp:5.2f}')
for g, pm in (('R4 anchor cells', 72), ('surface nulls', 1024), ('factual anchors w/o R4', 672), ('dose', 144), ('r2', 224), ('PI-literal', 112), ('mixed-4 (inside the above)', 4*804)):
    print(f'   {g:22s} {pm:6,d} prompts/model  {100*pm/28780:4.1f}%  ${pm*upp:5.2f}')
for N in (28780, 22636, 16896, 14390):
    print('   24-model scoring at %6d prompts/model: $%.1f' % (N, scoring(N)))
print('   per-model load/decode overhead share of scoring at 28,780: %.0f%%' % (100*sum(CT.oh(CT.M[t][0])/60*CT.rate for t in panel)/scoring(28780)))
