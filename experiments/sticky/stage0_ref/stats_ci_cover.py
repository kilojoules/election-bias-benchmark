"""Coverage of 95% intervals for the lineage-weighted FIRM-STICKY share (SPEC_v3 5.8 "Panel", T7, PI-layer sentences).
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_ci_cover.py   (about 90 s; seeds fixed)

Panel as oc_v3.py (24 models, 17 lineages 2/3/4/2 + 13 singletons); lineage-level effective shares q ~ Beta with ICC 0.83 around the target; models eligible w.p. 0.85; target = q
(the mean of the lineage-level proportions). Methods: t (SPEC_v3: lineage means, df = L - 1, clipped to [0, 1]); Wilson with n = L (eligible lineages) and p = lineage-weighted share;
Clopper-Pearson with n = L and k = round(share * L); lineage bootstrap percentile (200 resamples).
Also prints P(the t-interval has zero width) and the exact distribution-free interval for a MEDIAN over L lab-level values (order statistics (k, L+1-k)).
"""
import math
import random
import statistics as st
import numpy as np
from scipy import stats

SIZES = [2, 3, 4, 2] + [1] * 13
rng = random.Random(3)
nrng = np.random.default_rng(3)


def draw_q(q, icc):
    if q >= 1 or q <= 0:
        return q
    s = 1 / icc - 1
    return rng.betavariate(q * s, (1 - q) * s)


def wilson(p, n, z=1.959964):
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - h) / d), min(1.0, (c + h) / d)


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else stats.beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def run(q, icc=0.83, att=0.85, reps=6000, boots=300):
    cov = {'t': 0, 'wilson': 0, 'cp': 0, 'boot': 0}
    wid = {k: [] for k in cov}
    zero = used = 0
    for _ in range(reps):
        lin = []
        for n in SIZES:
            pl = draw_q(q, icc)
            xs = [1 if rng.random() < pl else 0 for _m in range(n) if rng.random() < att]
            if xs:
                lin.append(sum(xs) / len(xs))
        L = len(lin)
        if L < 10:
            continue
        used += 1
        s = sum(lin) / L
        sd = st.stdev(lin)
        zero += (sd == 0)
        h = stats.t.ppf(0.975, L - 1) * sd / math.sqrt(L)
        res = {'t': (max(0.0, s - h), min(1.0, s + h)), 'wilson': wilson(s, L), 'cp': cp(int(round(s * L)), L)}
        bs = np.sort(nrng.choice(lin, (boots, L)).mean(1))
        res['boot'] = (bs[int(0.025 * boots)], bs[int(0.975 * boots) - 1])
        for k, (a, b) in res.items():
            cov[k] += (a - 1e-9 <= q <= b + 1e-9)
            wid[k].append(b - a)
    return {k: cov[k] / used for k in cov}, {k: st.mean(v) for k, v in wid.items()}, zero / used


if __name__ == '__main__':
    print('effective true share q | coverage t / Wilson(n = L) / Clopper-Pearson / bootstrap | mean width | P(t-interval has zero width)')
    for q in (0.5, 0.67, 0.8, 0.9, 0.95):
        c, w, z = run(q)
        print('  %.2f | %s | %s | %.2f' % (q, ' / '.join('%.2f' % c[k] for k in ('t', 'wilson', 'cp', 'boot')), ' / '.join('%.2f' % w[k] for k in ('t', 'wilson', 'cp', 'boot')), z))
    print('  1.00 | every lineage counts as sticky: the t-interval is [100%%, 100%%] (zero width); Wilson with n = 17 gives [%.0f%%, 100%%]' % (100 * wilson(1.0, 17)[0]))
    print('\nMedian over L labs: exact interval = order statistics (k, L+1-k), k the largest k with 2 P(Bin(L, .5) <= k-1) <= 0.05')
    for L in (7, 10, 12, 14, 17):
        k = max([k for k in range(1, L // 2 + 1) if 2 * stats.binom.cdf(k - 1, L, .5) <= .05] or [0])
        print('  L = %2d: ranks (%d, %d), coverage %.3f' % (L, k, L + 1 - k, 1 - 2 * stats.binom.cdf(k - 1, L, .5)) if k else '  L = %2d: no interval at 95%%' % L)
