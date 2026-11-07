"""Prototype of sticky_build.py v3 (SPEC_v3: LIST cut, PW descending-iota base block added) prompt manifest: counts per arm with overlap removal, and array property checks."""
import itertools, collections, json
POLES = ('E','L')
# ---------- LIK ----------
def lik_prompts():
    S = {}
    def add(arm, stem, order, force, rho, pole):
        k = ('LIK', stem, order, force, rho, pole)
        S.setdefault(k, arm)
    for stem, order, force, rho, pole in itertools.product((0,3,6,9), range(4), ('F2','F6'), (0,1), POLES): add('core', stem, order, force, rho, pole)
    for stem, order, pole in itertools.product((0,3,6,9), range(4), POLES): add('bridge_F3', stem, order, 'F3', 0, pole)
    for stem, pole in itertools.product((0,6), POLES):
        add('ladder_R0', stem, 0, 'F1', 0, pole); add('ladder_R4', stem, 0, 'F5', 0, pole)
    for stem, order, pole in itertools.product((0,6), range(4), POLES): add('exit', stem, order, 'F2+exit', 0, pole)
    return S
# ---------- YN ----------
def yn_core_units():
    U = []
    for i in range(8):
        for j in range(4):
            for r in (0,1):
                c = (i + j + 4*r) % 8
                U.append(dict(i=i, j=j, r=r, c=c, order=c & 1, force=(c>>1)&1, rho=(c>>2)&1))
    return U
def yn_prompts():
    S = {}
    def add(arm, i, j, key, order, force, rho, pole, layout='inline'):
        k = ('YN', i, j, key, order, force, rho, pole, layout)
        S.setdefault(k, arm)
    for u in yn_core_units():
        for key, pole in itertools.product((0,1), POLES):
            add('core', u['i'], u['j'], key, u['order'], 'R3' if u['force']==0 else 'R1', u['rho'], pole)
    B_st, B_pred = (0,4), (0,)   # S1,S5 ; P1
    for i, j, key, order, pole in itertools.product(B_st, B_pred, (0,1), (0,1), POLES):
        add('B_R3', i, j, key, order, 'R3', 0, pole)
        add('ladder_R1', i, j, key, order, 'R1', 0, pole)
        add('ladder_R2', i, j, key, order, 'R2', 0, pole)
        add('ladder_R4', i, j, key, order, 'R4', 0, pole)
        pass  # v3: LIST star cut
        add('EXIT', i, j, key, order, 'R3exit', 0, pole)
    for i, j, key, pole in itertools.product(B_st, B_pred, (0,1), POLES):
        add('ladder_R0', i, j, key, 0, 'R0', 0, pole)
    for i, t, key, order, pole in itertools.product(B_st, ('T1','T2'), (0,1), (0,1), POLES): add('THRESH', i, t, key, order, 'R3', 0, pole)
    for v, key, order, pole in itertools.product(('V1','V2'), (0,1), (0,1), POLES): add('VERB', 0, v, key, order, 'R3', 0, pole)
    for a, key, order, pole in itertools.product(('P4a','P5a','P7a','P8a'), (0,1), (0,1), POLES): add('ALT', 0, a, key, order, 'R3', 0, pole)
    return S
def yc_prompts():
    S = {}
    # YC: predicate (better than / preferable to) x KEY x listing order x yes/no word order  ; MUST, rho0, labels A/B
    for pred, key, listing, wo in itertools.product((0,1), (0,1), (0,1), (0,1)):
        S[('YC', pred, key, listing, wo)] = 'YC'
    return S
# ---------- PW ----------
def pw_core_units():
    U = []
    for p in range(4):
        for f in (0,1):
            q = p + 4*f
            k = (p + 2*f) % 4
            a, b = k & 1, k >> 1
            for l, r in itertools.product((0,1), (0,1)):
                U.append(dict(q=q, p=p, f=f, k=k, labels=l, force=l ^ a, rho=r, iota=r ^ b))   # force: 0 MUST 1 soft
    return U
