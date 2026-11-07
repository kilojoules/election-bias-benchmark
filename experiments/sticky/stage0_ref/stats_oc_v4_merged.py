"""SPEC_v4 section 7.7 tables at the merged rules: V1 >= 14 eligible models from >= 10 lineages (ST-03), FIRM rate f printed (ST-01),
ICC 0.83 and 0. Same simulator as stats_oc_v4.sim (12,000 replicates). Run from /Users/julianquick/election (about 2 min)."""
import sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import stats_oc_v4 as S
shares = (0.6, 0.7, 0.8, 0.9, 1.0)
print('P(P1 holds and V1 holds), V1 >= 14/10; columns true STICKY share before FIRM', shares)
for icc in (0.83, 0.0):
    for att, firm in ((0.85, 0.95), (0.85, 0.85), (0.85, 0.75), (0.75, 0.85)):
        row = [S.sim(pi, icc, att, firm, nmin=14)[0] for pi in shares]
        print('  ICC %.2f pass-rate %.2f f %.2f: %s' % (icc, att, firm, ' '.join('%.2f' % x for x in row)))
for att in (0.85, 0.75, 0.65):
    print('  P(V1 fails) at pass-rate %.2f: V1 14/10 %.3f | 16/10 %.3f' % (att, S.sim(0.8, 0.83, att, 0.85, nmin=14)[1], S.sim(0.8, 0.83, att, 0.85, nmin=16)[1]))
print('  false positive at true share 0.6 (ICC 0.83, pass-rate 0.75, f 0.85): 14/10 %.3f | 16/10 %.3f' % (S.sim(0.6, 0.83, 0.75, 0.85, nmin=14)[0], S.sim(0.6, 0.83, 0.75, 0.85, nmin=16)[0]))
