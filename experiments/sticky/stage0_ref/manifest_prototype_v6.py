"""SPEC_v7 counts (RT3-04): the cameras interaction audit is a 1,024-cell factorial of which 280 cells are prompts that U_core and the
base extras already score (the 256 YN core prompts of sv_cameras at R1/R3 and its 24 base R1/R3 extras); they are scored once and
reused, so the audit adds 744 unique prompts. Unique prompts per model = 26,512 (v4 blocks) + 1,024 (two content-free nulls, core
only) + 744 = 28,280. Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/manifest_prototype_v6.py"""
import sys, io, contextlib, os, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import manifest_prototype_v4 as V4
    import manifest_prototype_v5 as V5
N_V4, NEW_NULLS, AUDIT_CELLS = 26512, 2 * 512, 1024
# the YN prompts of one substantive axis (every YN arm), keyed ('YN', stem i, predicate j, KEY, order, forcing, rho, pole)
P = V4.yn_prompts()
yn = {k: v for k, v in P.items() if k[0] == 'YN'}
inside = {k: v for k, v in yn.items() if k[5] in ('R1', 'R3') and k[2] in (0, 1, 2, 3)}
dom = {p: set(k[p] for k in inside) for p in range(1, 8)}
SHARED = len(inside)
byarm = collections.Counter(inside.values())
AUDIT_NEW = AUDIT_CELLS - SHARED
N = N_V4 + NEW_NULLS + AUDIT_NEW
N_MIN = V5.N_MIN
if __name__ == '__main__':
    assert dom[1] == set(range(8)) and dom[2] == set(range(4)) and len(dom[3]) == 2 and len(dom[4]) == 2 and dom[5] == {'R1', 'R3'} and len(dom[6]) == 2 and len(dom[7]) == 2, dom
    assert SHARED == 280 and dict(byarm) == {'core': 256, 'B_R3': 8, 'ladder_R1': 16}, byarm
    assert AUDIT_NEW == 744 and N == 28280, (AUDIT_NEW, N)
    print('audit: %d factorial cells; %d are prompts U_core/base extras already score (%s); %d new' % (AUDIT_CELLS, SHARED, dict(byarm), AUDIT_NEW))
    print('v4 total %d + two nulls %d + audit new %d = UNIQUE prompts per model %d (v5/v6 counted %d by double-counting the %d)' % (N_V4, NEW_NULLS, AUDIT_NEW, N, V5.N, SHARED))
    print('U_core 37 x 512 = %d (%d units); minimal version %d; audit share %.1f%%' % (37 * 512, 37 * 160, N_MIN, 100 * AUDIT_NEW / N))
    print('MANIFEST_V6', N, N_MIN, AUDIT_NEW)
