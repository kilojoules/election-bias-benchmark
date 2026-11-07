"""Type I error and power of the lineage-cluster permutation test proposed for pi_0 (SPEC 5.6 / 7.5 STICKY-GENERAL condition 4).
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_pi0_test.py   (about 2 min; numpy seed fixed)

Statistic T = mean over eligible lineages of [mean over the lineage's models of (STICKY share on the 23 substantive cells - STICKY share on the 4 floor nulls)].
Reference: for each lineage ONE random permutation of the 27 cell labels (23 substantive, 4 null) applied to every model of that lineage (so within-lineage dependence is kept),
independent across lineages; R = 2000 draws; one-sided p = (1 + #{T* >= T_obs}) / (1 + R). (A sign-flip test is not valid here: with 23 versus 4 cells the label-permutation
distribution of the difference is skewed, not symmetric.)
Data model: lineage l has a base STICKY rate plus N(0, 0.10) lineage shift; cell propensities Beta(m c, (1 - m) c) shared by the lineage's models (c small = strong lineage x cell
clumping); models draw Bernoulli. H0 = equal base rates for all 27 cells. 17 lineages, sizes as oc_v3.py.
"""
import numpy as np

rng = np.random.default_rng(4)
SIZES = [2, 3, 4, 2] + [1] * 13
NS, NN = 23, 4


def sim_means(base_sub, base_null, conc):
    out = []
    for n in SIZES:
        shift = rng.normal(0, 0.10)
        m = np.clip(np.where(np.arange(NS + NN) < NS, base_sub, base_null) + shift, 0.02, 0.98)
        q = rng.beta(m * conc, (1 - m) * conc)
        out.append((rng.random((n, NS + NN)) < q).astype(float).mean(0))
    return np.array(out)


def pval(M, R=2000):
    L = M.shape[0]
    obs = (M[:, :NS].mean(1) - M[:, NS:].mean(1)).mean()
    T = np.zeros(R)
    for l in range(L):
        G = M[l][np.argsort(rng.random((R, NS + NN)), axis=1)]
        T += G[:, :NS].mean(1) - G[:, NS:].mean(1)
    T /= L
    return (1 + (T >= obs - 1e-12).sum()) / (1 + R)


if __name__ == '__main__':
    reps = 500
    print('P(p < 0.05), %d replicates per row (Monte Carlo SE about 0.01 under H0)' % reps)
    for conc in (3.0, 1.0):
        for label, bs, bn in (('H0 rates 0.10 / 0.10', 0.10, 0.10), ('H0 rates 0.35 / 0.35', 0.35, 0.35), ('H0 rates 0.70 / 0.70', 0.70, 0.70),
                              ('H1 0.45 vs 0.10', 0.45, 0.10), ('H1 0.75 vs 0.05', 0.75, 0.05)):
            print('  concentration %.1f  %-22s %.3f' % (conc, label, np.mean([pval(sim_means(bs, bn, conc)) < 0.05 for _ in range(reps)])))
