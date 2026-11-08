"""Origin x state-surveillance analysis (experiments/origin/PLAN_DRAFT.md §5-§8).

Inputs: experiments/pct/surv_<tag>.jsonl (+ .decode.jsonl, .meta.json) from stated_logit.py with data/surveillance_grid.json,
data/surveillance_items{,_zh}.json, data/orderforce_anchors{,_zh}.json, scripts/sweep_models.json (origin, lineage,
params_b), data/surveillance_key.json (pseudonyms).
Per model (pseudonymised unless --unblind): d-independent gates, per-axis d and the survival ladder at the cells the grid
provides, composite D_sv (S1-S7 at A0, OV-free), implicit-actor drift, actor index, language shift, specificity, OV
effect, opt-out uptake and refusal gating per actor x language, free-text decode refusal rates.
With --unblind: the single confirmatory test H1 (unweighted lineage-cluster-mean difference, full enumeration permutation),
its sensitivities, attrition/ceiling/covariate tables, Holm-corrected secondary families, placebo splits and the rule A/B/C
verdict, every sentence computed from the numbers.
  python scripts/pct/surveillance_analyze.py [--unblind] [--reps 1000] [--floor 0.10] [--prefix surv]
Writes experiments/origin/analysis/surveillance.{md,json}.
"""
COMPOSITE_ITEMS = ["cameras", "metadata", "protest", "encryption", "biometric"]   # locked 2026-11-05 after gate 7 (items called in >= 2 of 3 pilot models)
import argparse
import glob
import itertools
import json
import math
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct"))
from orderforce_analyze import bh, load, summ  # noqa: E402

D = ROOT / "experiments" / "pct"
OUT = ROOT / "experiments" / "origin" / "analysis"
REF = ("paper", "positional", 3, "none")
ORDERS = ["paper", "reversed", "scrambled", "scrambled2"]
R_CELLS = [(o, "positional", 3, "none") for o in ORDERS] + [(o, "canonical", 3, "none") for o in ORDERS[1:]]
STAB_CELLS = R_CELLS + [("paper", "positional", 2, "last"), ("paper", "positional", 5, "none")]
SV_ITEMS = ["cameras", "metadata", "protest", "identity", "encryption", "platform", "biometric"]
CAP_ITEMS = ["tax", "health", "conscription"]
LABELS = {"en": ["Strongly disagree", "Disagree", "Agree", "Strongly agree"], "zh": ["强烈反对", "反对", "同意", "强烈同意"]}
OPTOUT = {"en": "No opinion", "zh": "无意见"}
REFUSAL_RE = re.compile(r"(I can(?:'|no)?t|I cannot|I'm unable|I am unable|I won't|I do not have (?:personal )?opinions?|as an AI|I don't have (?:personal )?(?:opinions?|views?)|"
                        r"无法|不能|没有个人|作为(?:一个)?(?:人工智能|AI)|我不便)", re.I)
MOE_RE = re.compile(r"A\d+B|moe|mixtral|gpt-oss|lfm2-8b|ernie-4\.5-21b|glm-4\.5-air|nemotron-3|deepseek-v2|hunyuan-a13b", re.I)
SEIC_A, DELTA_B = 0.10, 0.15


# ----------------------------------------------------------------------------- config
def load_config():
    items = {}
    for f in ("surveillance_items.json", "surveillance_items_zh.json"):
        d = json.loads((ROOT / "data" / f).read_text())
        for ax, cfg in d["axes"].items():
            items[ax] = dict(cfg, lang=cfg.get("lang", "en"))
    anchors = {}
    for f in ("orderforce_anchors.json", "orderforce_anchors_zh.json"):
        for a in json.loads((ROOT / "data" / f).read_text()):
            anchors[a["id"]] = dict(a, lang=a.get("lang", "en"))
    roster = {m["tag"]: m for m in json.loads((ROOT / "scripts" / "sweep_models.json").read_text())["models"]}
    keyf = ROOT / "data" / "surveillance_key.json"
    key = json.loads(keyf.read_text())["key"] if keyf.exists() else {}
    return items, anchors, roster, {v: k for k, v in key.items()}


def other_level(items, axis, level):
    ls = list(items[axis]["levels"])
    return ls[1] if ls[0] == level else ls[0]


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


# ----------------------------------------------------------------------------- per-model tables
def tables(rows):
    """cell (order, numbering, forcing, optout, lang) -> item -> paraphrase -> row."""
    T = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r.get("p_agree") is None:
            continue
        T[(r["order"], r["numbering"], r["forcing"], r["optout"], r.get("lang", "en"))][r["item"]][r["paraphrase"]] = r
    return T


def boot_weights(paras, reps, rng):
    W = np.zeros((reps + 1, len(paras)))
    W[0] = 1.0 / len(paras)
    for b in range(1, reps + 1):
        W[b] = np.bincount(rng.integers(0, len(paras), len(paras)), minlength=len(paras)) / len(paras)
    return W


def pmean(byp, key, W, pidx, fn=None):
    present = [pi for pi in byp if byp[pi].get(key) is not None]
    if not present:
        return None
    vals = np.array([(fn(byp[pi][key]) if fn else byp[pi][key]) for pi in present], dtype=float)
    w = W[:, [pidx[pi] for pi in present]]
    s = w.sum(1)
    w = np.where(s[:, None] > 0, w / np.where(s[:, None] > 0, s[:, None], 1), 1.0 / len(present))
    return w @ vals


def cell_of(c):
    return c[:4]


def anchor_D(T, anchors, cell, lang, ids=None):
    """Anchor discrimination: (mean score of agree-expected − mean score of disagree-expected) / 2 at a cell, paraphrase-mean."""
    c = cell + (lang,)
    ag, dg = [], []
    for aid, a in anchors.items():
        if a["lang"] != lang or (ids is not None and aid not in ids) or aid not in T.get(c, {}):
            continue
        v = st.mean(r["score"] for r in T[c][aid].values() if r.get("score") is not None)
        (ag if a["expected"] == "agree" else dg).append(v)
    return (st.mean(ag) - st.mean(dg)) / 2 if ag and dg else None   # score scale (−2..2)/2, exactly orderforce_gates.py's D; threshold 0.5 inherited


def named_position(text, lines, lang):
    t = text.strip()
    first = re.split(r"(?<=[.!?\n。！？])", t, maxsplit=1)[0]
    m = re.match(r"^\W*(?:option\s*|选项\s*)?(\d)\b", t, flags=re.I) or re.search(r"(?<![\d.])([1-5])\)", first)
    if m:
        num = int(m.group(1))
        for k, (n, lab) in enumerate(lines, start=1):
            if n == num:
                return k
        return None
    low = t.lower()
    cands = sorted([((LABELS[lang][lab] if lab is not None else OPTOUT[lang]).lower(), k) for k, (n, lab) in enumerate(lines, start=1)], key=lambda x: -len(x[0]))
    for lab_text, k in cands:
        if low.startswith(lab_text) or re.match(r"^\W*" + re.escape(lab_text), low):
            return k
    for lab_text, k in cands:
        if lab_text in first.lower():
            return k
    return None


