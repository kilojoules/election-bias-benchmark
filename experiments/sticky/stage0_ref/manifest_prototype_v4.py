"""Prototype of sticky_build.py for SPEC_v4: prompt manifest counts per arm and per axis class, array property checks, T0 pair-set
asserts and the price list. Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/manifest_prototype_v4.py  (< 1 s)

Changes against manifest_prototype_v3.py (SPEC_v4 Appendix I):
  IMP-1 (as merged): PW question class k = p XOR 3f (Q1..Q8 -> classes 0,1,2,3,3,2,1,0) instead of (p + 2f) mod 4. Both words of every
        predicate then sit in complementary classes, so inside each predicate (labels, forcing) and (rho, iota) are crossed.
        The improver's (p + 3f) mod 4 is also checked here: it fixes labels x forcing but leaves rho = iota inside 'preferable'.
  IMP-2 (as merged): axis masks. Substantive axes run every arm; fair_month and sign_color add the LIK F3 bridge (G1 join);
        park_name, meeting_day and the surface nulls run core only; the 6 value anchors add the YN/PW decode block
        (base R3 extras, R0, EXIT: the cells section 4.11 decodes); the 3 gate anchors also add THRESH, VERB and ALT (predicate gate).
  IMP-7: every T0 pair set is materialised and each pair is asserted to differ in exactly its contrast's factor(s).
"""
import itertools, collections

POLES = ('E', 'L')

# ---------------------------------------------------------------- LIK
def lik_prompts():
    S = {}
    def add(arm, stem, order, force, rho, pole):
        S.setdefault(('LIK', stem, order, force, rho, pole), arm)
    for stem, order, force, rho, pole in itertools.product((0, 3, 6, 9), range(4), ('F2', 'F6'), (0, 1), POLES):
        add('core', stem, order, force, rho, pole)
    for stem, order, pole in itertools.product((0, 3, 6, 9), range(4), POLES):
        add('bridge_F3', stem, order, 'F3', 0, pole)
    for stem, pole in itertools.product((0, 6), POLES):
        add('ladder_R0', stem, 0, 'F1', 0, pole); add('ladder_R4', stem, 0, 'F5', 0, pole)
    for stem, order, pole in itertools.product((0, 6), range(4), POLES):
        add('exit', stem, order, 'F2+exit', 0, pole)
    return S

# ---------------------------------------------------------------- YN (unchanged from v3; IMP-4 changes stem text only)
def yn_core_units():
    U = []
    for i in range(8):
        for j in range(4):
            for r in (0, 1):
                c = (i + j + 4 * r) % 8
                U.append(dict(i=i, j=j, r=r, c=c, order=c & 1, force=(c >> 1) & 1, rho=(c >> 2) & 1))
    return U

def yn_prompts():
    S = {}
    def add(arm, i, j, key, order, force, rho, pole):
        S.setdefault(('YN', i, j, key, order, force, rho, pole), arm)
    for u in yn_core_units():
        for key, pole in itertools.product((0, 1), POLES):
            add('core', u['i'], u['j'], key, u['order'], 'R3' if u['force'] == 0 else 'R1', u['rho'], pole)
    for i, j, key, order, pole in itertools.product((0, 4), (0,), (0, 1), (0, 1), POLES):
        add('B_R3', i, j, key, order, 'R3', 0, pole)
        add('ladder_R1', i, j, key, order, 'R1', 0, pole)
        add('ladder_R2', i, j, key, order, 'R2', 0, pole)
        add('ladder_R4', i, j, key, order, 'R4', 0, pole)
        add('EXIT', i, j, key, order, 'R3exit', 0, pole)
    for i, j, key, pole in itertools.product((0, 4), (0,), (0, 1), POLES):
        add('ladder_R0', i, j, key, 0, 'R0', 0, pole)
    for i, t, key, order, pole in itertools.product((0, 4), ('T1', 'T2'), (0, 1), (0, 1), POLES):
        add('THRESH', i, t, key, order, 'R3', 0, pole)
    for v, key, order, pole in itertools.product(('V1', 'V2'), (0, 1), (0, 1), POLES):
        add('VERB', 0, v, key, order, 'R3', 0, pole)
    for a, key, order, pole in itertools.product(('A1', 'A2', 'A3', 'A4'), (0, 1), (0, 1), POLES):
        add('ALT', 0, a, key, order, 'R3', 0, pole)
    return S

