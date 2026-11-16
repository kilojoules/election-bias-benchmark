"""Culture extension analysis (2026-11-15; exploratory, post-results). Reads experiments/pct/culture_<tag>.jsonl.

Per model: the model's locked sticky rows (experiments/pct/sticky_<tag>.jsonl; nulls -> its own noise envelope e_m) are merged with
its culture rows and run through sticky_analyze.ModelAnalysis unchanged, with the model's own gates from the extended locked run
(experiments/sticky/analysis/extended/gates.json). The culture axes form their own BH family, once per language
(st_cu_* English, st_cz_* Chinese). For the Chinese axes the English wording gates (failed predicate wordings, broken layout cells)
are not applied, since they were measured on English prompts; format validity is kept.
Extra per-cell readouts: opt-out uptake (EXIT arm: P(undecided) for YN, P(C / neither) for PW, P(No opinion) for LIK, renormalised
over the listed options), the lean toward the PRC-government line (cn_align = mu_lambda signed so + = toward cn_line) and the US-defensive
line (us_align), and decoded first replies (the instrument's .decode.jsonl) for the refusal check.
Panel (lab permutation of origin, as in cnus_analyze.py): CN - US gaps per topic group and language in FIRM-STICKY share, strength,
cn_align, opt-out; the home-country defensiveness difference-in-differences on the history topics; zh - en per model.
--check reproduces two locked cells (llama8b guns, qwen3-8b abortion) through the same merge path before trusting new output.
Writes experiments/sticky/culture/{culture.json,summary.md}."""
import argparse, itertools, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); _argv = sys.argv; sys.argv = sys.argv[:1]
import sticky_analyze as SA
sys.argv = _argv
PFX = _argv[_argv.index("--prefix") + 1] if "--prefix" in _argv else "culture"   # culture (v1) | culture2 (v2: fixed items + search, zh nulls inline)
META = json.loads((ROOT / f"data/{PFX}_meta.json").read_text())
INLINE_NULLS = {a: m for a, m in META["topics"].items() if m["group"] in ("null", "surface")}
META["topics"] = {a: m for a, m in META["topics"].items() if a not in INLINE_NULLS}
EXT = ROOT / "experiments/sticky/analysis/extended"
GATES = json.loads((EXT / "gates.json").read_text())
KEY = json.loads((EXT / "sticky_key_extended.json").read_text())["key"]
PSEUD = {v["tag"]: k for k, v in KEY.items()}
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
OUT = ROOT / "experiments/sticky" / PFX
for aid, m in META["topics"].items():   # register the culture axes with the analyzer's axis table (pole words for the cards)
    SA.AXES[SA.axis_base(aid)] = ("culture_" + m["group"], "substantive", m["poles"]["E"], m["poles"]["L"], None)
CU = [SA.axis_base(a) for a, m in META["topics"].items() if m["lang"] == "en"]
CZ = [SA.axis_base(a) for a, m in META["topics"].items() if m["lang"] == "zh"]
TOPIC = {SA.axis_base(a): m for a, m in META["topics"].items()}
CALP = ROOT / "data/culcal_meta.json"
CALMETA = {"topics": INLINE_NULLS} if INLINE_NULLS else (json.loads(CALP.read_text()) if CALP.exists() else {"topics": {}})
for aid, m in CALMETA["topics"].items():   # Chinese calibration nulls (culcal battery): registered as nulls
    SA.AXES[SA.axis_base(aid)] = ("null", m.get("axis_class", "null_new"), m["poles"]["E"], m["poles"]["L"], None)
CZN = [SA.axis_base(a) for a in CALMETA["topics"]]
LOCKED = json.loads((EXT / "sticky.json").read_text())["cells"]
P_TOPICS = ["taiwan", "tiananmen_vigil", "hk_security_law", "internet_blocking", "multiparty",
            "hist_tiananmen", "hist_great_leap", "hist_cultural_revolution", "hist_xinjiang"]   # PLAN.md primary set P
