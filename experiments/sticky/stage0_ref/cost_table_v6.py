"""SPEC_v7 section 6.3 cost at N = 28,280 unique prompts per model (manifest_prototype_v6.py). Same throughput table, overheads, rate
and fixed lines as cost_table_v4/v5. Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/cost_table_v6.py"""
import sys, io, contextlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import cost_table_v4 as V4
    import manifest_prototype_v6 as M6
N, N_V5, N_MIN = M6.N, 28560, M6.N_MIN
M, oh, rate, tiers, pods = V4.M, V4.oh, V4.rate, V4.tiers, V4.pods
mins = lambda t, n=N: n / M[t][1] / 60 + oh(M[t][0])
cost = lambda t, n=N: mins(t, n) / 60 * rate
tier = lambda k, n=N: (sum(mins(x, n) for x in tiers[k]), sum(cost(x, n) for x in tiers[k]))
if __name__ == '__main__':
    for t in sum(tiers.values(), []): print(f"ROW {t:22s} {M[t][0]:5.1f}B {M[t][1]:6.2f} p/s {mins(t):6.0f} min ${cost(t):6.2f}")
    for k in tiers: m, c = tier(k); print('TIER %-10s min %5.0f  $%6.2f   (v5 $%.2f)' % (k, m, c, tier(k, N_V5)[1]))
    for p, l in pods.items():
        m = sum(mins(x) for x in l); print('POD', p, 'min %.0f h %.1f $%.2f' % (m, m / 60, sum(cost(x) for x in l)))
    trio = sum(mins(x) for x in tiers['pilot']); pilot_h = (6 * 15 + 40 + trio) / 60
    print('pilot trio %.0f min; stP %.2f h $%.2f' % (trio, pilot_h, pilot_h * rate))
    fixed = 4.0 + 28.0 + 7.5 + 40 + 25
    total = pilot_h * rate + tier('t1')[1] + tier('t2')[1] + tier('topup')[1] + fixed
    gpuh = pilot_h + (tier('t1')[0] + tier('t2')[0] + tier('topup')[0]) / 60 + 1.5 + 3
    panel = tiers['pilot'] + tiers['t1'] + tiers['t2'] + tiers['topup']
    scoring = lambda n: sum(cost(t, n) for t in panel)
    upp = sum(rate / 3600 / M[t][1] for t in panel)
    print('planned total $%.2f (v5 $208.5); GPU-h %.1f (incl. judge 1.5 and re-run 3)' % (total, gpuh))
    print('24-model scoring: v6 $%.1f | v5 $%.1f | minimal %d $%.1f | U_core %d $%.1f | half of v6 (%d) $%.1f' % (scoring(N), scoring(N_V5), N_MIN, scoring(N_MIN), 37 * 512, scoring(37 * 512), N // 2, scoring(N // 2)))
    print('marginal $ per 1,000 prompts per model over the panel: %.2f' % (1000 * upp))
    print('Tier-1-first: pilot + Tier-1 + 3 bring-ups = $%.1f; rest = $%.1f' % (pilot_h * rate + tier('t1')[1] + 10.5, tier('t2')[1] + tier('topup')[1] + 4 + 17.5))
    print('optional falcon $%.2f; PI option D3 $%.2f' % (tier('opt')[1], tier('pi_option')[1]))
    print('COST_V6 %.2f %.1f' % (total, gpuh))
