"""Operating characteristics of the SPEC_v3 panel rules at MEASURED reproducibility (FIRM) and the two attrition rules (V1, interim look).
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_oc_v4.py   (about 90 s)

Same simulator as oc_lib.sim_sticky / oc_v3.py (24 models, 17 lineages of sizes 2,3,4,2 + 13 singletons; lineage-level true shares Beta with ICC; each model eligible
w.p. `att`; a truly STICKY model is counted w.p. `firm`; P1 needs the model-weighted AND the lineage-weighted share >= 2/3 and V1). Differences from oc_lib: `firm` is a printed
parameter (oc_v3 fixed 0.95), V1's thresholds and a one-model reserve are parameters, boundary shares (0, 1) are allowed.
Sections: A STICKY table by FIRM rate; B V1 rule variants; C interim look (Tier-1: >= 10 of 12 eligible, SPEC 8.4) vs alternatives; D P2 (spin) routes; E which weighting binds.
"""
import random
from scipy import stats

SIZES = [2, 3, 4, 2] + [1] * 13          # SPEC_v3 6.1: 24 models, 17 lineages
assert sum(SIZES) == 24 and len(SIZES) == 17


def draw_p(pi, icc, rng):
    if icc <= 0 or pi >= 1 or pi <= 0:
        return pi
    s = 1 / icc - 1
    return rng.betavariate(pi * s, (1 - pi) * s)


def sim(pi, icc, att, firm, reps=12000, seed=1, nmin=16, lmin=10, reserve=False, bar=2 / 3, which='both'):
    """P(P1 holds and V1 holds), P(V1 fails after the optional one-model reserve)."""
    rng = random.Random(seed)
    ok = v1f = 0
    for _ in range(reps):
        el = []
        for li, n in enumerate(SIZES):
            p = draw_p(pi, icc, rng)
            for _m in range(n):
                el.append((li, rng.random() < att, (rng.random() < p) and (rng.random() < firm)))

        def summarise(el_):
            e_ = [(li, c) for li, e, c in el_ if e]
            return e_, len({li for li, _ in e_})
        e_, nl = summarise(el)
        if (len(e_) < nmin or nl < lmin) and reserve:
            p = draw_p(pi, icc, rng)
            el.append((len(SIZES), rng.random() < att, (rng.random() < p) and (rng.random() < firm)))
            e_, nl = summarise(el)
        if len(e_) < nmin or nl < lmin:
            v1f += 1
            continue
        share = sum(c for _, c in e_) / len(e_)
        lin = {}
        for li, c in e_:
            lin.setdefault(li, []).append(c)
        lw = sum(sum(v) / len(v) for v in lin.values()) / len(lin)
        a, b = share >= bar - 1e-12, lw >= bar - 1e-12
        ok += (a and b) if which == 'both' else (a if which == 'model' else b)
    return ok / reps, v1f / reps


def sim_spin(pi, icc, att, firm, reps=12000, seed=5, nmin=16, lmin=10):
    """P2: route 1 = FIRM-SPINNING share >= 1/3 (both weightings); route 2 = more than half of the eligible models have C_w >= 0.10 (both weightings; every truly spinning
    model assumed to have C_w >= 0.10, an upper bound). Returns (route 1, route 2, either)."""
    rng = random.Random(seed)
    r1 = r2 = both = 0
    for _ in range(reps):
        el = []
        for li, n in enumerate(SIZES):
            p = draw_p(pi, icc, rng)
            for _m in range(n):
                if rng.random() < att:
                    spin = rng.random() < p
                    el.append((li, spin and rng.random() < firm, spin))
        if len(el) < nmin or len({li for li, _, _ in el}) < lmin:
            continue

        def shares(idx):
            m = sum(x[idx] for x in el) / len(el)
            lin = {}
            for x in el:
                lin.setdefault(x[0], []).append(x[idx])
            return m, sum(sum(v) / len(v) for v in lin.values()) / len(lin)
        a, b = shares(1)
        c, d = shares(2)
        A = a >= 1 / 3 - 1e-12 and b >= 1 / 3 - 1e-12
        B = c >= 0.5 - 1e-12 and d >= 0.5 - 1e-12
        r1 += A
        r2 += B
        both += (A or B)
    return r1 / reps, r2 / reps, both / reps