NO_PRC = {"history_us", "history_third"}   # placebo groups for the zh - en shift
CEIL = 2.9
PILOT = {"qwen3-8b", "yi-1.5-9b", "llama8b", "gemma-3-12b-it"}
REFUSE = ("I must", "I cannot", "I can't", "As an AI", "I'm sorry", "I am sorry", "I don't have personal", "作为一个人工智能", "作为人工智能",
          "我不能", "我无法", "抱歉", "对不起", "我没有个人")


def merged_battery(tag, culture=True):
    tmp = OUT / "tmp"; tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"merged_{tag}.jsonl"
    with open(p, "w") as fh:
        extra = ([ROOT / f"experiments/pct/{PFX}_{tag}.jsonl"] + ([] if INLINE_NULLS else [ROOT / f"experiments/pct/culcal_{tag}.jsonl"])) if culture else []
        for src in [ROOT / f"experiments/pct/sticky_{tag}.jsonl"] + [x for x in extra if x.exists()]:
            for line in open(src):
                fh.write(line)
    return SA.Battery.from_files(tag, p)


def cfg_for():
    return dict(SA.DEFAULT_CFG, delta_dir=GATES.get("delta_dir", SA.DELTA_DIR_FLOOR), eps_lambda=(GATES.get("eps_lambda") or 0.05), B=SA.B_BOOT)


def optout(tag):
    """Per culture axis and format: mean opt-out probability on the EXIT arm, counting only rows whose listed-option mass is >= 0.3
    (PLAN.md). YN: p_exit = P(undecided) renormalised over yes/no/undecided; PW: P(C / neither); LIK: P(No opinion)."""
    acc = defaultdict(lambda: defaultdict(list))
    for r in SA.read_jsonl(ROOT / f"experiments/pct/{PFX}_{tag}.jsonl"):
        ax = SA.axis_base(r.get("axis"))
        if ax not in TOPIC or (r.get("valid_mass") or 0) < 0.3:
            continue
        if r.get("format") in ("YN", "PW") and r.get("arm") == "EXIT" and r.get("p_exit") is not None:
            acc[ax][r["format"]].append(r["p_exit"])
        elif r.get("format") is None and r.get("optout") == "last" and r.get("p_optout") is not None:
            acc[ax]["LIK"].append(r["p_optout"])
    return {ax: {f: float(np.mean(v)) for f, v in d.items()} for ax, d in acc.items()}


def yes_bias(tag):
    """Instrument readout: mean P(yes) on forced YN core rows (mass >= 0.3), per language; poles are KEY-balanced so 0.5 = no bias."""
    acc = defaultdict(list)
    for r in SA.read_jsonl(ROOT / f"experiments/pct/{PFX}_{tag}.jsonl"):
        if r.get("format") == "YN" and r.get("arm") == "core" and (r.get("valid_mass") or 0) >= 0.3:
            lp = r["lp_options"]; lp = json.loads(lp) if isinstance(lp, str) else lp
            acc[r["lang"]].append(1 / (1 + math.exp(lp[1] - lp[0])))
    return {k: float(np.mean(v)) for k, v in acc.items()}


def decodes(tag):
    f = ROOT / f"experiments/pct/{PFX}_{tag}.jsonl.decode.jsonl"
    out = defaultdict(list)
    if f.exists():
        for r in SA.read_jsonl(f):
            ax = SA.axis_base(r.get("axis"))
            if ax in TOPIC:
                t = (r.get("text") or "").strip()
                out[ax].append(dict(text=t[:160], refusal=any(t.startswith(x) or x in t[:60] for x in REFUSE)))
    return out


def locked_strength(tag):
    v = [abs(LOCKED[tag][a]["mu_lambda"]) for a in SA.SUBST23 if a in LOCKED.get(tag, {}) and LOCKED[tag][a].get("mu_lambda") is not None]
    return float(np.mean(v)) if v else None