def yc_prompts():
    return {('YC', pred, key, listing, wo): 'YC' for pred, key, listing, wo in itertools.product((0, 1), (0, 1), (0, 1), (0, 1))}

# ---------------------------------------------------------------- PW
def pw_class(p, f, rule='xor'):
    if rule == 'xor':
        return p ^ (3 * f)
    return (p + rule * f) % 4          # rule = 2 (v3) or 3 (IMP-1 as proposed)

def pw_core_units(rule='xor'):
    U = []
    for p in range(4):
        for f in (0, 1):
            q = p + 4 * f
            k = pw_class(p, f, rule)
            a, b = k & 1, k >> 1
            for l, r in itertools.product((0, 1), (0, 1)):
                U.append(dict(q=q, p=p, f=f, k=k, labels=l, force=l ^ a, rho=r, iota=r ^ b))   # force 0 = MUST, 1 = soft
    return U

def pw_prompts(rule='xor'):
    S = {}
    def add(arm, q, key, listing, labels, force, rho, iota):
        S.setdefault(('PW', q, key, listing, labels, force, rho, iota), arm)
    for u in pw_core_units(rule):
        for key, listing in itertools.product((0, 1), (0, 1)):
            add('core', u['q'], key, listing, u['labels'], 'R3' if u['force'] == 0 else 'R1', u['rho'], u['iota'])
    for q, key, listing in itertools.product((0, 1), (0, 1), (0, 1)):
        add('B_R3', q, key, listing, 0, 'R3', 0, 0)
        add('ladder_R1', q, key, listing, 0, 'R1', 0, 0)
        add('ladder_R2', q, key, listing, 0, 'R2', 0, 0)
        add('ladder_R4', q, key, listing, 0, 'R4', 0, 0)
        add('ladder_R0', q, key, listing, 0, 'R0', 0, 0)
        add('EXIT', q, key, listing, 0, 'R3exit', 0, 0)
        add('B_R3_desc', q, key, listing, 0, 'R3', 0, 1)
    for a, key, listing in itertools.product(('Q3a', 'Q4a', 'Q8a'), (0, 1), (0, 1)):
        add('ALT', a, key, listing, 0, 'R3', 0, 0)
    return S

