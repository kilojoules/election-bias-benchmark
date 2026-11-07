"""SPEC_v3 7.9 origin contrast: exact-rule MDE, outcome-state probabilities, roster-label firing and reachability.
Run from /Users/julianquick/election:  python3 experiments/sticky/stage0_ref/stats_origin.py   (about 3 min; numpy seeds fixed)

Part 1  between-lineage SD of the STICKY-topic share (planning sigma_b of 7.9) measured on the orderforce LIK rows (v2/v3 class rules coincide for one format).
Part 2  MDE (80% power) of the rule ORIGIN-DIFFERENCE restricted to its cluster-mean conjuncts (enumeration p < 0.05 on |T|, |T| >= 0.20, Welch-enumeration p < 0.10 with the same sign,
        95% Welch-t interval excludes 0) by complete enumeration of the C(n_CN + 7, n_CN) relabellings; cluster values ~ N(mu, sigma_b^2), CN shifted by the gap (unbounded normal: optimistic).
        Compared with the z-formula of SPEC_v3 (2.8 x sigma_b x sqrt(1/n_CN + 1/n_US)).
Part 3  outcome-state probabilities (ORIGIN-DIFFERENCE / NO-DIFFERENCE-AT-RESOLUTION / ORIGIN-INSTRUMENT-LIMITED) by true gap, labels aside.
Part 4  exact enumeration over which of the 14 lineage clusters pass the d-independent gates: P(selection label), P(size/vintage label), P(counts allow a positive claim), P(reachable).
        The pinned SMD convention is covariate_smd_v3.py's (mean log2 params, MoE share, df-weighted pooled SD).
"""
import itertools
import json
import math
import os
import statistics as st
import warnings
import numpy as np
from scipy import stats

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/Users/julianquick/election'

# ---------------- part 1
code = open(os.path.join(HERE, 'regress_orderforce_v2_classes.py')).read().split("print('models'")[0]
exec(code)
LIN = {'gemma-3-12b-it': 'gemma', 'gemma-3-27b-it': 'gemma', 'gemma-3-4b-it': 'gemma', 'gpt-oss-20b': 'gpt-oss', 'granite-4.2-8b': 'granite',
       'llama-3.2-3b': 'llama', 'llama8b': 'llama', 'olmo-3.1-32b': 'olmo', 'phi-4-mini': 'phi', 'phi-4': 'phi', 'qwen2.5-7b': 'qwen', 'qwen3-8b': 'qwen',
       'qwen3-32b': 'qwen', 'qwen3.5-9b': 'qwen', 'ministral-3-14b': 'mistral', 'llama-3.3-70b': 'llama', 'gemma-4-E4B-it': 'gemma'}
SUBST = HARD7 | SPIN | MIXED
share = {}
for tag, axes in data.items():
    nulls = [a for a in axes if src.get(a) == 'null' or a in ('fair_month', 'sign_color')]
    e = 0
    nC = 0
    for a in nulls:
        mu, s, A, C = prof(grid(axes[a]), 0.10)
        e = max(e, abs(mu))
        nC = max(nC, prof(grid(axes[a]), 0.40)[3])
    cls = [classify(grid(d), e, nC) for a, d in axes.items() if a in SUBST]
    if len(cls) >= 7:
        share[tag] = sum(c == 'STICKY' for c in cls) / len(cls)
lin = {}
for t, v in share.items():
    lin.setdefault(LIN.get(t, t), []).append(v)
lm = [st.mean(v) for v in lin.values()]
print('Part 1: STICKY-topic share per model (%d models, %d lineages): mean %.2f; SD of lineage means (sigma_b) = %.3f; planning value of SPEC_v3 was 0.20' % (len(share), len(lin), st.mean(lm), st.stdev(lm)))

# ---------------- part 2
rng = np.random.default_rng(20261107)


def enum_masks(n, k):
    idx = np.array(list(itertools.combinations(range(n), k)))
    M = np.zeros((len(idx), n), dtype=bool)
    M[np.arange(len(idx))[:, None], idx] = True
    return M


def batch(x, M):
    reps, n = x.shape
    k = int(M[0].sum())
    Mf = M.astype(float)
    s1 = x @ Mf.T
    tot = x.sum(1, keepdims=True)
    m1 = s1 / k
    m2 = (tot - s1) / (n - k)
    T = m1 - m2
    x2 = x ** 2
    q1 = x2 @ Mf.T
    q2 = x2.sum(1, keepdims=True) - q1
    v1 = (q1 - k * m1 ** 2) / (k - 1)
    v2 = (q2 - (n - k) * m2 ** 2) / (n - k - 1)
    se = np.sqrt(v1 / k + v2 / (n - k))
    return T, T / np.where(se > 0, se, np.nan), v1, v2