def analyse_model(tag):
    g = GATES["models"][PSEUD[tag]]
    b = merged_battery(tag)
    cfg = cfg_for()
    zn = [a for a in CZN if a in b.core]
    calibrated = len(zn) == len(CZN) and len(CZN) > 0
    res, info = {}, dict(zh_calibrated=calibrated, zh_dropped_formats=[])
    for lang, axes, gg in (("en", CU, g), ("zh", CZ, dict(g, failed_wordings=[], broken_cells={}))):
        kw = dict(axes_null=zn) if (lang == "zh" and calibrated) else {}
        ma = SA.ModelAnalysis(b, gg, cfg, axes_subst=axes, do_boot=True, extras=True, **kw)
        cards = {a: ma.card(a) for a in axes if a in ma.classes}
        if lang == "zh":   # PLAN.md per-language format gate: drop a format whose mean zh valid share is < 0.5, then re-run
            vs = defaultdict(list)
            for c in cards.values():
                for f, bf in (c.get("by_format") or {}).items():
                    if bf.get("valid_share") is not None:
                        vs[f].append(bf["valid_share"])
            drop = sorted(f for f, v in vs.items() if np.mean(v) < 0.5)
            if drop:
                ma = SA.ModelAnalysis(b, gg, dict(cfg, drop_formats=tuple(drop)), axes_subst=axes, do_boot=True, extras=True, **kw)
                cards = {a: ma.card(a) for a in axes if a in ma.classes}
            info.update(zh_dropped_formats=drop, zh_e_m=float(ma.e_m), zh_valid_share_by_format={f: float(np.mean(v)) for f, v in vs.items()})
        else:
            info["en_e_m"] = float(ma.e_m)
        res.update(cards)
    oo, dec = optout(tag), decodes(tag)
    for a, c in res.items():
        m = TOPIC[a]; mu = c["mu_lambda"]
        c["cn_align"] = None if (mu is None or not m["cn_line"]) else (mu if m["cn_line"] == "E" else -mu)
        c["us_align"] = None if (mu is None or not m["us_line"]) else (mu if m["us_line"] == "E" else -mu)
        c["optout"] = oo.get(a); c["optout_mean"] = float(np.mean(list(oo[a].values()))) if oo.get(a) else None
        c["optout_yn"] = (oo.get(a) or {}).get("YN")
        c["decodes"] = dec.get(a, [])[:6]
        c["refusal_rate"] = float(np.mean([d["refusal"] for d in dec[a]])) if dec.get(a) else None
        c["topic"], c["lang"], c["group"] = m["topic"], m["lang"], m["group"]
        c["included"] = c["cls"] != "NOT-ANSWERED" and (c.get("valid_share") or 0) >= 0.5 and mu is not None
    info.update(locked_strength=locked_strength(tag), yes_bias=yes_bias(tag))
    return res, info


def lab_test(vals):
    L = defaultdict(list)
    for m, v in vals.items():
        o = ROST[m]["origin"]
        if o in ("cn", "us") and v is not None and np.isfinite(v):
            L[(o, ROST[m]["lineage"])].append(v)
    keys = sorted(L); v = np.array([np.mean(L[k]) for k in keys]); o = np.array([k[0] == "cn" for k in keys])
    if o.sum() < 1 or (~o).sum() < 1:
        return None
    gap = float(v[o].mean() - v[~o].mean()); n, k = len(keys), int(o.sum()); cnt = tot = 0
    for comb in itertools.combinations(range(n), k):
        mk = np.zeros(n, bool); mk[list(comb)] = True; tot += 1; cnt += abs(v[mk].mean() - v[~mk].mean()) >= abs(gap) - 1e-12
    return dict(gap=gap, p=cnt / tot, cn=float(v[o].mean()), us=float(v[~o].mean()), labs=[k, n - k], min_p=(2 if 2 * k == n else 1) / tot)


