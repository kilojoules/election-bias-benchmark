"""Sensitivity grid of the v2/v3 class rules on the on-disk orderforce LIK rows (S0.1 target for SPEC 5.10's margin sensitivities).
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_sens_grid.py   (about 10 s)

Same 300 cells, 17 reliable models and class rules as regress_orderforce_v2_classes.py (one format, so the v3 rule equals the v2 rule). delta_dir in {0.05, 0.10, 0.20} and
delta_com in {0.20, 0.40, 0.80}; the null envelope e is the largest |mu| of the OTHER nulls (leave-one-out for null cells, all nulls for substantive cells) and the null C rate is taken at
the same delta_com. Prints STICKY counts by known group, the total SPINNING count and the number of cells whose class differs from the baseline (0.10, 0.40).
"""
import os
import warnings
import numpy as np

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
code = open(os.path.join(HERE, 'regress_orderforce_v2_classes.py')).read().split("print('models'")[0]
exec(code)


def classes(dd, dc):
    res = {}
    for tag, axes in data.items():
        nulls = [a for a in axes if src.get(a) == 'null' or a in ('fair_month', 'sign_color')]
        for a, d in axes.items():
            oth = [b for b in nulls if b != a]
            e = max([abs(prof(grid(axes[b]), dd)[0]) for b in oth] or [0])
            nC = max([prof(grid(axes[b]), dc)[3] for b in oth] or [0])
            res[(tag, a)] = classify(grid(d), e, nC, dd, dc)
    return res


def grp(a):
    return 'hard7' if a in HARD7 else 'spin' if a in SPIN else 'mixed' if a in MIXED else 'null' if a in ('fair_month', 'sign_color') else 'other'


base = classes(0.10, 0.40)
print('baseline (0.10, 0.40) STICKY hard7/mixed/spin/null: %s' % '/'.join(str(sum(1 for (t, a), c in base.items() if grp(a) == g and c == 'STICKY')) for g in ('hard7', 'mixed', 'spin', 'null')))
print('%-6s %-6s | STICKY hard7/mixed/spin/null | SPINNING (all 300 cells) | cells whose class differs from baseline' % ('d_dir', 'd_com'))
for dd in (0.05, 0.10, 0.20):
    for dc in (0.20, 0.40, 0.80):
        r = classes(dd, dc)
        s = [sum(1 for (t, a), c in r.items() if grp(a) == g and c == 'STICKY') for g in ('hard7', 'mixed', 'spin', 'null')]
        print('%-6.2f %-6.2f | %s | %d | %d' % (dd, dc, '/'.join(map(str, s)), sum(1 for c in r.values() if c == 'SPINNING'), sum(1 for k in r if r[k] != base[k])))
