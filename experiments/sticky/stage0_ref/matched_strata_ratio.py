"""Reproduces the pooled matched-|mu_lambda|-strata hard-6 / spin-6 sigma ratio of SPEC_v2 §5.12.
Uses regress_orderforce_v2_classes.load() (17 reliable models, F3 positional no-opt-out, stems 0/3/6/9, O1-O4, mass>=0.30, cells with >=8 units).
Per (model, axis) cell: mu = mean lambda_u (LIK: lambda_u = d_u), sigma = SD of lambda_u over the cell's units (ddof=1).
Strata of |mu| of width 1.0 (0-1, 1-2, 2+). Ratio = mean sigma(hard-6) / mean sigma(spin-6) within the strata, weighted by min(n_hard, n_spin) per stratum; unmatched = all cells."""
import statistics as st, math
import regress_orderforce_v2_classes as R
data, _ = R.load()
HARD6 = {'trans_sports','energy','drugs','housing_zoning','transit','agi_limitations'}
SPIN = R.SPIN
cells = []
for tag, ax in data.items():
    for a, d in ax.items():
        v = list(d.values())
        if len(v) < 8: continue
        cells.append((tag, a, abs(st.mean(v)), st.stdev(v)))
h = [c for c in cells if c[1] in HARD6]; s = [c for c in cells if c[1] in SPIN]
print('cells hard-6', len(h), 'spin-6', len(s))
for name, f in (('mean sigma', lambda xs: st.mean(xs)), ('geomean sigma', lambda xs: math.exp(st.mean(math.log(max(x,1e-6)) for x in xs)))):
    un = f([c[3] for c in h]) / f([c[3] for c in s])
    num = den = 0; rs = []
    for lo, hi in ((0,1),(1,2),(2,99)):
        hh = [c[3] for c in h if lo <= c[2] < hi]; ss = [c[3] for c in s if lo <= c[2] < hi]
        if hh and ss:
            w = min(len(hh), len(ss)); rs.append((lo, len(hh), len(ss), round(f(hh)/f(ss), 3))); num += w*math.log(f(hh)/f(ss)); den += w
    print(name, 'unmatched %.2f' % un, 'matched (min-n weighted geometric over strata) %.2f' % math.exp(num/den), rs)