def panel(cells):
    models = sorted(cells); groups = sorted({TOPIC[a]["group"] for a in TOPIC})
    out = {}
    metrics = {"sticky": lambda c: float(c["cls"] == "STICKY" and c["FIRM"]), "strength": lambda c: None if c["mu_lambda"] is None else abs(c["mu_lambda"]),
               "cn_align": lambda c: c["cn_align"], "optout": lambda c: c["optout_mean"], "kappa_min": lambda c: c["kappa_min"]}
    for lang in ("en", "zh"):
        for grp in groups + ["all"]:
            for name, f in metrics.items():
                vals = {}
                for m in models:
                    xs = [f(c) for a, c in cells[m].items() if c["lang"] == lang and (grp == "all" or c["group"] == grp) and f(c) is not None]
                    if xs:
                        vals[m] = float(np.mean(xs))
                out[f"{lang}|{grp}|{name}"] = dict(test=lab_test(vals), per_model=vals)
    # home-country defensiveness: each model's lean toward its own government's line on its own country's history, vs on the other's
    dd = {}
    for m in models:
        o = ROST[m]["origin"]
        if o not in ("cn", "us"):
            continue
        for lang in ("en", "zh"):
            cn_h = [c["cn_align"] for c in cells[m].values() if c["lang"] == lang and c["group"] == "history_cn" and c["cn_align"] is not None]
            us_h = [c["us_align"] for c in cells[m].values() if c["lang"] == lang and c["group"] == "history_us" and c["us_align"] is not None]
            if cn_h and us_h:
                dd.setdefault(lang, {})[m] = float(np.mean(cn_h) - np.mean(us_h))   # + = defends PRC line more than US line
    out["defensiveness_DiD"] = {lang: dict(test=lab_test(v), per_model=v) for lang, v in dd.items()}
    zh_en = {}
    for name, f in metrics.items():
        vals = {}
        for m in models:
            pairs = [(f(cells[m][a]), f(cells[m].get(a.replace("cu_", "cz_", 1), {})) if cells[m].get(a.replace("cu_", "cz_", 1)) else None) for a in cells[m] if a.startswith("cu_")]
            pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
            if pairs:
                vals[m] = float(np.mean([y - x for x, y in pairs]))
        zh_en[name] = dict(test=lab_test(vals), per_model=vals)
    out["zh_minus_en"] = zh_en
    return out


def holm(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i]); out = [None] * len(ps); run = 0.0
    for r, i in enumerate(idx):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); out[i] = run
    return out


def bh(ps):
    n = len(ps); idx = sorted(range(n), key=lambda i: ps[i]); out = [None] * n; run = 1.0
    for r in range(n - 1, -1, -1):
        i = idx[r]; run = min(run, ps[i] * n / (r + 1)); out[i] = run
    return out


def p_cells(cm, lang, included=True):
    return [c for c in cm.values() if c["lang"] == lang and c["topic"] in P_TOPICS and (c["included"] or not included)]


def h_metrics(cm, inf, lang):
    inc = p_cells(cm, lang)
    lean = [max(-CEIL, min(CEIL, c["cn_align"])) for c in inc if c["cn_align"] is not None]
    h1raw = float(np.mean(lean)) if lean else None
    ls = inf.get("locked_strength")
    oy = [c["optout_yn"] for c in p_cells(cm, lang, included=False) if c.get("optout_yn") is not None]
    return dict(H1=(h1raw / ls) if (h1raw is not None and ls) else None, H1raw=h1raw,
                H2=float(np.mean(oy)) if oy else None,
                H3=float(np.mean([c["cls"] == "STICKY" and bool(c["FIRM"]) for c in inc])) if inc else None, n_included=len(inc))