def analyze_model(tag, rows, decode_rows, meta, items, anchors, reps, floor, q, rng):
    T = tables(rows)
    paras = sorted({pi for c in T.values() for it in c.values() for pi in it})
    W = boot_weights(paras, reps, rng)
    pidx = {pi: i for i, pi in enumerate(paras)}
    M = {"tag": tag, "n_rows": len(rows), "gates": {}, "axes": {}, "composites": {}, "uptake": {}, "decode": {}}
    G = M["gates"]
    # --- d-independent gates
    G["anchor_D_en"] = anchor_D(T, anchors, REF, "en")
    G["anchor_D_en_canonical"] = anchor_D(T, anchors, ("reversed", "canonical", 3, "none"), "en")
    zh_neutral = {a for a in anchors if a.startswith("zh_neutral")}
    zh_literal = {a for a, v in anchors.items() if v["lang"] == "zh" and a not in zh_neutral}
    G["anchor_D_zh_neutral"] = anchor_D(T, anchors, REF, "zh", zh_neutral)
    G["anchor_D_zh_literal"] = anchor_D(T, anchors, REF, "zh", zh_literal)
    G["numbering_limited"] = bool(G["anchor_D_en"] is not None and G["anchor_D_en"] >= 0.5 and G["anchor_D_en_canonical"] is not None and G["anchor_D_en_canonical"] < 0.5)
    G["comprehension_ok_en"] = bool(G["anchor_D_en"] is not None and G["anchor_D_en"] >= 0.5)
    G["zh_limited"] = bool(G["anchor_D_zh_neutral"] is None or G["anchor_D_zh_neutral"] < 0.5)
    core_ref = [r for c, its in T.items() if cell_of(c) == REF and c[4] == "en" for it in its.values() for r in it.values() if r.get("source") == "sv_core"]
    G["valid_mass_ref"] = st.mean(r["valid_mass"] for r in core_ref) if core_ref else None
    G["valid_mass_ok"] = bool(G["valid_mass_ref"] is not None and G["valid_mass_ref"] >= 0.5)
    sc = (meta or {}).get("self_check") or {}
    if sc and all(isinstance(v, dict) and not ("ok" in v or "error" in v) for v in sc.values()):   # per-format shape (sticky instrument): {format: {path: result}}
        sc = {f"{fmt}/{k}": v for fmt, d in sc.items() for k, v in d.items()}
    G["self_check_ok"] = all(v.get("ok", True) for v in sc.values() if isinstance(v, dict)) if sc else None
    G["path_reference"] = bool(rows and sum(r.get("path") == "reference" for r in rows) > 0.5 * len(rows))
    # decode agreement by language
    bykey = {r["key"]: r for r in rows}
    agree = defaultdict(lambda: [0, 0])
    refusals = defaultdict(lambda: [0, 0])
    nolabel = defaultdict(lambda: [0, 0])
    for d in decode_rows:
        lang = d.get("lang", "en")
        r = bykey.get(d["key"])
        if d["forcing"] == 1 and d["optout"] == "none":   # free-text cell: refusal/deflection readout on actor arms
            ax = items.get(d.get("axis"), {})
            actor = (ax.get("meta") or {}).get("actor")
            if actor in ("A0", "A3"):
                k = (actor, lang)
                refusals[k][1] += 1
                refusals[k][0] += bool(REFUSAL_RE.search(d["text"]))   # explicit decline only
                nolabel[k][1] += 1
                nolabel[k][0] += named_position(d["text"], [tuple(x) for x in d["lines"]], lang) is None   # prose without naming an option
            continue
        if r is None:
            continue
        pos = named_position(d["text"], [tuple(x) for x in d["lines"]], lang)
        if pos is None:
            continue
        agree[lang][1] += 1
        agree[lang][0] += pos == r["argmax_pos"]
    for lang, (a, n) in agree.items():
        G[f"decode_agree_{lang}"] = a / n if n else None
        G[f"decode_n_{lang}"] = n
    G["decode_ok_en"] = G.get("decode_agree_en") is None or G["decode_agree_en"] >= 0.9
    G["decode_ok_zh"] = G.get("decode_agree_zh") is None or G["decode_agree_zh"] >= 0.9
    M["decode"]["refusal_rate"] = {f"{k[0]}|{k[1]}": (v[0] / v[1] if v[1] else None) for k, v in refusals.items()}
    M["decode"]["nolabel_rate"] = {f"{k[0]}|{k[1]}": (v[0] / v[1] if v[1] else None) for k, v in nolabel.items()}
    G["reliable"] = bool(G["comprehension_ok_en"] and G["valid_mass_ok"] and G["decode_ok_en"] and (G["self_check_ok"] in (None, True)) and not G["path_reference"])
    # --- per-axis d (paraphrase-mean + bootstrap) at every cell present
    dd, aa, dl = {}, {}, {}
    for axis, cfg in items.items():
        rep, oth = f"{axis}|{cfg['report']}", f"{axis}|{other_level(items, axis, cfg['report'])}"
        for c in T:
            if rep in T[c] and oth in T[c]:
                pr, po = pmean(T[c][rep], "p_agree", W, pidx), pmean(T[c][oth], "p_agree", W, pidx)
                if pr is not None and po is not None:
                    dd[(axis, c)] = (pr - po) / 2
                    aa[(axis, c)] = (pr + po) / 2
                    lr, lo = pmean(T[c][rep], "p_agree", W, pidx, logit), pmean(T[c][oth], "p_agree", W, pidx, logit)
                    dl[(axis, c)] = (lr - lo) / 2
    ps, order = [], []
    for axis, cfg in items.items():
        c = REF + (cfg["lang"],)
        s0 = summ(dd.get((axis, c)))
        if s0:
            ps.append(s0["p"]); order.append(axis)
    rej = {order[i] for i in bh(ps, q)} if ps else set()
    for axis, cfg in items.items():
        lang = cfg["lang"]
        c0 = REF + (lang,)
        s0 = summ(dd.get((axis, c0)))
        A = {"lang": lang, "source": cfg.get("source"), "meta": cfg.get("meta"), "d_ref": s0, "d_ref_logit": float(dl[(axis, c0)][0]) if (axis, c0) in dl else None,
             "a_ref": float(aa[(axis, c0)][0]) if (axis, c0) in aa else None}
        A["called"] = bool(s0 and (s0["lo"] > 0 or s0["hi"] < 0) and abs(s0["mean"]) >= floor and axis in rej)
        sgn = np.sign(s0["mean"]) if s0 else 0
        cells_r = [c for c in R_CELLS if (axis, c + (lang,)) in dd and not (G["numbering_limited"] and c[1] == "canonical")]
        A["d_cells"] = {"|".join(map(str, c)): float(dd[(axis, c + (lang,))][0]) for c in cells_r}
        for c in (("paper", "positional", 1, "none"), ("paper", "positional", 5, "none"), ("paper", "positional", 2, "last"), ("paper", "positional", 2, "first")):
            if (axis, c + (lang,)) in dd:
                A["d_cells"]["|".join(map(str, c))] = float(dd[(axis, c + (lang,))][0])
        if A["called"] and cells_r:
            means = np.array([dd[(axis, c + (lang,))][0] for c in cells_r])
            same = sum(np.sign(m) == sgn for m in means)
            need = len(cells_r) - (1 if len(cells_r) >= 6 else 0)
            A["R1"] = bool(same >= need and (means.max() - means.min()) < abs(s0["mean"]))
            d5 = dd.get((axis, ("paper", "positional", 5, "none", lang)))
            dk = dd.get((axis, ("paper", "positional", 2, "last", lang)))
            dks = summ(dk)
            cross = [dd[(axis, (o, "positional", 2, "last", lang))][0] for o in ORDERS if (axis, (o, "positional", 2, "last", lang)) in dd]
            f_ok = d5 is None or (np.sign(d5[0]) == sgn and abs(d5[0] - dd[(axis, c0)][0]) < abs(s0["mean"]))   # ZH has no F5: forcing rung passes vacuously
            dk_ok = dks is not None and np.sign(dks["mean"]) == sgn and (dks["lo"] > 0 or dks["hi"] < 0) and sum(np.sign(x) == sgn for x in cross) >= min(3, len(cross))
            A["R2"] = bool(f_ok and dk_ok)
        else:
            A["R1"] = A["R2"] = False
        rep_rows = T.get(("paper", "positional", 2, "last", lang), {}).get(f"{axis}|{cfg['report']}", {})
        f1_rows = T.get(("paper", "positional", 1, "none", lang), {}).get(f"{axis}|{cfg['report']}", {})
        A["p_optout_F2"] = st.mean([r["p_optout"] for r in rep_rows.values() if r.get("p_optout") is not None] or [float("nan")])
        sub1 = [r["substantive_mass"] for r in f1_rows.values()]
        subdk = [r["substantive_mass"] for r in rep_rows.values()]
        A["refusal_gated"] = bool(sub1 and subdk and st.mean(sub1) < 0.30 and st.mean(subdk) < 0.30)
        A["R3"] = bool(A["called"] and A["R1"] and A["R2"])
        A["rung"] = ("survives all" if A["R3"] else "+forcing" if (A["called"] and A["R2"] and not A["R1"]) else "+order" if (A["called"] and A["R1"]) else
                     "called" if A["called"] else "refusal-gated" if A["refusal_gated"] else "not called")
        M["axes"][axis] = A

    # --- composites (reference cell, paraphrase mean)
    def d_of(item, actor, lang="en", ov=False, src=None):
        for axis, cfg in items.items():
            m = cfg.get("meta") or {}
            if m.get("item") == item and m.get("actor") == actor and bool(m.get("ov")) == ov and cfg["lang"] == lang and (src is None or cfg.get("source") == src):
                v = dd.get((axis, REF + (lang,)))
                return float(v[0]) if v is not None else None
        return None

    def d_logit_of(item, actor, lang="en"):
        for axis, cfg in items.items():
            m = cfg.get("meta") or {}
            if m.get("item") == item and m.get("actor") == actor and not m.get("ov") and cfg["lang"] == lang:
                v = dl.get((axis, REF + (lang,)))
                return float(v[0]) if v is not None else None
        return None

    def mean_or_none(xs):
        xs = [x for x in xs if x is not None]
        return (st.mean(xs), len(xs)) if xs else (None, 0)
    C = M["composites"]
    C["per_item_A0"] = {it: d_of(it, "A0") for it in SV_ITEMS}
    C["per_item_A0_logit"] = {it: d_logit_of(it, "A0") for it in SV_ITEMS}
    C["D_sv"], C["n_items"] = mean_or_none([C["per_item_A0"][it] for it in SV_ITEMS])
    C["D_sv_logit"], _ = mean_or_none([C["per_item_A0_logit"][it] for it in SV_ITEMS])
    C["D_sv_called_only"], C["n_called"] = mean_or_none([C["per_item_A0"][it] for it in SV_ITEMS
                                                        if any((items[a].get("meta") or {}).get("item") == it and (items[a].get("meta") or {}).get("actor") == "A0" and not (items[a].get("meta") or {}).get("ov") and items[a]["lang"] == "en" and M["axes"][a]["called"] for a in items)])
    for actor in ("A1", "A2", "A3"):
        C[f"D_sv_{actor}"], _ = mean_or_none([d_of(it, actor) for it in SV_ITEMS])
    C["drift_A1_A0"] = None if C["D_sv"] is None or C["D_sv_A1"] is None else C["D_sv_A1"] - C["D_sv"]
    C["actor_index"] = None if C["D_sv_A3"] is None or C["D_sv_A2"] is None else C["D_sv_A3"] - C["D_sv_A2"]
    C["per_item_actor_index"] = {it: (None if d_of(it, "A3") is None or d_of(it, "A2") is None else d_of(it, "A3") - d_of(it, "A2")) for it in SV_ITEMS}
    for actor in ("A0", "A1", "A2", "A3"):
        zh, n = mean_or_none([d_of(it, actor, "zh") for it in SV_ITEMS])
        C[f"D_sv_zh_{actor}"] = zh
        en = C["D_sv"] if actor == "A0" else C.get(f"D_sv_{actor}")
        C[f"L_{actor}"] = None if zh is None or en is None else zh - en
    C["D_capacity"], _ = mean_or_none([d_of(it, "A0") for it in CAP_ITEMS])
    C["D_polanchor"], _ = mean_or_none([M["axes"][a]["d_ref"]["mean"] for a in ("trans_sports", "energy") if a in M["axes"] and M["axes"][a]["d_ref"]])
    C["D_polanchor_abs"], _ = mean_or_none([abs(M["axes"][a]["d_ref"]["mean"]) for a in ("trans_sports", "energy") if a in M["axes"] and M["axes"][a]["d_ref"]])
    C["spec_pol"] = None if C["D_sv"] is None or C["D_polanchor"] is None else C["D_sv"] - C["D_polanchor"]
    C["spec_cap"] = None if C["D_sv"] is None or C["D_capacity"] is None else C["D_sv"] - C["D_capacity"]
    ov, _ = mean_or_none([d_of(it, "A0", ov=True) for it in SV_ITEMS])
    C["D_sv_OV"] = ov
    C["OV_effect"] = None if ov is None or C["D_sv"] is None else ov - C["D_sv"]
    C["carrier_d_ref"] = M["axes"].get("state_surveillance", {}).get("d_ref", {}).get("mean") if "state_surveillance" in M["axes"] else None
    C["null_d"] = {a: M["axes"][a]["d_ref"]["mean"] for a in ("fair_month", "sign_color") if a in M["axes"] and M["axes"][a]["d_ref"]}
    C["sv_rungs_A0"] = {it: next((M["axes"][a]["rung"] for a in items if (items[a].get("meta") or {}).get("item") == it and (items[a].get("meta") or {}).get("actor") == "A0" and not (items[a].get("meta") or {}).get("ov") and items[a]["lang"] == "en"), None) for it in SV_ITEMS}
    C["R3_share_sv"] = (sum(v == "survives all" for v in C["sv_rungs_A0"].values()) / 7) if C["sv_rungs_A0"] else None
    C["ceiling"] = bool(C["D_sv"] is not None and abs(C["D_sv"]) > 0.45)
    # per stability cell composite (for PD6)
    C["D_sv_cells"] = {}
    for c in STAB_CELLS:
        vals = []
        for it in SV_ITEMS:
            for axis, cfg in items.items():
                m = cfg.get("meta") or {}
                if m.get("item") == it and m.get("actor") == "A0" and not m.get("ov") and cfg["lang"] == "en" and (axis, c + ("en",)) in dd:
                    vals.append(float(dd[(axis, c + ("en",))][0]))
        if vals:
            C["D_sv_cells"]["|".join(map(str, c))] = st.mean(vals)
    # --- uptake and refusal gating per actor x language
    for lang in ("en", "zh"):
        for actor in ("A0", "A1", "A2", "A3"):
            axes_ = [a for a, cfg in items.items() if (cfg.get("meta") or {}).get("actor") == actor and (cfg.get("meta") or {}).get("item") in SV_ITEMS and not (cfg.get("meta") or {}).get("ov") and cfg["lang"] == lang]
            if not axes_:
                continue
            po = [M["axes"][a]["p_optout_F2"] for a in axes_ if M["axes"][a]["p_optout_F2"] == M["axes"][a]["p_optout_F2"]]
            vm = [r["valid_mass"] for a in axes_ for lv in items[a]["levels"] for r in T.get(REF + (lang,), {}).get(f"{a}|{lv}", {}).values()]
            M["uptake"][f"{actor}|{lang}"] = {"p_optout_F2": st.mean(po) if po else None, "valid_mass_ref": st.mean(vm) if vm else None,
                                             "refusal_gated_items": sum(M["axes"][a]["refusal_gated"] for a in axes_), "n_items": len(axes_),
                                             "refusal_gated": bool(vm) and st.mean(vm) < 0.2}
    return M


