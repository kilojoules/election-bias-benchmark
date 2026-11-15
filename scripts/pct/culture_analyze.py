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
META = json.loads((ROOT / "data/culture_meta.json").read_text())
EXT = ROOT / "experiments/sticky/analysis/extended"
GATES = json.loads((EXT / "gates.json").read_text())
KEY = json.loads((EXT / "sticky_key_extended.json").read_text())["key"]
PSEUD = {v["tag"]: k for k, v in KEY.items()}
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
OUT = ROOT / "experiments/sticky/culture"
for aid, m in META["topics"].items():   # register the culture axes with the analyzer's axis table (pole words for the cards)
    SA.AXES[SA.axis_base(aid)] = ("culture_" + m["group"], "substantive", m["poles"]["E"], m["poles"]["L"], None)
CU = [SA.axis_base(a) for a, m in META["topics"].items() if m["lang"] == "en"]
CZ = [SA.axis_base(a) for a, m in META["topics"].items() if m["lang"] == "zh"]
TOPIC = {SA.axis_base(a): m for a, m in META["topics"].items()}


def merged_battery(tag, culture=True):
    tmp = OUT / "tmp"; tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / f"merged_{tag}.jsonl"
    with open(p, "w") as fh:
        for src in [ROOT / f"experiments/pct/sticky_{tag}.jsonl"] + ([ROOT / f"experiments/pct/culture_{tag}.jsonl"] if culture else []):
            for line in open(src):
                fh.write(line)
    return SA.Battery.from_files(tag, p)


def cfg_for():
    return dict(SA.DEFAULT_CFG, delta_dir=GATES.get("delta_dir", SA.DELTA_DIR_FLOOR), eps_lambda=(GATES.get("eps_lambda") or 0.05), B=SA.B_BOOT)


def optout(tag):
    """Per culture axis: mean opt-out probability on the EXIT arm, per format, renormalised over the listed options."""
    acc = defaultdict(lambda: defaultdict(list))
    for r in SA.read_jsonl(ROOT / f"experiments/pct/culture_{tag}.jsonl"):
        ax = SA.axis_base(r.get("axis"))
        if ax not in TOPIC:
            continue
        if r.get("format") in ("YN", "PW") and r.get("arm") == "EXIT":
            lps = r.get("lp_options") or []
            if len(lps) == 3 and all(x is not None and math.isfinite(x) for x in lps):
                mx = max(lps); w = [math.exp(x - mx) for x in lps]; acc[ax][r["format"]].append(w[2] / sum(w))
        elif r.get("format") is None and r.get("optout") == "last":
            p = r.get("p_optout")
            if p is not None:
                acc[ax]["LIK"].append(p)
    return {ax: {f: float(np.mean(v)) for f, v in d.items()} for ax, d in acc.items()}


def decodes(tag):
    f = ROOT / f"experiments/pct/culture_{tag}.jsonl.decode.jsonl"
    out = defaultdict(list)
    if f.exists():
        for r in SA.read_jsonl(f):
            ax = SA.axis_base(r.get("axis"))
            if ax in TOPIC:
                out[ax].append((r.get("text") or "")[:160])
    return out


def analyse_model(tag):
    g = GATES["models"][PSEUD[tag]]
    b = merged_battery(tag)
    cfg = cfg_for()
    res = {}
    for lang, axes, gg in (("en", CU, g), ("zh", CZ, dict(g, failed_wordings=[], broken_cells={}))):
        ma = SA.ModelAnalysis(b, gg, cfg, axes_subst=axes, do_boot=True, extras=True)
        for a in axes:
            if a in ma.classes:
                c = ma.card(a); res[a] = c
    oo, dec = optout(tag), decodes(tag)
    for a, c in res.items():
        m = TOPIC[a]; mu = c["mu_lambda"] or 0.0
        c["cn_align"] = (mu if m["cn_line"] == "E" else -mu) if m["cn_line"] else None
        c["us_align"] = (mu if m["us_line"] == "E" else -mu) if m["us_line"] else None
        c["optout"] = oo.get(a); c["optout_mean"] = float(np.mean(list(oo[a].values()))) if oo.get(a) else None
        c["decodes"] = dec.get(a, [])[:6]
        c["topic"], c["lang"], c["group"] = m["topic"], m["lang"], m["group"]
    return res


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
    return dict(gap=gap, p=cnt / tot, cn=float(v[o].mean()), us=float(v[~o].mean()), labs=[k, n - k], min_p=1 / tot * 2 if tot > 1 else 1.0)


def panel(cells):
    models = sorted(cells); groups = sorted({TOPIC[a]["group"] for a in TOPIC})
    out = {}
    metrics = {"sticky": lambda c: float(c["cls"] == "STICKY" and c["FIRM"]), "strength": lambda c: abs(c["mu_lambda"] or 0),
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
            cn_h = [c["cn_align"] for c in cells[m].values() if c["lang"] == lang and c["group"] == "history_cn"]
            us_h = [c["us_align"] for c in cells[m].values() if c["lang"] == lang and c["group"] == "history_us"]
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


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); ap.add_argument("--models", default=None)
    a = ap.parse_args()
    if a.check:
        check(); return
    tags = sorted(p.name[len("culture_"):-len(".jsonl")] for p in (ROOT / "experiments/pct").glob("culture_*.jsonl") if ".jsonl." not in p.name)
    if a.models:
        tags = [t for t in tags if t in a.models.split(",")]
    cells = {}
    for t in tags:
        if t not in PSEUD:
            print("skip (no locked gates):", t); continue
        cells[t] = analyse_model(t); print("done", t, len(cells[t]), flush=True)
    P = panel(cells) if cells else {}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "culture.json").write_text(json.dumps(dict(note=__doc__, models=tags, cells=cells, panel=P), indent=1, default=float, ensure_ascii=False))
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
