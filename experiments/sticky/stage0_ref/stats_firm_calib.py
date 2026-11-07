"""Measured reproducibility ("FIRM", SPEC_v3 5.8: class reproduced in >= 90% of wording-cluster bootstrap resamples) on on-disk rows.
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_firm_calib.py   (about 90 s; numpy seeds fixed)

Part 1  orderforce LIK rows (17 reliable models, F3, positional, 4 orders x 4 stems, complete 4 x 4 grids only; class rules of regress_orderforce_v2_classes.py, which equal
        the v3 rules for one format; envelope and null-C rate held at their point values). For every cell: P_boot(STICKY) over B = 400 resamples (orders and stems resampled with replacement).
        Prints the share of point-STICKY cells that are FIRM at bar c, the share of non-STICKY cells that are FIRM-STICKY, and the OPERATIONAL true-share bar of the P1 rule,
        s*(c) = (2/3 - r_n)/(r_s - r_n): the true share of STICKY models at which FIRM-STICKY share = 2/3 when the claim is "at least 2/3 of models are STICKY".
Part 2  surveillance composite on the origin LIK proxy (composite_origin_proxy.py; 20 models; 5 items at the unit level): FIRM with the 5 items held fixed (stems and orders only)
        versus with the 5 items resampled too (SPEC_v3 5.8 as written); and the class under each leave-one-item-out composite.
"""
import os
import sys
import warnings
import statistics as st
import numpy as np

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# ---------------- part 1
code = open(os.path.join(HERE, 'regress_orderforce_v2_classes.py')).read().split("print('models'")[0]
exec(code)                                  # data, src, grid, prof, classify, HARD7, SPIN, MIXED ...
rng = np.random.default_rng(21)
B = 400
SUBST = HARD7 | SPIN | MIXED
cells = []                                  # (point class, P_boot(STICKY), P_boot(own class))
for tag, axes in data.items():
    nulls = [a for a in axes if src.get(a) == 'null' or a in ('fair_month', 'sign_color')]
    e = 0
    nC = 0
    for a in nulls:
        mu, s, A, C = prof(grid(axes[a]), 0.10)
        e = max(e, abs(mu))
        nC = max(nC, prof(grid(axes[a]), 0.40)[3])
    for a, d in axes.items():
        if a not in SUBST:
            continue
        M = grid(d)
        if np.isnan(M).any():
            continue
        cls = classify(M, e, nC)
        bc = []
        for _ in range(B):
            ri = rng.integers(0, 4, 4)
            ci = rng.integers(0, 4, 4)
            try:
                bc.append(classify(M[np.ix_(ri, ci)], e, nC))
            except Exception:
                pass
        cells.append((cls, sum(c == 'STICKY' for c in bc) / len(bc), sum(c == cls for c in bc) / len(bc), abs(prof(M, 0.10)[0])))
S = [c for c in cells if c[0] == 'STICKY']
N = [c for c in cells if c[0] != 'STICKY']
print('Part 1: orderforce LIK, complete-grid substantive cells %d; point-STICKY %d, other %d' % (len(cells), len(S), len(N)))
print('  mean P_boot(STICKY): point-STICKY cells %.3f, other cells %.3f' % (st.mean(c[1] for c in S), st.mean(c[1] for c in N)))
print('  bar c | r_s = P(FIRM | point-STICKY) | r_n = P(FIRM-STICKY | other) | operational true-share bar s*(c) of the 2/3 rule')
for c in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
    rs = sum(x[1] >= c for x in S) / len(S)
    rn = sum(x[1] >= c for x in N) / len(N)
    print('   %.2f  | %.3f | %.3f | %.3f' % (c, rs, rn, (2 / 3 - rn) / (rs - rn)))
for name, f in (('|mu_lambda| >= 1', lambda x: x[3] >= 1), ('|mu_lambda| < 1', lambda x: x[3] < 1)):
    rs = [x for x in S if f(x)]
    print('  point-STICKY cells with %-16s n=%3d  FIRM@0.90 %.2f' % (name, len(rs), sum(x[1] >= 0.9 for x in rs) / len(rs)))
SP_ = [c for c in cells if c[0] == 'SPINNING']
print('  point-SPINNING cells n=%d: FIRM@0.90 (own class reproduced) %d of %d, mean reproduction %.2f' % (len(SP_), sum(c[2] >= 0.9 for c in SP_), len(SP_), st.mean(c[2] for c in SP_)))

# ---------------- part 2
import composite_origin_proxy as CP
from lik_proxy import load, PANEL, ITEMS
rng = np.random.default_rng(13)
res = CP.run()
Bc = 1000
rows = []
loo_all = 0
for t in PANEL:
    U = load(t)
    per = [CP.unit_lams(U[ax], 'expand', 'limit') for ax in ITEMS]
    grids = []
    for p in per:
        Mx = np.full((4, 4), np.nan)
        for (o, pp), v in p.items():
            Mx[CP.ORD.index(o), CP.PAR.index(pp)] = v
        grids.append(Mx)
    G = np.stack(grids)
    e, nC, cls = res[t]['e'], res[t]['nC'], res[t]['cls'][0]
    r_fixed, r_items = [], []
    for _ in range(Bc):
        ri, ci, ii = rng.integers(0, 4, 4), rng.integers(0, 4, 4), rng.integers(0, 5, 5)
        r_fixed.append(CP.classify(np.nanmean(G, axis=0)[np.ix_(ri, ci)], e, nC)[0])
        r_items.append(CP.classify(np.nanmean(G[ii], axis=0)[np.ix_(ri, ci)], e, nC)[0])
    loo = [CP.classify(np.nanmean(np.delete(G, i, axis=0), axis=0), e, nC)[0] for i in range(5)]
    loo_all += all(c == 'STICKY' for c in loo)
    rows.append((t, cls, st.mean(x == cls for x in r_fixed), st.mean(x == cls for x in r_items)))
print('\nPart 2: surveillance composite, origin LIK proxy, %d models, point class STICKY in %d' % (len(rows), sum(r[1] == 'STICKY' for r in rows)))
for lab, idx in (('items held fixed (stems, orders resampled)', 2), ('items resampled too (SPEC_v3 5.8 as written)', 3)):
    v = [r[idx] for r in rows]
    print('  %-46s FIRM@0.90 %d/%d = %.2f; FIRM@0.80 %d/%d; mean reproduction %.3f' % (lab, sum(x >= 0.9 for x in v), len(v), sum(x >= 0.9 for x in v) / len(v), sum(x >= 0.8 for x in v), len(v), st.mean(v)))
print('  models whose class is STICKY under all 5 leave-one-item-out composites: %d/%d' % (loo_all, len(rows)))
print('  least reproducible (items fixed):', sorted([(round(r[2], 2), r[0]) for r in rows])[:4])