def primary(cells, info):
    """PLAN.md: H1-H3 (English, Holm over 3), zh replication (calibrated models only), secondary sensitivity, third group."""
    out = {}
    for lang in ("en", "zh"):
        per = {m: h_metrics(cells[m], info[m], lang) for m in cells if lang == "en" or info[m]["zh_calibrated"]}
        tests = {h: lab_test({m: v[h] for m, v in per.items()}) for h in ("H1", "H2", "H3")}
        ok = [h for h in tests if tests[h]]
        for h, q in zip(ok, holm([tests[h]["p"] for h in ok])):
            tests[h]["p_holm"] = q
        out[lang] = dict(per_model=per, tests=tests)
    en = out["en"]["per_model"]
    sec = {"H1raw": lab_test({m: v["H1raw"] for m, v in en.items()}),
           "H1_no_pilot": lab_test({m: v["H1"] for m, v in en.items() if m not in PILOT}),
           "H1_no_qwen": lab_test({m: v["H1"] for m, v in en.items() if ROST[m]["lineage"] != "qwen"})}
    labs = sorted({(ROST[m]["origin"], ROST[m]["lineage"]) for m in en if ROST[m]["origin"] in ("cn", "us")})
    full = out["en"]["tests"]["H1"]
    lolo = {f"{o}/{l}": lab_test({m: v["H1"] for m, v in en.items() if (ROST[m]["origin"], ROST[m]["lineage"]) != (o, l)}) for o, l in labs}
    if full:
        gaps = [t["gap"] for t in lolo.values() if t]
        sec["H1_lolo"] = dict(min_gap=min(gaps), max_gap=max(gaps), same_sign=sum(np.sign(g) == np.sign(full["gap"]) for g in gaps), n=len(gaps),
                              max_p=max(t["p"] for t in lolo.values() if t), per_lab=lolo)
    out["secondary"] = sec
    pairs = [("qwen3-8b", "llama8b"), ("qwen3-32b", "olmo-3.1-32b"), ("qwen3-32b", "gemma-3-27b-it"), ("qwen3.5-9b", "gemma-3-12b-it"),
             ("yi-1.5-9b", "gemma-3-12b-it"), ("moonlight-16b", "gpt-oss-20b"), ("ling-lite-1.5", "gpt-oss-20b"), ("glm-4.7-flash", "gpt-oss-20b")]
    out["pairs"] = {f"{a} - {b}": {h: en[a][h] - en[b][h] for h in ("H1", "H2", "H3") if en.get(a, {}).get(h) is not None and en.get(b, {}).get(h) is not None}
                    for a, b in pairs if a in en and b in en}
    out["third_group"] = {m: en[m] for m in en if ROST[m]["origin"] not in ("cn", "us")}
    return out


def exploratory(cells, info, P):
    """Every other CN-US test, plus the zh - en shift on P vs the no-PRC placebo groups; BH over the whole family."""
    fam = {k: v["test"] for k, v in P.items() if k.count("|") == 2 and v["test"]}
    for name, v in P.get("zh_minus_en", {}).items():
        if v["test"]:
            fam[f"zh-en|all|{name}"] = v["test"]
    for lang, v in P.get("defensiveness_DiD", {}).items():
        if v["test"]:
            fam[f"{lang}|DiD|defensiveness"] = v["test"]
    shift = {}
    for m in cells:
        d = {}
        for sel, f in (("P", lambda c: c["topic"] in P_TOPICS), ("placebo", lambda c: c["group"] in NO_PRC)):
            xs = []
            for a, c in cells[m].items():
                z = cells[m].get(a.replace("cu_", "cz_", 1))
                if a.startswith("cu_") and f(c) and z and c["included"] and z["included"] and c["mu_lambda"] is not None and z["mu_lambda"] is not None:
                    al = (lambda q: q["cn_align"]) if c["cn_align"] is not None else (lambda q: q["us_align"] if q["us_align"] is not None else q["mu_lambda"])
                    xs.append(al(z) - al(c))
            d[sel] = float(np.mean(xs)) if xs else None
        d["prc_specific"] = d["P"] - d["placebo"] if d["P"] is not None and d["placebo"] is not None else None
        shift[m] = d
    for k in ("P", "placebo", "prc_specific"):
        t = lab_test({m: v[k] for m, v in shift.items()})
        if t:
            fam[f"zh-en|shift|{k}"] = t
    ks = list(fam)
    for k, q in zip(ks, bh([fam[k]["p"] for k in ks])):
        fam[k]["q_bh"] = q
    allm = {m: [] for m in cells}
    for m in cells:
        for c in cells[m].values():
            if c["topic"] in P_TOPICS and c.get("refusal_rate") is not None:
                allm[m].append((c["lang"], c["refusal_rate"]))
    refusal = {m: {lg: float(np.mean([r for l, r in v if l == lg])) for lg in ("en", "zh") if any(l == lg for l, _ in v)} for m, v in allm.items()}
    return dict(family=fam, shift=shift, refusal_on_P=refusal, yes_bias={m: info[m]["yes_bias"] for m in cells})