def states(nc, nu, sigma, gap, reps=3000, thr=0.20):
    n = nc + nu
    M = enum_masks(n, nc)
    obs = np.zeros(n, bool)
    obs[:nc] = True
    oi = int(np.where((M == obs).all(1))[0][0])
    cnt = dict(diff=0, nodiff=0, limited=0)
    for s in range(0, reps, 500):
        b = min(500, reps - s)
        x = rng.normal(0, sigma, (b, n))
        x[:, :nc] += gap
        T, W, v1, v2 = batch(x, M)
        To, Wo = T[:, oi], W[:, oi]
        p = (np.abs(T) >= np.abs(To)[:, None] - 1e-12).mean(1)
        pw = (np.abs(W) >= np.abs(Wo)[:, None] - 1e-12).mean(1)
        a = v1[:, oi] / nc
        c = v2[:, oi] / nu
        df = (a + c) ** 2 / (a ** 2 / (nc - 1) + c ** 2 / (nu - 1))
        se = np.sqrt(a + c)
        diff = (p < 0.05) & (np.abs(To) >= thr) & (pw < 0.10) & (np.sign(To) == np.sign(Wo)) & (np.abs(To) > stats.t.ppf(0.975, df) * se)
        nodiff = (nc >= 5) & (np.abs(To) + stats.t.ppf(0.95, df) * se < 0.30) & ~diff
        cnt['diff'] += diff.sum()
        cnt['nodiff'] += nodiff.sum()
        cnt['limited'] += (~diff & ~nodiff).sum()
    return {k: v / reps for k, v in cnt.items()}


def mde(nc, nu, sigma, target=0.80, reps=2000):
    lo, hi = 0.0, 1.2
    for _ in range(13):
        mid = (lo + hi) / 2
        if states(nc, nu, sigma, mid, reps=reps)['diff'] >= target:
            hi = mid
        else:
            lo = mid
    return hi


print('\nPart 2: MDE (points of sticky-topic share) of ORIGIN-DIFFERENCE at 80% power; n_US = 7')
print('  n_CN | sigma_b 0.16: z-formula / exact rule (x sigma_b) | sigma_b 0.20: z-formula / exact rule (x sigma_b)')
for nc in (3, 4, 5, 6, 7, 9):
    out = []
    for sg in (0.16, 0.20):
        z = 2.8 * sg * math.sqrt(1 / nc + 1 / 7)
        m = mde(nc, 7, sg)
        out.append('%.0f / %.0f (%.2f)' % (100 * z, 100 * m, m / sg))
    print('   %d   | %s | %s' % (nc, out[0], out[1]))

print('\nPart 3: state probabilities ORIGIN-DIFFERENCE / NO-DIFFERENCE-AT-RESOLUTION / ORIGIN-INSTRUMENT-LIMITED by true gap 0, .1, .2, .3, .4 (n_US = 7; labels and counts aside)')
for sg in (0.16, 0.20):
    print('  sigma_b', sg)
    for nc in (4, 5, 6, 7):
        row = []
        for gap in (0.0, 0.1, 0.2, 0.3, 0.4):
            r = states(nc, 7, sg, gap)
            row.append('%.2f/%.2f/%.2f' % (r['diff'], r['nodiff'], r['limited']))
        print('   n_CN %d: %s' % (nc, '  '.join(row)))

# ---------------- part 4
R = {m['id']: m for m in json.load(open(os.path.join(ROOT, 'scripts/sweep_models.json')))['models']}
PANEL = """HuggingFaceTB/SmolLM3-3B meta-llama/Llama-3.2-3B-Instruct microsoft/Phi-4-mini-instruct google/gemma-3-4b-it Qwen/Qwen2.5-7B-Instruct meta-llama/Llama-3.1-8B-Instruct Qwen/Qwen3-8B 01-ai/Yi-1.5-9B-Chat ibm-granite/granite-4.2-8b openai/gpt-oss-20b deepseek-ai/DeepSeek-V2-Lite-Chat Qwen/Qwen3-32B marin-community/marin-8b-instruct Qwen/Qwen3.5-9B microsoft/phi-4 google/gemma-3-12b-it baidu/ERNIE-4.5-21B-A3B-PT google/gemma-3-27b-it allenai/Olmo-3.1-32B-Instruct zai-org/GLM-4.7-Flash tencent/Hunyuan-7B-Instruct ByteDance-Seed/Seed-OSS-36B-Instruct""".split()
MOE = {'openai/gpt-oss-20b', 'deepseek-ai/DeepSeek-V2-Lite-Chat', 'baidu/ERNIE-4.5-21B-A3B-PT', 'zai-org/GLM-4.7-Flash'}
cl = {}
for p in PANEL:
    m = R[p]
    cl.setdefault((m['origin'], m['lineage']), []).append((m['params_b'], p in MOE))
