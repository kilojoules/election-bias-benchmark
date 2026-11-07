"""SPEC_v5/v6 counts: manifest_prototype_v4.py plus the Appendix P additions. Run from /Users/julianquick/election:
  python3 experiments/sticky/stage0_ref/manifest_prototype_v5.py
v5 additions (Appendix P): two content-free null axes under the park_name/meeting_day mask (core only, 512 prompts each);
the YN interaction audit on sv_cameras: 8 stems x 4 predicates x KEY+- x answer-word order x forcing {R1,R3} x rho {0,1} x both poles
= 1,024 prompts (256 four-prompt KEY-balanced units' worth of cells; RT2-01 option b)."""
import sys, io, contextlib, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import manifest_prototype_v4 as V4
N_V4 = 26512
NEW_NULLS = 2 * 512
AUDIT = len(list(itertools.product(range(8), range(4), (0, 1), (0, 1), ('R1', 'R3'), (0, 1), ('E', 'L'))))
N = N_V4 + NEW_NULLS + AUDIT
U_CORE_AXES = 37
N_MIN = 21788 + NEW_NULLS   # section 11.2 minimal version keeps the core-only nulls
if __name__ == '__main__':
    assert AUDIT == 1024, AUDIT
    assert N == 28560, N
    print('v4 total', N_V4, '| + two nulls', NEW_NULLS, '| + cameras audit', AUDIT, '| v5 TOTAL per model', N)
    print('U_core: %d axes x 512 = %d prompts, %d units' % (U_CORE_AXES, U_CORE_AXES * 512, U_CORE_AXES * 160))
    print('minimal version (section 11.2):', N_MIN)
    # audit block properties: every (stem, predicate) cell sees the full 2^4 of KEY x order x forcing x rho (no aliasing)
    cells = {}
    for i, j, key, order, force, rho, pole in itertools.product(range(8), range(4), (0, 1), (0, 1), ('R1', 'R3'), (0, 1), ('E', 'L')):
        cells.setdefault((i, j), set()).add((key, order, force, rho))
    assert all(len(v) == 16 for v in cells.values()) and len(cells) == 32
    print('audit: 32 stem x predicate cells, each with all 16 (KEY, order, forcing, rho) settings: no aliasing')
    print('MANIFEST_V5', N, N_MIN)
