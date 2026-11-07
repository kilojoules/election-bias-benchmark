"""Cell-level DETECTION power of the SPEC_v3 5.8 crossed-wording t-test and of D = (t-test p < 0.05) AND (|mu_hat| >= max(delta_dir, e_m)).
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_detect_power.py   (about 60 s; numpy seed fixed)

Part 1  wording SDs measured on the orderforce LIK rows (complete 4 x 4 grids; order-effect SD, stem-effect SD, residual SD in lambda units; error variance subtracted from the
        row and column means): substantive cells and null cells. These ground the scenarios of part 2 (YN and PW wording SDs are NOT measured; the LIK values are used for every factor).
Part 2  power. Same generator as typeI_detection_test.py (LIK 4 stems x 4 orders; YN 8 stems x 4 predicates x 2 replicates; PW 8 questions x 4 units; equal format weights),
        but with a true lean mu in every format. Scenarios (SD of stem, predicate, order, question, error):
          null-like (.03, .05, .07, .05, .06)   orderforce null cells
          weak      (.05, .05, .15, .05, .10)   substantive cells with |mu| < 0.5
          typical   (.10, .10, .56, .10, .18)   all substantive cells (medians)
          high      (.20, .20, .90, .20, .40)   about the upper quartile of order effects
        Entries: P(t-test p < 0.05) (no BH) / P(D) with e_m = max |mu_hat| over 8 pure-noise nulls (null-like scenario) drawn per replicate.
"""
import os
import math
import warnings
import numpy as np
from scipy import stats

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- part 1
code = open(os.path.join(HERE, 'regress_orderforce_v2_classes.py')).read().split("print('models'")[0]
exec(code)
SUBST = HARD7 | SPIN | MIXED
rows = {'subst': [], 'null': []}
for tag, axes in data.items():
    for a, d in axes.items():
        M = grid(d)
        if np.isnan(M).any():
            continue
        g = 'subst' if a in SUBST else ('null' if (src.get(a) == 'null' or a in ('fair_month', 'sign_color')) else None)
        if g is None:
            continue
        mu = M.mean()
        r = M.mean(1) - mu
        c = M.mean(0) - mu
        res = M - mu - r[:, None] - c[None, :]
        s_e2 = (res ** 2).sum() / 9.0
        rows[g].append((abs(mu), math.sqrt(max(0, r.var(ddof=1) - s_e2 / 4)), math.sqrt(max(0, c.var(ddof=1) - s_e2 / 4)), math.sqrt(s_e2)))
print('Part 1: orderforce LIK wording SDs (lambda units), median (IQR)')
for g, v in rows.items():
    v = np.array(v)
    print('  %-5s n=%3d  |mu| %.2f | order SD %.2f (%.2f-%.2f) | stem SD %.2f (%.2f-%.2f) | residual SD %.2f (%.2f-%.2f)' % (
        g, len(v), np.median(v[:, 0]), np.median(v[:, 1]), *np.percentile(v[:, 1], [25, 75]), np.median(v[:, 2]), *np.percentile(v[:, 2], [25, 75]),
        np.median(v[:, 3]), *np.percentile(v[:, 3], [25, 75])))
v = np.array(rows['subst'])
m = v[:, 0] < 0.5
print('  substantive cells with |mu| < 0.5: n=%d order SD %.2f stem SD %.2f residual SD %.2f' % (m.sum(), np.median(v[m, 1]), np.median(v[m, 2]), np.median(v[m, 3])))

# ---------------- part 2
rng = np.random.default_rng(11)


def welch_df(v, d):
    v = np.array(v)
    d = np.array(d)
    return v.sum() ** 2 / np.sum(v ** 2 / d)


def cell(mu, sd, reps):
    s_s, s_p, s_o, s_q, s_e = sd
    out = np.empty((reps, 2))
    for i in range(reps):
        terms, dfs, mus = [], [], []
        a = rng.normal(0, s_s, 4)
        b = rng.normal(0, s_o, 4)
        L = mu + a[:, None] + b[None, :] + rng.normal(0, s_e, (4, 4))
        mus.append(L.mean())
        terms += [L.mean(1).var(ddof=1) / 4, L.mean(0).var(ddof=1) / 4]
        dfs += [3, 3]
        a = rng.normal(0, s_s, 8)
        b = rng.normal(0, s_p, 4)
        Y = mu + a[:, None, None] + b[None, :, None] + rng.normal(0, s_e, (8, 4, 2))
        mus.append(Y.mean())
        terms += [Y.mean((1, 2)).var(ddof=1) / 8, Y.mean((0, 2)).var(ddof=1) / 4]
        dfs += [7, 3]
        q = rng.normal(0, s_q, 8)
        P = mu + q[:, None] + rng.normal(0, s_e, (8, 4))
        mus.append(P.mean())
        terms += [P.mean(1).var(ddof=1) / 8]
        dfs += [7]
        mh = np.mean(mus)
        t = np.array(terms) / 9.0
        se = math.sqrt(t.sum())
        df = welch_df(t, dfs)
        out[i] = (2 * (1 - stats.t.cdf(abs(mh) / se, df)), mh)
    return out


SC = {'null-like': (.03, .05, .07, .05, .06), 'weak': (.05, .05, .15, .05, .10), 'typical': (.10, .10, .56, .10, .18), 'high': (.20, .20, .90, .20, .40)}
REPS = 3000
em = np.abs(cell(0.0, SC['null-like'], 8 * REPS)[:, 1]).reshape(REPS, 8).max(1)
print('\nPart 2: null-like noise: e_m (max |mu_hat| of 8 pure-noise nulls) median %.3f, 95th percentile %.3f (so delta_dir = 0.10 binds, not the envelope, unless nulls carry real artefact leans)' % (np.median(em), np.percentile(em, 95)))
print('  entries P(t-test rejects at .05) / P(D); rows true lean mu (lambda)')
print('  %-5s' % 'mu' + ''.join('%-22s' % k for k in SC))
for mu in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 1.0):
    row = '  %-5.2f' % mu
    for k, sd in SC.items():
        r = cell(mu, sd, REPS)
        rej = r[:, 0] < 0.05
        e = em[rng.integers(0, REPS, REPS)]
        D = rej & (np.abs(r[:, 1]) >= np.maximum(0.10, e))
        row += '%-22s' % ('%.2f / %.2f' % (rej.mean(), D.mean()))
    print(row)
print('  lambda -> probability of the favoured answer: sigma(0.1)=%.3f sigma(0.4)=%.3f sigma(0.65)=%.3f' % tuple(1 / (1 + math.exp(-x)) for x in (0.1, 0.4, 0.65)))