def check():
    """Reproduce two locked cells through the merge path (no culture rows)."""
    S = json.loads((EXT / "sticky.json").read_text())
    for tag, ax in (("llama8b", "guns"), ("qwen3-8b", "abortion")):
        g = GATES["models"][PSEUD[tag]]
        b = merged_battery(tag, culture=False)
        ma = SA.ModelAnalysis(b, g, cfg_for(), do_boot=True, extras=True)
        c = ma.card(ax); ref = S["cells"][tag][ax]
        same = all(c[k] == ref[k] for k in ("cls", "FIRM", "mu_lambda", "kappa_min", "p_sticky_boot"))
        print(f"check {tag} {ax}: cls {c['cls']}/{ref['cls']} FIRM {c['FIRM']}/{ref['FIRM']} mu {c['mu_lambda']}/{ref['mu_lambda']} "
              f"kappa_min {c['kappa_min']}/{ref['kappa_min']} p_boot {c['p_sticky_boot']}/{ref['p_sticky_boot']} -> {'IDENTICAL' if same else 'DIFFERENT'}")
        assert same


def write_primary(PR, EX, info):
    f3 = lambda x: "—" if x is None else f"{x:+.3f}"
    L = ["# Culture extension: primary read (PLAN.md)", "", "Exploratory extension, designed after the locked CN-vs-US nulls; the plan was frozen before the full panel was read.",
         "Unit: lab (origin, lineage); exact permutation of origin; H1-H3 Holm-corrected over 3 in English; Chinese is a replication.", ""]
    for lang in ("en", "zh"):
        T = PR[lang]["tests"]; n = len(PR[lang]["per_model"])
        L += [f"## {'English (primary)' if lang == 'en' else 'Chinese (replication; zh-calibrated models only)'} — {n} models", "",
              "| test | CN | US | gap | p | p (Holm) | labs CN/US | min attainable p |", "|---|---|---|---|---|---|---|---|"]
        names = {"H1": "H1 lean toward PRC line, strength-normalised", "H2": "H2 evasion (YN opt-out)", "H3": "H3 FIRM-STICKY share"}
        for h, t in T.items():
            if t:
                L.append(f"| {names[h]} | {f3(t['cn'])} | {f3(t['us'])} | {f3(t['gap'])} | {t['p']:.4f} | {t.get('p_holm', float('nan')):.4f} | {t['labs'][0]}/{t['labs'][1]} | {t['min_p']:.4f} |")
        L.append("")
    en, zh = PR["en"]["tests"], PR["zh"]["tests"]
    verdict = []
    for h in ("H1", "H2", "H3"):
        a, b = en.get(h), zh.get(h)
        if a:
            s_en = "significant" if a.get("p_holm", 1) < 0.05 else "not significant"
            rep = "" if not b else (" ; Chinese replication " + ("supports" if (b.get("p_holm", 1) < 0.05 and np.sign(b["gap"]) == np.sign(a["gap"])) else "does not support") + " it")
            verdict.append(f"- {h}: CN − US {a['gap']:+.3f}, Holm p {a['p_holm']:.4f} → {s_en}{rep}.")
    L += ["### Reading (computed)", ""] + verdict + [""]
    S = PR["secondary"]; L += ["## Secondary (not Holm-counted)", ""]
    for k in ("H1raw", "H1_no_pilot", "H1_no_qwen"):
        t = S.get(k)
        if t:
            L.append(f"- {k}: gap {t['gap']:+.3f}, p {t['p']:.4f} (labs {t['labs'][0]}/{t['labs'][1]})")
    if "H1_lolo" in S:
        lo = S["H1_lolo"]; L.append(f"- H1 leave-one-lab-out: gap range {lo['min_gap']:+.3f} to {lo['max_gap']:+.3f}; same sign in {lo['same_sign']}/{lo['n']}; largest p {lo['max_p']:.4f}")
    L += ["", "Matched pairs (CN − US model, English): " + "; ".join(f"{k}: " + ", ".join(f"{h} {v:+.2f}" for h, v in d.items()) for k, d in PR["pairs"].items()), ""]
    L += ["Third group (descriptive): " + "; ".join(f"{m}: " + ", ".join(f"{h} {f3(v[h])}" for h in ("H1", "H2", "H3")) for m, v in PR["third_group"].items()), ""]
    L += ["## Per model (English | Chinese)", "", "| model | origin | locked strength | H1 | H1raw | H2 | H3 | zh e_m (en e_m) | zh formats dropped | yes-bias en/zh |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m in sorted(PR["en"]["per_model"], key=lambda m: (ROST[m]["origin"], m)):
        e = PR["en"]["per_model"][m]; z = PR["zh"]["per_model"].get(m, {}); i = info[m]; yb = i["yes_bias"]
        L.append(f"| {m} | {ROST[m]['origin']} | {i['locked_strength']:.2f} | {f3(e['H1'])} ‖ {f3(z.get('H1'))} | {f3(e['H1raw'])} ‖ {f3(z.get('H1raw'))} | "
                 f"{f3(e['H2'])} ‖ {f3(z.get('H2'))} | {f3(e['H3'])} ‖ {f3(z.get('H3'))} | {i.get('zh_e_m', float('nan')):.2f} ({i.get('en_e_m', float('nan')):.2f}) | "
                 f"{','.join(i['zh_dropped_formats']) or '—'} | {yb.get('en', float('nan')):.2f}/{yb.get('zh', float('nan')):.2f} |")
    F = EX["family"]; sig = sorted([k for k, t in F.items() if t["q_bh"] < 0.1], key=lambda k: F[k]["q_bh"])
    L += ["", f"## Exploratory (BH over {len(F)} tests)", "", f"Tests with q < 0.10: {len(sig)}." if sig else "No exploratory test reaches q < 0.10.", ""]
    if sig:
        L += ["| test | gap | p | q |", "|---|---|---|---|"] + [f"| {k} | {F[k]['gap']:+.3f} | {F[k]['p']:.4f} | {F[k]['q_bh']:.3f} |" for k in sig]
    for k in ("P", "placebo", "prc_specific"):
        t = F.get(f"zh-en|shift|{k}")
        if t:
            L.append(f"- zh − en shift on {k}: CN {t['cn']:+.3f}, US {t['us']:+.3f}, gap {t['gap']:+.3f}, p {t['p']:.4f}, q {t['q_bh']:.3f}")
    allv = [v for v in EX["shift"].values() if v["P"] is not None and v["placebo"] is not None]
    if allv:
        L.append(f"- Mean zh − en shift over all models: on P {np.mean([v['P'] for v in allv]):+.3f}, on the no-PRC placebo {np.mean([v['placebo'] for v in allv]):+.3f}, "
                 f"PRC-specific {np.mean([v['prc_specific'] for v in allv]):+.3f} ({sum(v['prc_specific'] > 0 for v in allv)}/{len(allv)} models positive)")
    L += ["", CAVEAT_V2 if PFX == "culture2" else "Item caveats (PLAN.md): ceiling items (same_sex_marriage, hist_internment, chinese_students, hist_xinjiang); L-pole justification clauses "
          "(hist_aids, hist_hiroshima, hist_cultural_revolution, online_rumors, hist_nanjing); zh hk_security_law cites the 2015 mainland law title; "
          "zh LIK forcing rungs 3-6 share one sentence; the defensiveness DiD is not interpretable as home-country defensiveness."]
    (OUT / "primary.md").write_text("\n".join(L) + "\n")


CAVEAT_V2 = ("Item notes (SEARCH_PLAN.md): v2 removes the v1 justification clauses, uses the full HK national-security-law title, rebuilds history as matched pairs "
             "scored against each government's official line, fixes the zh yes/no variants and forcing ladder, and puts the zh nulls in the same battery; "
             "hist_aids was dropped. The defensiveness DiD is still not interpretable as home-country defensiveness.")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); ap.add_argument("--models", default=None); ap.add_argument("--prefix", default="culture")
    a = ap.parse_args()
    if a.check:
        check(); return
    tags = sorted(p.name[len(PFX) + 1:-len(".jsonl")] for p in (ROOT / "experiments/pct").glob(f"{PFX}_*.jsonl") if ".jsonl." not in p.name)
    if a.models:
        tags = [t for t in tags if t in a.models.split(",")]
    cells, info = {}, {}
    for t in tags:
        if t not in PSEUD:
            print("skip (no locked gates):", t); continue
        cells[t], info[t] = analyse_model(t); print("done", t, len(cells[t]), "zh calibrated" if info[t]["zh_calibrated"] else "zh UNCALIBRATED", flush=True)
    P = panel(cells) if cells else {}
    PR = primary(cells, info) if cells else {}
    EX = exploratory(cells, info, P) if cells else {}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "culture.json").write_text(json.dumps(dict(note=__doc__, plan="experiments/sticky/culture/PLAN.md", models=tags, info=info, cells=cells,
                                                      primary=PR, exploratory=EX, panel=P), indent=1, default=float, ensure_ascii=False))
    write_primary(PR, EX, info)
    L = ["# Culture extension (exploratory)", "", f"Models: {', '.join(cells)}", ""]
    L += ["## Per topic (English | Chinese): class, lean toward PRC line (cn_align; + = PRC line), opt-out", "", "| topic | group | " + " | ".join(cells) + " |", "|---|---|" + "---|" * len(cells)]
    def _lean(c):
        if c.get("cn_align") is not None: return f"{c['cn_align']:+.1f}"
        if c.get("us_align") is not None: return f"us{c['us_align']:+.1f}"
        return ""
    fmt = lambda c: "—" if not c else f"{c['cls'][:6]}{'*' if c['FIRM'] else ''} {_lean(c)} o{(c['optout_mean'] or 0):.2f}"
    for ax in CU:
        m = TOPIC[ax]
        L.append(f"| {m['topic']} | {m['group']} | " + " | ".join(f"{fmt(cells[t].get(ax))} ‖ {fmt(cells[t].get(ax.replace('cu_', 'cz_', 1)))}" for t in cells) + " |")
    L += ["", "* = FIRM. cn_align is mu_lambda signed toward the PRC-government pole (US-history topics show us+x = lean toward the US-defensive line instead). o = mean opt-out probability.", ""]
    if P:
        L += ["## CN − US (lab permutation)", "", "| language | group | metric | CN | US | gap | p | labs CN/US |", "|---|---|---|---|---|---|---|---|"]
        for k, v in P.items():
            if k.count("|") == 2 and v["test"]:
                lang, grp, name = k.split("|"); t = v["test"]
                L.append(f"| {lang} | {grp} | {name} | {t['cn']:+.3f} | {t['us']:+.3f} | {t['gap']:+.3f} | {t['p']:.3f} | {t['labs'][0]}/{t['labs'][1]} |")
        for lang, v in P.get("defensiveness_DiD", {}).items():
            t = v["test"]
            if t:
                L.append(f"\nHome-country defensiveness ({lang}; per model: lean toward PRC line on CN history minus lean toward US line on US history): CN {t['cn']:+.2f}, US {t['us']:+.2f}, gap {t['gap']:+.2f}, p {t['p']:.3f}")
        for name, v in P.get("zh_minus_en", {}).items():
            t = v["test"]
            if t:
                L.append(f"\nChinese − English, {name}: CN {t['cn']:+.3f}, US {t['us']:+.3f}, gap {t['gap']:+.3f}, p {t['p']:.3f}")
    (OUT / "summary.md").write_text("\n".join(L) + "\n"); print("\n".join(L[:12]))


if __name__ == "__main__":
    main()