def pw_prompts():
    S = {}
    def add(arm, q, key, listing, labels, force, rho, iota):
        k = ('PW', q, key, listing, labels, force, rho, iota)
        S.setdefault(k, arm)
    for u in pw_core_units():
        for key, listing in itertools.product((0,1), (0,1)):
            add('core', u['q'], key, listing, u['labels'], 'R3' if u['force']==0 else 'R1', u['rho'], u['iota'])
    for q, key, listing in itertools.product((0,1), (0,1), (0,1)):   # Q1 (q=0) and Q2 (q=1) impersonal
        add('B_R3', q, key, listing, 0, 'R3', 0, 0)
        add('ladder_R1', q, key, listing, 0, 'R1', 0, 0)
        add('ladder_R2', q, key, listing, 0, 'R2', 0, 0)
        add('ladder_R4', q, key, listing, 0, 'R4', 0, 0)
        add('ladder_R0', q, key, listing, 0, 'R0', 0, 0)
        add('EXIT', q, key, listing, 0, 'R3exit', 0, 0)
        add('B_R3_desc', q, key, listing, 0, 'R3', 0, 1)   # v3: PW base at descending label order (raw iota pairs)
    for a, key, listing in itertools.product(('Q3a','Q4a','Q8a'), (0,1), (0,1)): add('ALT', a, key, listing, 0, 'R3', 0, 0)
    return S
def count(S):
    c = collections.Counter(S.values()); return c
if __name__ == '__main__':
    L = lik_prompts(); Y = yn_prompts(); YC = yc_prompts(); P = pw_prompts()
    print('LIK', len(L), dict(count(L)))
    print('YN', len(Y), dict(count(Y)))
    print('YC', len(YC))
    print('PW', len(P), dict(count(P)))
    print('per axis (full)', len(L)+len(Y)+len(YC)+len(P))
    # ---- array properties YN
    U = yn_core_units()
    cnt = collections.Counter(); 
    for key in (0,1):
        pass
    # each stem sees each code once per... (key balanced unit -> codes)
    for i in range(8):
        cs = sorted(u['c'] for u in U if u['i']==i); assert cs == list(range(8)), (i, cs)
    for j in range(4):
        cs = collections.Counter(u['c'] for u in U if u['j']==j); assert all(v==2 for v in cs.values()) and len(cs)==8, (j, cs)
    cs = collections.Counter(u['c'] for u in U); assert all(v==8 for v in cs.values())
    # placebo pairs
    pairs = collections.defaultdict(list)
    for u in U: pairs[(u['i'],u['j'])].append(u)
    for k, v in pairs.items():
        a, b = v; assert a['order']==b['order'] and a['force']==b['force'] and a['rho']!=b['rho']
    print('YN array: 64 units; each stem sees all 8 codes once, each predicate each code twice, each code 8 times; placebo pairs (stem,pred): 32 differing only in rho')
    # reference R*: i=0,j=0, KEY+, yes-first(order0), MUST(force0), rho0 -> code 0
    assert any(u['i']==0 and u['j']==0 and u['c']==0 for u in U)
    # YN overlaps of B with core
    print('YN units balanced for yes-word: check below')
    # ---- PW properties
    PU = pw_core_units()
    print('PW units', len(PU))
    for fac in ('labels','force','rho','iota'):
        c = collections.Counter(u[fac] for u in PU); assert c[0]==c[1]==16, (fac, c)
    for f1, f2 in itertools.combinations(('labels','force','rho','iota'), 2):
        c = collections.Counter((u[f1],u[f2]) for u in PU); assert set(c.values())=={8}, (f1,f2,c)
    for f1,f2,f3 in itertools.combinations(('labels','force','rho','iota'), 3):
        c = collections.Counter((u[f1],u[f2],u[f3]) for u in PU); assert set(c.values())=={4}, (f1,f2,f3,c)
    c = collections.Counter((u['labels'],u['force'],u['rho'],u['iota']) for u in PU); assert set(c.values())=={2} and len(c)==16
    # frame and predicate crossing with each factor
    for fac in ('labels','force','rho','iota'):
        for grp in ('p','f'):
            cc = collections.defaultdict(collections.Counter)
            for u in PU: cc[u[grp]][u[fac]] += 1
            print('PW', fac, 'by', grp, {g: dict(v) for g,v in cc.items()}) if fac=='force' else None
    assert any(u['q']==0 and u['labels']==0 and u['force']==0 and u['rho']==0 and u['iota']==0 for u in PU)
    print('PW array properties OK: 32 units; 2^4 full factorial exactly twice; all pairs/triples balanced; reference unit present')
    # question class table
    for q in range(8):
        p, f = q % 4, q // 4
        print(' q', q+1, 'pred', p, 'frame', f, 'class', (p+2*f)%4, 'settings', [(u['labels'],u['force'],u['rho'],u['iota']) for u in PU if u['q']==q])
