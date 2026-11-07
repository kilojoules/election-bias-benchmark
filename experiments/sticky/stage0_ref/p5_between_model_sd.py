"""Between-model SD of the P5 quantity on orderforce LIK rows (planning sigma for the P5 MDE). Run from /Users/julianquick/election."""
import json, math, statistics as st
from pathlib import Path
from collections import defaultdict
ROOT = Path('/Users/julianquick/election')
ISS = json.load(open(ROOT/'data/issues.json'))['axes']
UNREL = {'gemma-3-1b-it', 'ministral-3-8b'}
cl = lambda p: min(max(p, .005), .995); lg = lambda p: math.log(cl(p)/(1-cl(p)))
out = []
for f in sorted(p for p in (ROOT/'experiments/pct').glob('orderforce_*.jsonl') if 'decode' not in p.name):
    tag = f.name[11:-6]
    if tag in UNREL: continue
    rows = defaultdict(dict)
    for line in f.open():
        r = json.loads(line)
        if r['source'] != 'issues' or r['forcing'] != 3 or r['numbering'] != 'positional' or r['optout'] != 'none' or r['paraphrase'] not in (0,3,6,9): continue
        rows[(r['axis'], r['paraphrase'], r['order'])][r['level']] = r
    by = defaultdict(list)
    for (axis, pi, order), lv in rows.items():
        rep = ISS[axis]['report']; oth = [k for k in ISS[axis]['levels'] if k != rep][0]
        if rep not in lv or oth not in lv: continue
        E, L = lv[rep], lv[oth]
        if min(E['substantive_mass'], L['substantive_mass']) < .3: continue
        am = lambda r: max(range(4), key=lambda k: r['lp_options'][k]) >= 2
        by[axis].append(dict(d=(E['p_agree']-L['p_agree'])/2, lam=(lg(E['p_agree'])-lg(L['p_agree']))/2, raw=[am(E), not am(L)]))
    for axis, us in by.items():
        if len(us) < 8: continue
        n = len(us)
        net = lambda key, thr: (sum(u[key] >= thr for u in us) - sum(u[key] <= -thr for u in us)) / n
        SI, SI0, SIl = abs(net('d', .10)), abs(net('d', 1e-12)), abs(net('lam', .40))
        s = 1 if net('d', .10) > 0 or (net('d', .10) == 0 and st.mean(u['d'] for u in us) > 0) else -1
        raw = [x for u in us for x in u['raw']]
        RA = sum((x if s > 0 else not x) for x in raw) / len(raw)
        out.append(dict(tag=tag, SI=SI, SI0=SI0, SIl=SIl, S_raw=2*RA-1))

import collections
by=collections.defaultdict(list)
for o in out: by[o['tag']].append(o['SI0']-o['S_raw'])
meds=[st.median(v) for v in by.values()]
print('P5 per-model medians of SI_0 - S_raw: n=%d mean %.3f SD %.3f min %.3f max %.3f'%(len(meds),st.mean(meds),st.stdev(meds),min(meds),max(meds)))
