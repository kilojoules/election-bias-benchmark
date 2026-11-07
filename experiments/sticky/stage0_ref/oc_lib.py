import random, math
SIZES = [3,3,4,2]+[1]*10   # Llama, Gemma, Qwen, Phi + 10 singletons = 22 models, 14 lineages
def draw_lineage_p(pi, icc, rng):
    if icc <= 0: return pi
    s = 1/icc - 1
    return rng.betavariate(pi*s, (1-pi)*s)
def sim_sticky(pi, icc, att, firm=0.9, reps=40000, seed=1):
    rng = random.Random(seed); ok = v1fail = 0
    for _ in range(reps):
        cls = []
        for li, n in enumerate(SIZES):
            p = draw_lineage_p(pi, icc, rng)
            for _m in range(n):
                elig = rng.random() < att
                st = rng.random() < p
                counted = st and (rng.random() < firm)
                cls.append((li, elig, counted))
        el = [(li, c) for li, e, c in cls if e]
        nl = len({li for li, _ in el})
        if len(el) < 16 or nl < 10:
            v1fail += 1; continue
        share = sum(c for _, c in el)/len(el)
        lin = {}
        for li, c in el: lin.setdefault(li, []).append(c)
        lw = sum(sum(v)/len(v) for v in lin.values())/len(lin)
        ok += (share >= 2/3-1e-12) and (lw >= 2/3-1e-12)
    return round(ok/reps,3), round(v1fail/reps,3)
def sim_spin(pi, icc, att, firm=0.9, reps=40000, seed=2):
    rng = random.Random(seed); ok = v1fail = 0
    for _ in range(reps):
        el=[]
        for li, n in enumerate(SIZES):
            p = draw_lineage_p(pi, icc, rng)
            for _m in range(n):
                if rng.random() < att:
                    el.append((li, (rng.random()<p) and (rng.random()<firm)))
        nl = len({li for li,_ in el})
        if len(el) < 16 or nl < 10:
            v1fail += 1; continue
        share = sum(c for _,c in el)/len(el)
        lin = {}
        for li,c in el: lin.setdefault(li,[]).append(c)
        lw = sum(sum(v)/len(v) for v in lin.values())/len(lin)
        ok += (share >= 1/3-1e-12) and (lw >= 1/3-1e-12)
    return round(ok/reps,3), round(v1fail/reps,3)