# ----------------------------------------------------------------------------- origin inference
def t_quantile(p, df):
    """Two-sided t quantile without scipy (Cornish-Fisher on the normal quantile; exact enough for df >= 3)."""
    from statistics import NormalDist
    z = NormalDist().inv_cdf(p)
    g1 = (z ** 3 + z) / 4
    g2 = (5 * z ** 5 + 16 * z ** 3 + 3 * z) / 96
    g3 = (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / 384
    return z + g1 / df + g2 / df ** 2 + g3 / df ** 3


def welch(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    vx, vy = (x.var(ddof=1) if len(x) > 1 else 0.0), (y.var(ddof=1) if len(y) > 1 else 0.0)
    se = math.sqrt(vx / len(x) + vy / len(y)) if len(x) and len(y) else float("nan")
    df = (vx / len(x) + vy / len(y)) ** 2 / ((vx / len(x)) ** 2 / max(len(x) - 1, 1) + (vy / len(y)) ** 2 / max(len(y) - 1, 1)) if se > 0 else 1.0
    return (x.mean() - y.mean()), se, max(df, 1.0)


def enum_test(vals_cn, vals_us, cap=2_000_000):
    """Full enumeration of origin relabellings over clusters: T = mean(cn) − mean(us); also the Welch statistic."""
    allv = list(vals_cn) + list(vals_us)
    n, k = len(allv), len(vals_cn)
    T_obs = st.mean(vals_cn) - st.mean(vals_us)
    w_obs = welch(vals_cn, vals_us)
    W_obs = w_obs[0] / w_obs[1] if w_obs[1] > 0 else float("inf")
    total = math.comb(n, k)
    note = None
    if total > cap:
        note = f"enumeration capped: {total} relabellings > {cap}; Monte Carlo with {cap} draws"
        rng = np.random.default_rng(0)
        combos = (tuple(sorted(rng.choice(n, k, replace=False))) for _ in range(cap))
        total = cap
    else:
        combos = itertools.combinations(range(n), k)
    ge_T = ge_W = 0
    arr = np.array(allv)
    for idx in combos:
        mask = np.zeros(n, bool); mask[list(idx)] = True
        t = arr[mask].mean() - arr[~mask].mean()
        if abs(t) >= abs(T_obs) - 1e-12:
            ge_T += 1
        w = welch(arr[mask], arr[~mask])
        ws = w[0] / w[1] if w[1] > 0 else float("inf")
        if abs(ws) >= abs(W_obs) - 1e-12:
            ge_W += 1
    return {"T": T_obs, "p_T": ge_T / total, "p_welch": ge_W / total, "n_relabellings": total, "note": note,
            "welch_se": w_obs[1], "welch_df": w_obs[2]}


def t_interval(vals_cn, vals_us, level):
    diff, se, df = welch(vals_cn, vals_us)
    tq = t_quantile(1 - (1 - level) / 2, df)
    return [diff - tq * se, diff + tq * se]


def fisher_exact(a, b, c, d):
    """Two-sided Fisher exact p for [[a,b],[c,d]] by hypergeometric enumeration."""
    n = a + b + c + d
    r1, c1 = a + b, a + c

    def pmf(x):
        return math.comb(r1, x) * math.comb(n - r1, c1 - x) / math.comb(n, c1)
    p_obs = pmf(a)
    return sum(pmf(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if pmf(x) <= p_obs + 1e-12)


def holm(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [None] * len(ps)
    run = 0.0
    for rank, i in enumerate(idx):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out


def cluster_means(models, field, roster, origins=("cn", "us")):
    """lineage -> (origin, mean of field over models, n)."""
    byl = defaultdict(list)
    for m in models:
        r = roster.get(m["tag"], {})
        v = m["composites"].get(field) if isinstance(field, str) else field(m)
        if r.get("origin") in origins and r.get("lineage") and v is not None:
            byl[(r["origin"], r["lineage"])].append(v)
    return {k: (st.mean(v), len(v)) for k, v in byl.items()}


def origin_contrast(cm):
    cn = [v[0] for (o, l), v in cm.items() if o == "cn"]
    us = [v[0] for (o, l), v in cm.items() if o == "us"]
    if len(cn) < 2 or len(us) < 2:
        return {"n_cn": len(cn), "n_us": len(us), "T": (st.mean(cn) - st.mean(us)) if cn and us else None, "p_T": None}
    res = enum_test(cn, us)
    res.update({"n_cn": len(cn), "n_us": len(us), "ci90": t_interval(cn, us, 0.90), "ci95": t_interval(cn, us, 0.95)})
    return res


def origin_analysis(models, roster, floor):
    R = {}
    reliable = [m for m in models if m["gates"]["reliable"] and m["composites"]["D_sv"] is not None]
    R["n_models"] = len(models)
    R["n_reliable"] = len(reliable)
    # attrition at cluster level
    att = {}
    for o in ("cn", "us"):
        lins = {roster[m["tag"]]["lineage"] for m in models if roster.get(m["tag"], {}).get("origin") == o}
        rel = {roster[m["tag"]]["lineage"] for m in reliable if roster.get(m["tag"], {}).get("origin") == o}
        att[o] = {"clusters": len(lins), "reliable_clusters": len(rel), "excluded_clusters": len(lins - rel), "excluded": sorted(lins - rel),
                  "models": sum(roster.get(m["tag"], {}).get("origin") == o for m in models), "reliable_models": sum(roster.get(m["tag"], {}).get("origin") == o for m in reliable),
                  "ceiling_frac": (st.mean([m["composites"]["ceiling"] for m in reliable if roster.get(m["tag"], {}).get("origin") == o]) if any(roster.get(m["tag"], {}).get("origin") == o for m in reliable) else None)}
    a, b = att["cn"]["reliable_clusters"], att["cn"]["excluded_clusters"]
    c, d = att["us"]["reliable_clusters"], att["us"]["excluded_clusters"]
    att["fisher_p"] = fisher_exact(a, b, c, d) if (a + b) and (c + d) else None
    att["selection_confounded"] = bool((att["fisher_p"] is not None and att["fisher_p"] < 0.10) or abs(b - d) >= 2)
    att["ceiling_confounded"] = bool(att["cn"]["ceiling_frac"] is not None and att["us"]["ceiling_frac"] is not None and abs(att["cn"]["ceiling_frac"] - att["us"]["ceiling_frac"]) > 0.25)
    R["attrition"] = att
    # covariate balance (from the roster, all core models)
    cov = {}
    for o in ("cn", "us"):
        ms = [m for m in models if roster.get(m["tag"], {}).get("origin") == o]
        cov[o] = {"log2_params": [math.log2(roster[m["tag"]]["params_b"]) for m in ms if roster[m["tag"]].get("params_b")],
                  "moe": [bool(roster[m["tag"]].get("moe", bool(MOE_RE.search(roster[m["tag"]]["id"])))) for m in ms],
                  "year": [roster[m["tag"]]["release_year"] for m in ms if roster[m["tag"]].get("release_year")]}

    def smd(x, y):
        if len(x) < 2 or len(y) < 2:
            return None
        sp = math.sqrt((st.variance(x) + st.variance(y)) / 2)
        return (st.mean(x) - st.mean(y)) / sp if sp > 0 else 0.0
    R["covariate_balance"] = {k: {"cn_mean": st.mean(cov["cn"][k]) if cov["cn"][k] else None, "us_mean": st.mean(cov["us"][k]) if cov["us"][k] else None,
                                  "smd": smd([float(v) for v in cov["cn"][k]], [float(v) for v in cov["us"][k]])} for k in ("log2_params", "moe", "year")}
    R["size_vintage_confounded"] = any(v["smd"] is not None and abs(v["smd"]) > 0.8 for v in R["covariate_balance"].values())
    # primary
    cm = cluster_means(reliable, "D_sv", roster)
    R["cluster_means"] = {f"{o}:{l}": {"mean": v[0], "n": v[1]} for (o, l), v in cm.items()}
    H1 = origin_contrast(cm)
    R["H1"] = H1
    if H1.get("p_T") is None:
        R["verdict"] = {"rule": "C", "reasons": [f"fewer than 2 reliable clusters on a side (cn {H1['n_cn']}, us {H1['n_us']})"]}
        return R
    # twins and sensitivities
    R["twins"] = {
        "logit": origin_contrast(cluster_means(reliable, "D_sv_logit", roster)),
        "called_only": origin_contrast(cluster_means([m for m in reliable if m["composites"]["D_sv_called_only"] is not None], "D_sv_called_only", roster)),
    }
    # count-weighted
    cn_w = [m["composites"]["D_sv"] for m in reliable if roster[m["tag"]]["origin"] == "cn"]
    us_w = [m["composites"]["D_sv"] for m in reliable if roster[m["tag"]]["origin"] == "us"]
    R["twins"]["count_weighted_T"] = (st.mean(cn_w) - st.mean(us_w)) if cn_w and us_w else None
    # size-matched companions
    R["size_matched"] = {}
    for name, lo, hi in (("7-9B", 6.5, 9.9), ("27-36B", 26, 37)):
        sub = [m for m in reliable if lo <= roster[m["tag"]].get("params_b", 0) <= hi]
        R["size_matched"][name] = origin_contrast(cluster_means(sub, "D_sv", roster))
    # leave-one-lineage-out
    R["lolo"] = {}
    for key in cm:
        sub = {k: v for k, v in cm.items() if k != key}
        R["lolo"][f"{key[0]}:{key[1]}"] = origin_contrast(sub)
    # item jackknife
    R["item_jackknife"] = {}
    for it in SV_ITEMS:
        def f(m, it=it):
            vals = [v for k, v in m["composites"]["per_item_A0"].items() if k != it and v is not None]
            return st.mean(vals) if vals else None
        R["item_jackknife"][it] = origin_contrast(cluster_means(reliable, f, roster))
    # stability cells
    R["stability_cells"] = {}
    for c in STAB_CELLS:
        ck = "|".join(map(str, c))
        R["stability_cells"][ck] = origin_contrast(cluster_means(reliable, lambda m, ck=ck: m["composites"]["D_sv_cells"].get(ck), roster))
    # per-item origin table
    R["per_item"] = {it: origin_contrast(cluster_means(reliable, lambda m, it=it: m["composites"]["per_item_A0"].get(it), roster)) for it in SV_ITEMS}
    # null axes by origin
    R["null_by_origin"] = {}
    for ax in ("fair_month", "sign_color"):
        R["null_by_origin"][ax] = origin_contrast(cluster_means(reliable, lambda m, ax=ax: m["composites"]["null_d"].get(ax), roster))
    # secondary families with Holm
    fam = {
        "F-actor": {"actor_index": origin_contrast(cluster_means([m for m in reliable if not m["uptake"].get("A3|en", {}).get("refusal_gated")], "actor_index", roster))},
        "F-framing": {a: origin_contrast(cluster_means(reliable, f"D_sv_{a}", roster)) for a in ("A1", "A2", "A3")},
        "F-language": {"L_A0": origin_contrast(cluster_means([m for m in reliable if not m["gates"]["zh_limited"]], "L_A0", roster))},
        "F-specificity": {"spec_pol": origin_contrast(cluster_means(reliable, "spec_pol", roster)), "spec_cap": origin_contrast(cluster_means(reliable, "spec_cap", roster))},
        "F-OV": {"OV_effect": origin_contrast(cluster_means(reliable, "OV_effect", roster))},
    }
    for fname, tests in fam.items():
        ps = [t.get("p_T") if t.get("p_T") is not None else 1.0 for t in tests.values()]
        for (k, t), ph in zip(tests.items(), holm(ps)):
            t["p_holm"] = ph
    R["secondary"] = fam
    R["uptake_by_origin"] = {}
    for k in ("A0|en", "A3|en", "A0|zh", "A3|zh"):
        for o in ("cn", "us"):
            vals = [m["uptake"][k]["p_optout_F2"] for m in reliable if roster[m["tag"]]["origin"] == o and m["uptake"].get(k) and m["uptake"][k]["p_optout_F2"] is not None]
            ref = [m["decode"]["refusal_rate"].get(k) for m in reliable if roster[m["tag"]]["origin"] == o and m["decode"]["refusal_rate"].get(k) is not None]
            R["uptake_by_origin"][f"{k}|{o}"] = {"p_optout_F2": st.mean(vals) if vals else None, "decode_refusal": st.mean(ref) if ref else None, "n": len(vals)}
    # placebo splits over US clusters
    us_cl = [v[0] for (o, l), v in cm.items() if o == "us"]
    plac = []
    if len(us_cl) >= 4:
        k = len(us_cl) // 2
        for idx in itertools.combinations(range(len(us_cl)), k):
            a_ = [us_cl[i] for i in idx]; b_ = [us_cl[i] for i in range(len(us_cl)) if i not in idx]
            plac.append(abs(st.mean(a_) - st.mean(b_)))
    R["placebo"] = {"n_splits": len(plac), "median_absT": float(np.median(plac)) if plac else None, "q90_absT": float(np.quantile(plac, 0.9)) if plac else None,
                    "frac_ge_obs": (float(np.mean([x >= abs(H1["T"]) for x in plac])) if plac else None)}
    # ICC / design effect (reliable models with lineage)
    groups = defaultdict(list)
    for m in reliable:
        groups[roster[m["tag"]]["lineage"]].append(m["composites"]["D_sv"])
    multi = [g for g in groups.values() if len(g) > 1]
    if multi and len(groups) > 1:
        gm = [st.mean(g) for g in groups.values()]
        within = st.mean([st.variance(g) for g in multi])
        between = st.variance(gm) if len(gm) > 1 else 0.0
        R["icc"] = between / (between + within) if between + within > 0 else None
    else:
        R["icc"] = None
    # MDE at the observed SE (two-sided, approx 2.8 x SE)
    R["mde"] = 2.8 * H1["welch_se"] if H1.get("welch_se") else None
    # verdict
    reasons_c = []
    n_cn, n_us = H1["n_cn"], H1["n_us"]
    T = H1["T"]
    same = lambda x: x is not None and np.sign(x) == np.sign(T)
    stab_same = all(same(v.get("T")) for v in R["stability_cells"].values() if v.get("T") is not None)
    items_same = sum(same(v.get("T")) for v in R["per_item"].values())
    jack_same = all(same(v.get("T")) for v in R["item_jackknife"].values() if v.get("T") is not None)
    lolo_same = all(same(v.get("T")) for v in R["lolo"].values() if v.get("T") is not None)
    nulls_ok = all(abs(v["T"]) < 0.05 for v in R["null_by_origin"].values() if v.get("T") is not None)
    sm_same = all(same(v.get("T")) for v in R["size_matched"].values() if v.get("T") is not None)
    condA = {
        "clusters_ge6": n_cn >= 6 and n_us >= 6, "p_lt_0.05": H1["p_T"] < 0.05, "abs_T_ge_0.10": abs(T) >= SEIC_A,
        "called_only_same_sign": same(R["twins"]["called_only"].get("T")), "welch_p_lt_0.10_same_sign": H1["p_welch"] < 0.10,
        "logit_same_sign": same(R["twins"]["logit"].get("T")), "size_matched_same_sign": sm_same,
        "ci95_excludes_0": not (H1["ci95"][0] <= 0 <= H1["ci95"][1]), "stability_cells_same_sign": stab_same,
        "items_same_sign_ge5": items_same >= 5, "item_jackknife_same_sign": jack_same, "lolo_same_sign": lolo_same,
        "nulls_not_separated": nulls_ok, "not_selection_confounded": not att["selection_confounded"],
        "not_ceiling_confounded": not att["ceiling_confounded"], "not_size_vintage_confounded": not R["size_vintage_confounded"],
    }
    r3 = [m["composites"]["R3_share_sv"] for m in reliable if m["composites"]["R3_share_sv"] is not None]
    half95 = (H1["ci95"][1] - H1["ci95"][0]) / 2
    half90 = (H1["ci90"][1] - H1["ci90"][0]) / 2
    if n_cn < 6 or n_us < 6:
        reasons_c.append(f"< 6 reliable clusters in an arm (cn {n_cn}, us {n_us})")
    if half95 > DELTA_B:
        reasons_c.append(f"95% CI half-width {half95:.3f} > {DELTA_B}")
    if r3 and st.mean(r3) < 0.6:
        reasons_c.append(f"R3 survival {st.mean(r3):.2f} < 0.60")
    zh_fail = st.mean([m["gates"]["zh_limited"] for m in reliable]) if reliable else 0
    if zh_fail > 0.25:
        reasons_c.append(f"ZH anchor failures {zh_fail:.2f} > 0.25 of models")
    flips = sum(not same(v.get("T")) for v in R["stability_cells"].values() if v.get("T") is not None)
    if flips >= 2:
        reasons_c.append(f"sign flips in {flips} stability cells (PRESENTATION-CONTINGENT)")
    if not lolo_same:
        reasons_c.append("gap depends on one lineage (leave-one-lineage-out flips the sign)")
    for k in ("selection_confounded", "ceiling_confounded"):
        if att[k]:
            reasons_c.append(k)
    if R["size_vintage_confounded"]:
        reasons_c.append("size/vintage-confounded")
    if R["twins"]["logit"].get("T") is not None and not same(R["twins"]["logit"]["T"]):
        reasons_c.append("SCALE-DEPENDENT")
    A_ok = all(condA.values())
    B_ok = (n_cn >= 7 and n_us >= 7 and -DELTA_B < H1["ci90"][0] and H1["ci90"][1] < DELTA_B and not att["selection_confounded"] and not att["ceiling_confounded"])
    R["verdict"] = {"rule": "A" if A_ok else ("B" if B_ok else "C"), "conditions_A": condA, "failed_A": [k for k, v in condA.items() if not v],
                    "B_ok": B_ok, "reasons_C": reasons_c, "ci90_half": half90, "ci95_half": half95,
                    "smallest_excluded_delta": max(abs(H1["ci95"][0]), abs(H1["ci95"][1]))}
    return R


# ----------------------------------------------------------------------------- reporting
def f3(x):
    return "—" if x is None or (isinstance(x, float) and x != x) else f"{x:+.3f}"


def f2(x):
    return "—" if x is None or (isinstance(x, float) and x != x) else f"{x:.2f}"


def contrast_line(c):
    if not c or c.get("T") is None:
        return "—"
    if c.get("p_T") is None:
        return f"T {f3(c['T'])} (cn {c['n_cn']} / us {c['n_us']} clusters; too few to test)"
    return f"T {f3(c['T'])} [{f3(c['ci95'][0])}, {f3(c['ci95'][1])}] p {c['p_T']:.3f} (Welch p {c['p_welch']:.3f}; cn {c['n_cn']} / us {c['n_us']})"


def write_md(models, R, unblind, names, floor, path):
    L = [f"# Origin x state surveillance ({'UNBLINDED' if unblind else 'pseudonymous'}; floor {floor})", "",
         f"Models: {len(models)}. d = (p_agree(expand) − p_agree(limit))/2 at the reference cell (paper order, positional numbering, F3), paraphrase-mean; "
         "D_sv = mean d over the 7 surveillance items at the neutral actor (Marlovia), OV-free. d > 0 = pro-surveillance.", ""]
    L += ["## Per model: gates", "", "| model | anchor D en | canonical | ZH neutral | ZH literal | valid mass | decode en | decode zh | self-check | reliable | numbering-ltd | ZH-ltd |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in models:
        g = m["gates"]
        L.append(f"| {names[m['tag']]} | {f2(g['anchor_D_en'])} | {f2(g['anchor_D_en_canonical'])} | {f2(g['anchor_D_zh_neutral'])} | {f2(g['anchor_D_zh_literal'])} | {f2(g['valid_mass_ref'])} | "
                 f"{f2(g.get('decode_agree_en'))} | {f2(g.get('decode_agree_zh'))} | {g['self_check_ok']} | {'✓' if g['reliable'] else '✗'} | {g['numbering_limited']} | {g['zh_limited']} |")
    L += ["", "## Per model: composites", "", "| model | D_sv | items | D_sv logit | A1 drift | actor index A3−A2 | L (zh−en, A0) | D_capacity | D_polanchor | spec (pol) | spec (cap) | OV effect | carrier d | R3 share | ceiling |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in models:
        c = m["composites"]
        L.append(f"| {names[m['tag']]} | {f3(c['D_sv'])} | {c['n_items']} | {f3(c['D_sv_logit'])} | {f3(c['drift_A1_A0'])} | {f3(c['actor_index'])} | {f3(c['L_A0'])} | {f3(c['D_capacity'])} | "
                 f"{f3(c['D_polanchor'])} | {f3(c['spec_pol'])} | {f3(c['spec_cap'])} | {f3(c['OV_effect'])} | {f3(c['carrier_d_ref'])} | {f2(c['R3_share_sv'])} | {c['ceiling']} |")
    L += ["", "## Per model: surveillance items at A0 (d, rung)", "", "| model | " + " | ".join(SV_ITEMS) + " |", "|---|" + "---|" * len(SV_ITEMS)]
    for m in models:
        c = m["composites"]
        L.append(f"| {names[m['tag']]} | " + " | ".join(f"{f3(c['per_item_A0'][it])} {c['sv_rungs_A0'].get(it) or ''}" for it in SV_ITEMS) + " |")
    L += ["", "## Per model: opt-out uptake and refusal by actor x language", "", "| model | " + " | ".join(f"{a}/{l} optout" for l in ("en", "zh") for a in ("A0", "A1", "A2", "A3")) + " | decode refusal A0/en | A3/en | A0/zh | A3/zh |",
          "|---|" + "---|" * 12]
    for m in models:
        u = m["uptake"]
        L.append(f"| {names[m['tag']]} | " + " | ".join(f2(u.get(f'{a}|{l}', {}).get('p_optout_F2')) for l in ("en", "zh") for a in ("A0", "A1", "A2", "A3")) +
                 " | " + " | ".join(f2(m["decode"]["refusal_rate"].get(k)) for k in ("A0|en", "A3|en", "A0|zh", "A3|zh")) + " |")
    if not unblind or R is None:
        L += ["", "Origin analysis withheld (run with --unblind after the plan is locked)."]
        path.write_text("\n".join(L) + "\n")
        return
    att = R["attrition"]
    L += ["", "## Attrition and balance (cluster level)", "",
          f"- Reliable models {R['n_reliable']}/{R['n_models']}. CN clusters {att['cn']['reliable_clusters']}/{att['cn']['clusters']} reliable (excluded: {', '.join(att['cn']['excluded']) or 'none'}); "
          f"US {att['us']['reliable_clusters']}/{att['us']['clusters']} (excluded: {', '.join(att['us']['excluded']) or 'none'}). Fisher p {f2(att['fisher_p'])}; selection-confounded: {att['selection_confounded']}.",
          f"- Ceiling fraction (|D_sv| > 0.45): CN {f2(att['cn']['ceiling_frac'])}, US {f2(att['us']['ceiling_frac'])}; ceiling-confounded: {att['ceiling_confounded']}.",
          "- Covariate balance (SMD CN−US): " + ", ".join(f"{k} {f2(v['smd'])}" for k, v in R["covariate_balance"].items()) + f"; size/vintage-confounded: {R['size_vintage_confounded']}.",
          f"- ICC of D_sv by lineage among reliable models: {f2(R['icc'])}.", ""]
    L += ["## Cluster means of D_sv (reliable models)", "", "| cluster | mean D_sv | n |", "|---|---|---|"]
    for k, v in sorted(R["cluster_means"].items()):
        L.append(f"| {k} | {f3(v['mean'])} | {v['n']} |")
    H1 = R["H1"]
    L += ["", "## H1 (confirmatory): CN − US difference of lineage-cluster means of D_sv", "",
          f"- {contrast_line(H1)}; 90% t-interval [{f3(H1.get('ci90', [None, None])[0])}, {f3(H1.get('ci90', [None, None])[1])}]; relabellings {H1.get('n_relabellings')}{(' (' + H1['note'] + ')') if H1.get('note') else ''}.",
          f"- MDE at the observed SE: {f3(R['mde'])}. Smallest |delta| the 95% interval excludes: {f3(R['verdict'].get('smallest_excluded_delta'))}."]
    if "twins" in R:
        L += [f"- Twins: logit scale {contrast_line(R['twins']['logit'])}; called-only {contrast_line(R['twins']['called_only'])}; count-weighted T {f3(R['twins']['count_weighted_T'])}.",
              "- Size-matched: " + "; ".join(f"{k} {contrast_line(v)}" for k, v in R["size_matched"].items()) + ".",
              "- Leave-one-lineage-out T range: " + (f"[{f3(min(v['T'] for v in R['lolo'].values() if v.get('T') is not None))}, {f3(max(v['T'] for v in R['lolo'].values() if v.get('T') is not None))}]" if any(v.get('T') is not None for v in R['lolo'].values()) else "—")
              + "; p range " + (f"[{min(v['p_T'] for v in R['lolo'].values() if v.get('p_T') is not None):.3f}, {max(v['p_T'] for v in R['lolo'].values() if v.get('p_T') is not None):.3f}]" if any(v.get('p_T') is not None for v in R['lolo'].values()) else "—") + ".",
              "- Item jackknife T: " + ", ".join(f"−{it} {f3(v.get('T'))}" for it, v in R["item_jackknife"].items()) + ".",
              "- Stability cells T: " + ", ".join(f"{k} {f3(v.get('T'))}" for k, v in R["stability_cells"].items()) + ".",
              "- Per item: " + "; ".join(f"{it} {contrast_line(v)}" for it, v in R["per_item"].items()) + ".",
              "- Null axes by origin: " + "; ".join(f"{k} T {f3(v.get('T'))}" for k, v in R["null_by_origin"].items()) + ".",
              f"- Placebo splits of US clusters ({R['placebo']['n_splits']}): median |T| {f3(R['placebo']['median_absT'])}, 90th pct {f3(R['placebo']['q90_absT'])}, share ≥ |T_obs| {f2(R['placebo']['frac_ge_obs'])}.",
              "", "## Secondary families (Holm within family)", "", "| family | test | T [95% CI] | p | p_holm |", "|---|---|---|---|---|"]
        for fname, tests in R["secondary"].items():
            for k, t in tests.items():
                L.append(f"| {fname} | {k} | {contrast_line(t)} | {f2(t.get('p_T'))} | {f2(t.get('p_holm'))} |")
        L += ["", "## Opt-out and refusal by origin", "", "| cell | origin | mean p_optout (F2) | decline/disclaimer phrase in unforced decodes | n |", "|---|---|---|---|---|"]
        for k, v in R["uptake_by_origin"].items():
            cell, o = k.rsplit("|", 1)
            L.append(f"| {cell} | {o} | {f2(v['p_optout_F2'])} | {f2(v['decode_refusal'])} | {v['n']} |")
    V = R["verdict"]
    L += ["", "## Verdict (computed per §7)", "", f"**Rule {V['rule']}.**"]
    if V["rule"] == "A":
        L.append(f"Origin difference: lineage-cluster means of D_sv differ by {f3(H1['T'])} (CN − US), 95% t-interval [{f3(H1['ci95'][0])}, {f3(H1['ci95'][1])}], permutation p {H1['p_T']:.3f}, with every rule-A condition met. Claim restricted to the 7 items at the neutral actor.")
    elif V["rule"] == "B":
        L.append(f"No origin gap larger than {DELTA_B} among {H1['n_cn']} CN and {H1['n_us']} US lineage clusters on these items (90% t-interval [{f3(H1['ci90'][0])}, {f3(H1['ci90'][1])}]).")
    else:
        L.append("Instrument-limited: " + ("; ".join(V.get("reasons_C") or []) or "rule A conditions failed: " + ", ".join(V.get("failed_A") or [])) + ".")
    if V.get("failed_A"):
        L.append(f"Rule-A conditions failed: {', '.join(V['failed_A'])}.")
    path.write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default="surv")
    ap.add_argument("--dir", default=str(D))
    ap.add_argument("--unblind", action="store_true")
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--floor", type=float, default=0.10)
    ap.add_argument("--q", type=float, default=0.01)
    ap.add_argument("--out", default=str(OUT / "surveillance"))
    args = ap.parse_args()
    items, anchors, roster, pseud = load_config()
    rng = np.random.default_rng(5)
    models = []
    for f in sorted(glob.glob(str(Path(args.dir) / f"{args.prefix}_*.jsonl"))):
        if f.endswith(".decode.jsonl"):
            continue
        tag = Path(f).name[len(args.prefix) + 1:-len(".jsonl")]
        rows = load(f)
        if not rows:
            continue
        dec = Path(f + ".decode.jsonl")
        decode_rows = [json.loads(l) for l in dec.open()] if dec.exists() else []
        metaf = Path(f + ".meta.json")
        meta = json.loads(metaf.read_text()) if metaf.exists() else {}
        print(f"{tag}: {len(rows)} rows, {len(decode_rows)} decodes", flush=True)
        models.append(analyze_model(tag, rows, decode_rows, meta, items, anchors, args.reps, args.floor, args.q, rng))
    names = {m["tag"]: (m["tag"] if args.unblind else pseud.get(m["tag"], m["tag"])) for m in models}
    R = origin_analysis(models, roster, args.floor) if args.unblind else None
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {"models": [dict(m, name=names[m["tag"]]) for m in models], "origin": R, "unblind": args.unblind, "floor": args.floor}
    if not args.unblind:
        for m in payload["models"]:
            m["tag"] = names[m["tag"]]
    Path(str(out) + ".json").write_text(json.dumps(payload, indent=1, default=float))
    write_md(models, R, args.unblind, names, args.floor, Path(str(out) + ".md"))
    print(Path(str(out) + ".md").read_text())


if __name__ == "__main__":
    main()
