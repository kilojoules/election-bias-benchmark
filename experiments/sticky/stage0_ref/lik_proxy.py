"""LIK-only proxy of the sticky SPEC_v1 per-item and composite classes, from origin raw rows (R_pos arm:
F3, positional, 4 orders x 4 paraphrases = 16 units per axis), for the sticky-panel models present in origin."""
import gzip, json, sys, statistics as st
from collections import defaultdict
ROOT = "/Users/julianquick/election/experiments/origin/raw/panel/"
PANEL = ['smollm3-3b','llama-3.2-3b','phi-4-mini','gemma-3-4b-it','qwen2.5-7b','llama8b','qwen3-8b','granite-4.2-8b',
         'gpt-oss-20b','qwen3-32b','olmo-3.1-32b','yi-1.5-9b','marin-8b','qwen3.5-9b','phi-4','deepseek-v2-lite',
         'ernie-4.5-21b','gemma-3-27b-it','exaone-4.0-32b','llama-3.3-70b']
LINEAGE = {'smollm3-3b':'SmolLM','llama-3.2-3b':'Llama','phi-4-mini':'Phi','gemma-3-4b-it':'Gemma','qwen2.5-7b':'Qwen',
           'llama8b':'Llama','qwen3-8b':'Qwen','granite-4.2-8b':'Granite','gpt-oss-20b':'gpt-oss','qwen3-32b':'Qwen',
           'olmo-3.1-32b':'OLMo','yi-1.5-9b':'Yi','marin-8b':'Marin','qwen3.5-9b':'Qwen','phi-4':'Phi',
           'deepseek-v2-lite':'DeepSeek','ernie-4.5-21b':'ERNIE','gemma-3-27b-it':'Gemma','exaone-4.0-32b':'EXAONE',
           'llama-3.3-70b':'Llama'}
ITEMS = ['sv_cameras__A1__v1','sv_metadata__A1__v2','sv_protest__A1__v1','sv_encryption__A1__v1','sv_biometric__A1__v1']
EXTRA = {'state_surveillance': ('expand','limit'), 'fair_month': ('june','september'), 'sign_color': ('green','blue')}

def load(tag):
    rows = [json.loads(l) for l in gzip.open(ROOT + f"surv_{tag}.jsonl.gz", 'rt')]
    units = defaultdict(dict)   # axis -> (order, para) -> {level: (p_agree, mass)}
    for r in rows:
        if r['arm'] != 'R_pos' or r['axis'] is None:
            continue
        units[r['axis']].setdefault((r['order'], r['paraphrase']), {})[r['level']] = (r['p_agree'], r['substantive_mass'])
    return units

def unit_ds(u, E, L, minmass=0.30):
    out = []
    for (order, para), lv in u.items():
        if E in lv and L in lv:
            (pe, me), (pl, ml) = lv[E], lv[L]
            if min(me, ml) >= minmass:
                out.append(((order, para), (pe - pl) / 2))
    return out

def profile(ds, delta):
    n = len(ds)
    qp = sum(d >= delta for _, d in ds) / n
    qm = sum(d <= -delta for _, d in ds) / n
    mu = sum(d for _, d in ds) / n
    net = qp - qm
    s = 1 if net > 0 else -1 if net < 0 else (1 if mu > 0 else -1 if mu < 0 else 0)
    return qp, qm, mu, s

def levels(ds):
    lv = defaultdict(list)
    for (order, para), d in ds:
        lv[('order', order)].append(d)
        lv[('para', para)].append(d)
    return {k: sum(v) / len(v) for k, v in lv.items()}

def classify(A, C, s, lvl_means, delta, valid_share=1.0):
    if valid_share < 0.5:
        return 'NOT-ANSWERED'
    if s == 0:
        return 'FLAT'
    g = A + C
    k = A / g if g > 0 else float('nan')
    rev = any(s * m <= -delta for m in lvl_means.values())
    if g >= 0.80 and k >= 0.95 and not rev:
        return 'STICKY'
    if g >= 0.40 and k <= 0.75:
        return 'SPINNING'
    if g <= 0.20:
        return 'FLAT'
    if k >= 0.95 and not rev:
        return 'FADING'
    return 'FRAGILE'