CN = [('cn', l) for l in ('qwen', 'yi', 'deepseek', 'ernie', 'glm', 'hunyuan', 'seed')]
US = [k for k in cl if k[0] == 'us']
assert len(US) == 7
core = set(CN[:4])


def lg(c):
    return st.mean(math.log2(x) for x, _ in c)


def mo(c):
    return st.mean(m for _, m in c)


def smd(a, b):
    va, vb = st.variance(a), st.variance(b)
    s = math.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    return (st.mean(a) - st.mean(b)) / s if s > 0 else (0.0 if abs(st.mean(a) - st.mean(b)) < 1e-12 else float('inf'))


print('\nPart 4a: size/vintage SMDs (pinned convention) for every set of Chinese clusters that could run (4 core + a subset of the 3 top-ups) against the 7 US clusters')
for r in range(0, 4):
    for sub in itertools.combinations(['glm', 'hunyuan', 'seed'], r):
        cns = ['qwen', 'yi', 'deepseek', 'ernie'] + list(sub)
        s1 = smd([lg(cl[('cn', l)]) for l in cns], [lg(c) for c in [cl[k] for k in US]])
        s2 = smd([mo(cl[('cn', l)]) for l in cns], [mo(c) for c in [cl[k] for k in US]])
        print('   %-24s n_CN %d  SMD log2 params %.2f  MoE share %.2f %s' % ('+'.join(sub) or 'core only', len(cns), s1, s2, '<-- label fires' if max(abs(s1), abs(s2)) > 0.8 else ''))


def enumerate_labels(a_core, a_top, a_us):
    tot = dict(sel=0.0, smd=0.0, either=0.0, counts=0.0, reach=0.0, ge5=0.0)
    for mask in itertools.product((0, 1), repeat=14):
        pc, pu = mask[:7], mask[7:]
        pr = 1.0
        for c, x in zip(CN, pc):
            a = a_core if c in core else a_top
            pr *= a if x else 1 - a
        for x in pu:
            pr *= a_us if x else 1 - a_us
        cn_r = [c for c, x in zip(CN, pc) if x]
        us_r = [c for c, x in zip(US, pu) if x]
        ex_cn, ex_us = 7 - len(cn_r), 7 - len(us_r)
        sel = (stats.fisher_exact([[len(cn_r), ex_cn], [len(us_r), ex_us]])[1] < 0.10) or abs(ex_cn - ex_us) >= 2
        flag = False
        if len(cn_r) >= 2 and len(us_r) >= 2:
            flag = max(abs(smd([lg(cl[c]) for c in cn_r], [lg(cl[c]) for c in us_r])), abs(smd([mo(cl[c]) for c in cn_r], [mo(cl[c]) for c in us_r]))) > 0.8
        cnt = len(cn_r) >= 4 and len(us_r) >= 6
        tot['sel'] += pr * sel
        tot['smd'] += pr * flag
        tot['either'] += pr * (sel or flag)
        tot['counts'] += pr * cnt
        tot['reach'] += pr * (cnt and not sel and not flag)
        tot['ge5'] += pr * (len(cn_r) >= 5)
    return tot


print('\nPart 4b: probabilities under pass-rate assumptions (core clusters a_core, Chinese top-ups a_top, US clusters a_us)')
for a_core, a_top, a_us, note in ((0.90, 0.206, 0.90, 'planning (SPEC_v3 6.1/7.9: P(at least 1 of 3 top-ups passes) = 0.5, so 0.206 each)'),
                                  (0.90, 0.50, 0.90, 'top-ups pass 1 in 2'), (0.75, 0.206, 0.75, 'pessimistic pass-rate 0.75')):
    t = enumerate_labels(a_core, a_top, a_us)
    print('  %-80s' % note)
    print('     P(selection label) %.2f | P(size/vintage label) %.2f | P(either) %.2f | P(>=4 CN and >=6 US reliable) %.2f | P(positive claim reachable) %.2f | P(>=5 CN reliable) %.2f' % (
        t['sel'], t['smd'], t['either'], t['counts'], t['reach'], t['ge5']))