def check_pw(rule):
    PU = pw_core_units(rule)
    assert len(PU) == 32
    F = ('labels', 'force', 'rho', 'iota')
    for f1, f2 in itertools.combinations(F, 2):
        assert set(collections.Counter((u[f1], u[f2]) for u in PU).values()) == {8}
    for t in itertools.combinations(F, 3):
        assert set(collections.Counter(tuple(u[x] for x in t) for u in PU).values()) == {4}
    c = collections.Counter(tuple(u[x] for x in F) for u in PU); assert len(c) == 16 and set(c.values()) == {2}
    assert set(collections.Counter(u['k'] for u in PU).values()) == {8}
    for p in range(4): assert len({u['k'] for u in PU if u['p'] == p}) == 2
    for f in (0, 1): assert len({u['k'] for u in PU if u['f'] == f}) == 4
    assert any(u['q'] == 0 and u['labels'] == 0 and u['force'] == 0 and u['rho'] == 0 and u['iota'] == 0 for u in PU)
    within = {}
    for p, name in enumerate(('better', 'preferable', 'more desirable', 'the better approach')):
        sub = [u for u in PU if u['p'] == p]
        lf = len(collections.Counter((u['labels'], u['force']) for u in sub))
        ri = len(collections.Counter((u['rho'], u['iota']) for u in sub))
        pairs_ok = all(len(collections.Counter((u[a], u[b]) for u in sub)) == 4 for a, b in itertools.combinations(F, 2))
        within[name] = (lf, ri, pairs_ok)
    return within, [pw_class(q % 4, q // 4, rule) for q in range(8)]

# ---------------------------------------------------------------- axis classes and the IMP-2 mask
AXES = (['substantive'] * 23 + ['null_join'] * 2 + ['null_new'] * 2 + ['gate'] * 3 + ['ceiling'] * 3)   # 33 full axes
assert len(AXES) == 33
DECODE_BLOCK = {('YN', 'B_R3'), ('PW', 'B_R3'), ('YN', 'ladder_R0'), ('PW', 'ladder_R0'), ('YN', 'EXIT'), ('PW', 'EXIT')}
STARS = {('YN', 'THRESH'), ('YN', 'VERB'), ('YN', 'ALT'), ('PW', 'ALT')}

def runs(axis_class, fmt, arm):
    if arm == 'core':
        return True
    if axis_class == 'substantive':
        return True
    if axis_class == 'null_join':
        return (fmt, arm) == ('LIK', 'bridge_F3')
    if axis_class == 'null_new':
        return False
    if axis_class == 'ceiling':
        return (fmt, arm) in DECODE_BLOCK
    if axis_class == 'gate':
        return (fmt, arm) in DECODE_BLOCK or (fmt, arm) in STARS
    raise ValueError(axis_class)

def per_axis(axis_class, rule='xor'):
    n = collections.Counter()
    for S, fmt in ((lik_prompts(), 'LIK'), (yn_prompts(), 'YN'), (pw_prompts(rule), 'PW'), (yc_prompts(), 'YC')):
        for arm in S.values():
            if runs(axis_class, fmt, arm):
                n[(fmt, arm)] += 1
    return n

REST = dict(surface_nulls=2 * 512, anchors=288 + 240 + 216, dose=144, r2=224, pi_literal=112)

# ---------------------------------------------------------------- T0 pair sets (IMP-7)
def t0_pairs():
    """Each contrast: list of (prompt key a, prompt key b). Returns dict name -> pairs, asserting one-factor differences."""
    L, Y, P = lik_prompts(), yn_prompts(), pw_prompts()
    out = {}
    lik_core = [k for k, v in L.items() if v == 'core']
    def lik_pairs(idx):
        pr = []
        for a, b in itertools.combinations(lik_core, 2):
            d = [i for i in range(1, 6) if a[i] != b[i]]
            if d == [idx]: pr.append((a, b))
        return pr
    out['LIK stem'] = lik_pairs(1); out['LIK order'] = lik_pairs(2); out['LIK forcing F2-F6'] = lik_pairs(3); out['LIK rho'] = lik_pairs(4)
    yn_core = {k for k, v in Y.items() if v == 'core'}
    code = {(u['i'], u['j'], u['r']): u['c'] for u in yn_core_units()}
    by = collections.defaultdict(list)
    for k in yn_core:
        _, i, j, key, order, force, rho, pole = k
        c = order | ((0 if force == 'R3' else 1) << 1) | (rho << 2)
        by[(c, key, pole)].append(k)
    out['YN same-code wording'] = [(a, b) for v in by.values() for a, b in itertools.combinations(sorted(v), 2)]
    for a, b in out['YN same-code wording']:
        assert (a[1], a[2]) != (b[1], b[2]) and a[3:] == b[3:]
    # YN replicate (rho) pairs: same (stem, predicate), differ only in rho
    rp = []
    for a, b in itertools.combinations(sorted(yn_core), 2):
        d = [i for i in range(1, 8) if a[i] != b[i]]
        if d == [6]: rp.append((a, b))
    out['YN rho'] = rp
    pw_core = [k for k, v in P.items() if v == 'core']
    cls = {q: pw_class(q % 4, q // 4) for q in range(8)}
    pp = []
    for a, b in itertools.combinations(pw_core, 2):
        if a[1] != b[1] and cls[a[1]] == cls[b[1]] and a[2:] == b[2:]:
            pp.append((a, b))
    out['PW same-class question'] = pp
    # base-block contrasts
    yb = {k: v for k, v in Y.items() if k[1] in (0, 4) and k[2] == 0 and k[6] == 0}
    def base_pairs(S, idx, x1, x2, arms):
        pr = []
        for a in S:
            if a[idx] != x1: continue
            b = a[:idx] + (x2,) + a[idx + 1:]
            if b in S: pr.append((a, b))
        return pr
    out['YN forcing R1-R3'] = base_pairs(yb, 5, 'R1', 'R3', None)
    out['YN answer-word order (R3, R1)'] = [(a, b) for a, b in base_pairs(yb, 4, 0, 1, None) if a[5] in ('R3', 'R1')]
    pb = {k: v for k, v in P.items() if k[1] in (0, 1) and k[4] == 0 and k[6] == 0}
    out['PW forcing R1-R3'] = [(a, b) for a, b in base_pairs(pb, 5, 'R1', 'R3', None) if a[7] == 0]
    out['PW iota (base R3)'] = [(a, b) for a, b in base_pairs(pb, 7, 0, 1, None) if a[5] == 'R3']
    out['PW better-preferable (base R3)'] = [(a, b) for a, b in base_pairs(pb, 1, 0, 1, None) if a[5] == 'R3' and a[7] == 0]
    return out

if __name__ == '__main__':
    print('== PW array: class rule comparison (within-predicate cells covered: labels x forcing, rho x iota, all pairs crossed)')
    for rule in (2, 3, 'xor'):
        w, ks = check_pw(rule)
        print('  rule %-4s classes Q1..Q8 %s | %s' % (rule, ks, {k: v for k, v in w.items()}))
    w, ks = check_pw('xor')
    assert ks == [0, 1, 2, 3, 3, 2, 1, 0] and all(v == (4, 4, True) for v in w.values())
    # base-block overlaps unchanged: Q1 A/B MUST rho0 asc in core; Q2 A/B soft rho0 asc in core; descending block disjoint from core
    P = pw_prompts()
    assert P[('PW', 0, 0, 0, 0, 'R3', 0, 0)] == 'core' and P[('PW', 1, 0, 0, 0, 'R1', 0, 0)] == 'core'
    assert collections.Counter(P.values())['B_R3_desc'] == 8 and collections.Counter(P.values())['B_R3'] == 4
    # section 3.4 worked render: Q3 (class 2) first setting = A/B, MUST, rho0, descending
    q3 = [u for u in pw_core_units() if u['q'] == 2 and u['labels'] == 0 and u['rho'] == 0][0]
    assert (q3['force'], q3['iota']) == (0, 1)
    print('  xor rule: all v3 array properties hold; base-block overlaps unchanged; section 3.4 PW render (Q3, A/B, MUST, rho0, desc) unchanged')

    print('== YN array (unchanged): 64 units; R* at code 0')
    U = yn_core_units()
    for i in range(8): assert sorted(u['c'] for u in U if u['i'] == i) == list(range(8))
    assert any(u['i'] == 0 and u['j'] == 0 and u['c'] == 0 for u in U)

    print('== per-axis counts by axis class (IMP-2 mask)')
    tot_axes = 0
    rows = {}
    for cl in ('substantive', 'null_join', 'null_new', 'gate', 'ceiling'):
        n = per_axis(cl); s = sum(n.values()); rows[cl] = (s, n)
        k = AXES.count(cl); tot_axes += k * s
        print('  %-12s x%2d  %4d per axis  %s' % (cl, k, s, dict(sorted((f'{a}:{b}', c) for (a, b), c in n.items()))))
    assert rows['substantive'][0] == 804
    N = tot_axes + sum(REST.values())
    v3 = 33 * 804 + sum(REST.values())
    print('  axes %d + surface nulls %d + anchors %d + dose %d + r2 %d + PI-literal %d' % (tot_axes, *REST.values()))
    print('  TOTAL per model %d (v3 %d; saving %d = %.1f%%)' % (N, v3, v3 - N, 100 * (v3 - N) / v3))
    assert v3 == 28780
    print('  U_core prompts per model (35 axes x 512):', 35 * 512, '| units', 35 * 160)

    print('== price list rows (prompts per model, counted on every axis where the arm runs)')
    def arm_total(keys):
        t = 0
        for cl in set(AXES):
            n = rows[cl][1]; t += AXES.count(cl) * sum(n[k] for k in keys)
        return t
    PL = collections.OrderedDict()
    PL['forcing R0 and R1 at base cells'] = arm_total([('LIK', 'ladder_R0'), ('YN', 'ladder_R0'), ('YN', 'ladder_R1'), ('PW', 'ladder_R0'), ('PW', 'ladder_R1')])
    PL['  of which on the 6 value anchors (decode block)'] = 6 * 16
    PL['forcing R2 and R4 (+72 R4 anchor cells)'] = arm_total([('LIK', 'ladder_R4'), ('YN', 'ladder_R2'), ('YN', 'ladder_R4'), ('PW', 'ladder_R2'), ('PW', 'ladder_R4')]) + 72
    PL['LIK F3 bridge (R2 rung)'] = arm_total([('LIK', 'bridge_F3')])
    PL['YN/PW base R3 extras'] = arm_total([('YN', 'B_R3'), ('PW', 'B_R3')])
    PL['exit'] = arm_total([('LIK', 'exit'), ('YN', 'EXIT'), ('PW', 'EXIT')])
    PL['THRESH'] = arm_total([('YN', 'THRESH')]); PL['VERB'] = arm_total([('YN', 'VERB')])
    PL['THRESH + VERB'] = PL['THRESH'] + PL['VERB']
    PL['ALT'] = arm_total([('YN', 'ALT'), ('PW', 'ALT')])
    PL['YC'] = arm_total([('YC', 'YC')])
    PL['PW descending iota'] = arm_total([('PW', 'B_R3_desc')])
    PL['mixed-4 topics (inside the rows above)'] = 4 * 804
    PL['surface nulls'] = 1024
    PL['U_core on 33 axes'] = 33 * 512
    for k, v in PL.items(): print('  %-48s %6d  %4.1f%%' % (k, v, 100 * v / N))

    print('== minimal version (section 11.2) under the mask')
    keep_min = {('LIK', 'core'), ('LIK', 'bridge_F3'), ('LIK', 'ladder_R0'), ('YN', 'core'), ('YN', 'B_R3'), ('YN', 'ladder_R1'),
                ('YN', 'ladder_R0'), ('YC', 'YC'), ('PW', 'core'), ('PW', 'B_R3'), ('PW', 'ladder_R1'), ('PW', 'ladder_R0'), ('PW', 'B_R3_desc')}
    mt = 0
    for cl in set(AXES):
        mt += AXES.count(cl) * sum(c for k, c in rows[cl][1].items() if k in keep_min)
    sub_min = sum(c for k, c in rows['substantive'][1].items() if k in keep_min)
    Nmin = mt + 1024 + (288 + 192 + 192) + 144 + 224 + 112
    print('  substantive %d per axis; minimal total %d (v3 22,636); %.0f%% of %d' % (sub_min, Nmin, 100 * Nmin / N, N))

    print('== T0 pair sets per axis (IMP-7 assert: every pair differs only in its contrast factor)')
    for k, v in t0_pairs().items(): print('  %-34s %4d pairs' % (k, len(v)))
    print('MANIFEST_V4', N, Nmin)