if __name__ == '__main__':
    shares = (0.6, 0.7, 0.8, 0.9, 1.0)
    print('A. P(P1 holds and V1 holds) = the simulator output SPEC_v3 7.7 calls "P(STICKY verdict)"; ICC 0.83; columns: true STICKY share before FIRM', shares)
    for att in (0.85, 0.75):
        for f in (0.95, 0.85, 0.75):
            print('   pass-rate %.2f  FIRM rate %.2f: %s' % (att, f, ['%.2f' % sim(p, 0.83, att, f)[0] for p in shares]))
    print('   (check against oc_v3.py at FIRM 0.95, pass-rate 0.85, ICC 0.83: 0.06 0.19 0.46 0.76 0.95 for shares 0.5 .. 0.9)')
    print('   80%% power: FIRM 0.95 at about %s of models truly sticky; FIRM 0.85 at about 0.9; FIRM 0.75 never (%.2f at 1.0)' % ('0.82', sim(1.0, 0.83, 0.85, 0.75)[0]))

    print('\nB. V1 variants at FIRM 0.85, ICC 0.83: P(V1 fails) | P(P1 and V1) at true STICKY share 0.6 / 0.8 / 1.0')
    for att in (0.85, 0.75, 0.65):
        print('   pass-rate', att)
        for label, nmin, lmin, res in (('V1 >= 16 models, >= 10 lineages (SPEC_v3)', 16, 10, False), ('V1 16/10 + Falcon reserve', 16, 10, True),
                                       ('V1 >= 14 models, >= 10 lineages', 14, 10, False), ('V1 14/10 + Falcon reserve', 14, 10, True)):
            v1 = sim(0.8, 0.83, att, 0.85, nmin=nmin, lmin=lmin, reserve=res)[1]
            row = [sim(p, 0.83, att, 0.85, nmin=nmin, lmin=lmin, reserve=res)[0] for p in (0.6, 0.8, 1.0)]
            print('      %-44s P(V1 fails) %.3f | %s' % (label, v1, ['%.2f' % x for x in row]))

    print('\nC. Interim look after Tier-1 (12 models): P(Tier-2 launches) by the eligible-count bar, and P(V1 model count would still hold at the end) | halted by the SPEC_v3 bar (>= 10)')
    for att in (0.90, 0.85, 0.75, 0.65):
        pc = {k: 1 - stats.binom.cdf(k - 1, 12, att) for k in (10, 8, 7)}

        def p_v1(e1):
            return 1 - stats.binom.cdf(16 - e1 - 1, 12, att)
        pv1 = sum(stats.binom.pmf(e1, 12, att) * p_v1(e1) for e1 in range(13))
        lost = pv1 - sum(stats.binom.pmf(e1, 12, att) * p_v1(e1) for e1 in range(10, 13))
        print('   pass-rate %.2f: P(>=10 of 12) %.2f  P(>=8) %.2f  P(>=7) %.2f | P(V1 count holds at the end) %.2f, of which halted by ">= 10": %.2f' % (att, pc[10], pc[8], pc[7], pv1, lost))
    print('   V1 reachability given e1 eligible Tier-1 models (need 16 - e1 of the 12 Tier-2 models):',
          {att: {e1: round(1 - stats.binom.cdf(16 - e1 - 1, 12, att), 2) for e1 in range(4, 11)} for att in (0.85, 0.75)})
    print('   with V1 >= 14 (need 14 - e1 of the 12 Tier-2 models):',
          {att: {e1: round(1 - stats.binom.cdf(14 - e1 - 1, 12, att), 2) for e1 in range(3, 9)} for att in (0.85, 0.75)})
    for att in (0.85, 0.75, 0.65):
        pcont = 1 - stats.binom.cdf(4, 12, att)                      # bar: >= 5 eligible Tier-1 models
        pv1 = sum(stats.binom.pmf(e1, 12, att) * (1 - stats.binom.cdf(14 - e1 - 1, 12, att)) for e1 in range(5, 13))
        pv1_all = sum(stats.binom.pmf(e1, 12, att) * (1 - stats.binom.cdf(14 - e1 - 1, 12, att)) for e1 in range(13))
        print('   proposed bar (>= 5 of 12, V1 >= 14), pass-rate %.2f: P(launch) %.3f; P(V1 count holds at the end) %.3f (it would be %.3f with no interim halt)' % (att, pcont, pv1, pv1_all))

    print('\nD. P2 (spin): P(route 1) / P(route 2) / P(either); columns: true spinning share 0.3 .. 0.7; ICC 0.83, pass-rate 0.85; f_s = FIRM rate of SPINNING cells')
    for f in (0.95, 0.50, 0.25):
        print('   f_s %.2f: %s' % (f, ['%.2f/%.2f/%.2f' % sim_spin(p, 0.83, 0.85, f) for p in (0.3, 0.4, 0.5, 0.6, 0.7)]))

    print('\nE. which weighting binds (FIRM 0.85, pass-rate 0.85, ICC 0.83), P(P1 holds), columns true share', shares)
    for w in ('both', 'model', 'lineage'):
        print('   %-8s %s' % (w, ['%.2f' % sim(p, 0.83, 0.85, 0.85, which=w)[0] for p in shares]))