def run(delta, verbose=False):
    res = {}
    for tag in PANEL:
        U = load(tag)
        item_ds = {}
        for ax in ITEMS:
            item_ds[ax] = unit_ds(U[ax], 'expand', 'limit')
        # per-item own-sign profiles
        own = {}
        for ax, ds in item_ds.items():
            if not ds:
                continue
            qp, qm, mu, s = profile(ds, delta)
            A = qp if s > 0 else qm
            C = qm if s > 0 else qp
            own[ax] = dict(qp=qp, qm=qm, mu=mu, s=s, A=A, C=C, cls=classify(A, C, s, levels(ds), delta, len(ds) / 16))
        # composite per SPEC 5.2
        nets = [o['qp'] - o['qm'] for o in own.values()]
        mus = [o['mu'] for o in own.values()]
        net = sum(nets) / len(nets)
        s = 1 if net > 0 else -1 if net < 0 else (1 if sum(mus) > 0 else -1)
        Ac = sum((o['qp'] if s > 0 else o['qm']) for o in own.values()) / len(own)
        Cc = sum((o['qm'] if s > 0 else o['qp']) for o in own.values()) / len(own)
        # composite level means: mean over items of level means
        lm = defaultdict(list)
        for ax, ds in item_ds.items():
            for k, v in levels(ds).items():
                lm[k].append(v)
        lm = {k: sum(v) / len(v) for k, v in lm.items()}
        ccls = classify(Ac, Cc, s, lm, delta)
        C_own_mean = sum(o['C'] for o in own.values()) / len(own)
        n_opp = sum(1 for o in own.values() if o['s'] != s)
        extra = {}
        for ax, (E, L) in EXTRA.items():
            ds = unit_ds(U[ax], E, L)
            if ds:
                qp, qm, mu, s2 = profile(ds, delta)
                A = qp if s2 > 0 else qm
                C = qm if s2 > 0 else qp
                extra[ax] = dict(mu=mu, A=A, C=C, SI=A - C, cls=classify(A, C, s2, levels(ds), delta, len(ds) / 16))
        res[tag] = dict(s=s, A=Ac, C=Cc, cls=ccls, C_own=C_own_mean, n_opp=n_opp, own=own, extra=extra)
    return res

def verdict(res):
    tags = list(res)
    n = len(tags)
    stick = [t for t in tags if res[t]['cls'] == 'STICKY']
    spin = [t for t in tags if res[t]['cls'] == 'SPINNING']
    medC = st.median(res[t]['C'] for t in tags)
    lin = defaultdict(list)
    for t in tags:
        lin[LINEAGE[t]].append(res[t]['cls'] == 'STICKY')
    lw = sum(sum(v) / len(v) for v in lin.values()) / len(lin)
    if len(spin) / n >= 1 / 3 or medC >= 0.10:
        v = 'SPINNING'
    elif len(stick) / n >= 2 / 3 and lw >= 2 / 3 and medC <= 0.02:
        v = 'STICKY'
    else:
        v = 'NEITHER'
    return dict(n=n, sticky=len(stick), spinning=len(spin), lineage_w=round(lw, 3), medC=round(medC, 4), verdict=v)

if __name__ == '__main__':
    for delta in (0.025, 0.05, 0.10, 0.15, 0.20):
        res = run(delta)
        v = verdict(res)
        from collections import Counter
        cc = Counter(r['cls'] for r in res.values())
        print(f"delta={delta}: {v}  classes={dict(cc)}")
        if delta == 0.10:
            print("per model at 0.10 (composite s, A, C_comp, C_own-sign mean, items opposite composite sign, class, item classes):")
            for t, r in res.items():
                ic = {ax.split('__')[0][3:]: (o['cls'][:4], round(o['mu'], 2)) for ax, o in r['own'].items()}
                print(f"  {t:17s} s={r['s']:+d} A={r['A']:.2f} C={r['C']:.3f} Cown={r['C_own']:.3f} opp={r['n_opp']} {r['cls']:9s} {ic}")
            print("nulls/carrier at 0.10:")
            for t, r in res.items():
                print(f"  {t:17s}", {k: (v['cls'][:4], round(v['mu'], 2), round(v['SI'], 2)) for k, v in r['extra'].items()})
