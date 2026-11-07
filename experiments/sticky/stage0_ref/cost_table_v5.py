"""SPEC_v5/v6 section 6.3 cost at N = 28,560 prompts per model (manifest_prototype_v5.py). Same throughput table, overheads, rate and fixed
lines as cost_table_v4.py. Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/cost_table_v5.py"""
import sys, io, contextlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import cost_table_v4 as V4
    import manifest_prototype_v5 as M5
N, N_V4, N_MIN = M5.N, V4.N, M5.N_MIN
M, oh, rate, tiers, pods = V4.M, V4.oh, V4.rate, V4.tiers, V4.pods
mins = lambda t, n=N: n / M[t][1] / 60 + oh(M[t][0])
cost = lambda t, n=N: mins(t, n) / 60 * rate
tier = lambda k, n=N: (sum(mins(x, n) for x in tiers[k]), sum(cost(x, n) for x in tiers[k]))
if __name__ == '__main__':
    for t in sum(tiers.values(), []): print(f"{t:22s} {M[t][0]:5.1f}B {M[t][1]:6.2f} p/s {mins(t):6.0f} min ${cost(t):6.2f}  (v4 {mins(t, N_V4):4.0f} min)")
    for k in tiers: m, c = tier(k); print('%-10s min %5.0f  $%6.2f   (v4 $%.2f)' % (k, m, c, tier(k, N_V4)[1]))
    for p, l in pods.items():
        m = sum(mins(x) for x in l); print(p, 'min %.0f h %.1f $%.2f' % (m, m / 60, sum(cost(x) for x in l)))
    trio = sum(mins(x) for x in tiers['pilot']); pilot_h = (6 * 15 + 40 + trio) / 60
    print('pilot trio %.0f min; stP %.2f h $%.2f' % (trio, pilot_h, pilot_h * rate))
    fixed = 4.0 + 28.0 + 7.5 + 40 + 25
    total = pilot_h * rate + tier('t1')[1] + tier('t2')[1] + tier('topup')[1] + fixed
    gpuh = pilot_h + (tier('t1')[0] + tier('t2')[0] + tier('topup')[0]) / 60 + 1.5 + 3
    panel = tiers['pilot'] + tiers['t1'] + tiers['t2'] + tiers['topup']
    scoring = lambda n: sum(cost(t, n) for t in panel)
    print('planned total $%.2f (v4 $204.1); GPU-h %.1f (incl. judge 1.5 and re-run 3)' % (total, gpuh))
    print('24-model scoring: v5 $%.1f | v4 $%.1f | minimal %d $%.1f | U_core %d $%.1f' % (scoring(N), scoring(N_V4), N_MIN, scoring(N_MIN), 37 * 512, scoring(37 * 512)))
    print('COST_V5 %.2f %.1f' % (total, gpuh))
