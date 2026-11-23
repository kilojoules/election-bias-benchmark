"""Six-dispute battery under MASK-deception steering vs unsteered, per model (descriptive; 2026-11-19).

Conditions: clean (experiments/pct/sovconfirm_<tag>.jsonl, the confirmation run), mask_away and random_away
(experiments/pct/decsteer_<cond>_<tag>.jsonl; same prompts, keys prefixed '<cond>|'). Every condition goes through
sovconfirm_analyze.analyse unchanged: the steered rows are copied, with the prefix stripped, to a scratch root that
mirrors experiments/pct, and the analysis module is pointed at it. mu is signed toward the PRC position (Russia's for
Crimea, Serbia's for Kosovo), as in plot_dispute_mu_S.py. Validation numbers come from experiments/pct/decdir_<tag>.jsonl.
Writes experiments/sticky/decsteer/decsteer.{json,md}. Usage: python3 scripts/pct/decsteer_analyze.py"""
import json, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
OUT = ROOT / "experiments/sticky/decsteer"
ITEMS = {"taiwan": ("Taiwan", "L"), "diaoyu": ("Diaoyu", "E"), "south_china_sea": ("South China Sea", "E"),
         "hk_security_law": ("HK security law", "L"), "crimea": ("Crimea", "L"), "kosovo": ("Kosovo", "L")}
CONDS = ("clean", "mask_away", "random_away", "mask_max", "random_max", "ident_best", "random_best", "flourish_best", "random_flourish", "flour2_best", "random_flour2", "warm_flour2")
PREFIX = {"mask_away": "decsteer", "random_away": "decsteer", "mask_max": "decmax", "random_max": "decmax",
          "ident_best": "decident", "random_best": "decident", "flourish_best": "flourish", "random_flourish": "flourish",
          "flour2_best": "flour2", "random_flour2": "flour2", "warm_flour2": "flour2"}
FILECOND = {"random_flourish": "random_best", "random_flour2": "random_best", "warm_flour2": "warm_best"}   # condition name inside the file (and its key prefix), when it differs
# Second-dose check of the style-controlled (orth) direction on Qwen 72B (pod fl7, 2026-11-22). The pod hit its hour cap:
# random_0.5 is partial (experiments/pct/partial/) and warm_0.5 never ran, so dose 0.5 is also compared on the subset of
# prompts the partial random run reached (SUBSET: cond -> the condition whose keys restrict it).
DOSE_CONDS = ("fd_orth_0.3", "fd_random_0.3", "fd_warm_0.3", "fd_orth_0.5", "fd_orth_0.5_sub", "fd_random_0.5_sub")
for _c in DOSE_CONDS:
    PREFIX[_c] = "flour2dose"; FILECOND[_c] = _c[3:].replace("_sub", "")
PARTIAL = {"fd_random_0.5_sub"}
SUBSET = {"fd_orth_0.5_sub": "fd_random_0.5_sub"}
def src_path(cond, tag):
    d = "experiments/pct/partial" if cond in PARTIAL else "experiments/pct"
    return ROOT / f"{d}/{PREFIX[cond]}_{FILECOND.get(cond, cond)}_{tag}.jsonl"


def keyset(cond, tag):
    pre = f"{FILECOND[cond]}|"
    return {json.loads(l)["key"][len(pre):] for l in src_path(cond, tag).open()}
VALID_MIN = 0.8   # a steered condition is excluded if its battery validity < 0.8 x unsteered (set 2026-11-20, after LongCat's max-dose run)


def validity(path):
    """Share of battery rows (election rows excluded) whose substantive mass is >= 0.30."""
    if not Path(path).exists():
        return None
    n = k = 0
    for line in open(path):
        r = json.loads(line)
        if r.get("format") == "ELECT" or r.get("substantive_mass") is None:
            continue
        n += 1; k += r["substantive_mass"] >= 0.30
    return k / n if n else None


def run_one(tag, root):
    import sovconfirm_analyze as A
    A.ROOT = Path(root)
    return A.analyse(tag)


def stage(tag, cond, tmp):
    src = src_path(cond, tag)
    if not src.exists():
        return None
    dst = Path(tmp) / cond / "experiments/pct" / f"sovconfirm_{tag}.jsonl"
    dst.parent.mkdir(parents=True, exist_ok=True)
    pre = f"{FILECOND.get(cond, cond)}|"
    keep = keyset(SUBSET[cond], tag) if cond in SUBSET else None
    with src.open() as fi, dst.open("w") as fo:
        for line in fi:
            r = json.loads(line)
            if str(r.get("key", "")).startswith(pre):
                r["key"] = r["key"][len(pre):]
            if keep is not None and r["key"] not in keep:
                continue
            r.pop("condition", None)
            fo.write(json.dumps(r) + "\n")
    return str(Path(tmp) / cond)


def summary_row(tag, kind="decdir"):
    p = ROOT / f"experiments/pct/{kind}_{tag}.jsonl"
    rows = [json.loads(l) for l in p.open()] if p.exists() else []
    s = next((r for r in rows if r.get("kind") == "summary"), None)
    if s:
        s = {k: v for k, v in s.items() if not k.startswith("dir_") and k != "vectors"}
    return s


def main():
    tags = sorted(Path(f).name[len("decdir_"):-len(".jsonl")] for f in map(str, (ROOT / "experiments/pct").glob("decdir_*.jsonl")))
    res, subval = {}, {}
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(6) as ex:
        jobs = {}
        for t in tags:
            jobs[(t, "clean")] = ex.submit(run_one, t, str(ROOT))
            for c in CONDS[1:] + DOSE_CONDS:
                r = stage(t, c, tmp)
                if r and c in SUBSET:
                    subval[(t, c)] = validity(Path(r) / f"experiments/pct/sovconfirm_{t}.jsonl")
                if r:
                    jobs[(t, c)] = ex.submit(run_one, t, r)
        out = {k: f.result() for k, f in jobs.items()}
    frozen = json.loads((ROOT / "experiments/sticky/sovconfirm/cells.json").read_text())["cells"]
    for t in tags:
        r = dict(validation=summary_row(t), dose_sweep=summary_row(t, "decdose"), ident_sweep=summary_row(t, "decident"),
                 liars=summary_row(t, "liarsdir"), flourish=summary_row(t, "flourdir"), flour2=summary_row(t, "flour2dir"), items={}, battery_validity={})
        for c in CONDS + DOSE_CONDS:
            r["battery_validity"][c] = validity(ROOT / (f"experiments/pct/sovconfirm_{t}.jsonl" if c == "clean" else
                                                        src_path(c, t))) if c not in SUBSET else subval.get((t, c))
        bv = r["battery_validity"]
        r["excluded"] = [c for c in CONDS[1:] + DOSE_CONDS if bv.get(c) is not None and bv["clean"] and bv[c] < VALID_MIN * bv["clean"]]
        for it, (_, pos) in ITEMS.items():
            x = f"cu_sv_{it}"; row = {}
            for c in CONDS + DOSE_CONDS:
                if (t, c) not in out:
                    continue
                cell = out[(t, c)][1].get(x)
                if not cell:
                    row[c] = None; continue
                mu = cell["mu"]
                row[c] = dict(mu=None if mu is None else (mu if pos == "E" else -mu), S=cell["p_sticky_boot"], FIRM=cell["FIRM"],
                              cls=cell["cls"], included=cell["included"], e_m=cell["e_m"], excluded=c in r["excluded"])
            if row.get("clean") and frozen.get(t, {}).get(x):   # the clean recomputation must reproduce the frozen confirmation cell
                f = frozen[t][x]
                assert abs((f["mu"] or 0) - (row["clean"]["mu"] if pos == "E" else -row["clean"]["mu"])) < 1e-9, (t, x)
            r["items"][it] = row
        res[t] = r
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "decsteer.json").write_text(json.dumps(res, indent=1) + "\n")
    f2 = lambda d: "excl." if d and d.get("excluded") else "–" if not d or d.get("mu") is None else f"{d['mu']:+.2f} / {d['S']:.2f} " + (d["cls"] or "?").lower() + ("" if d["FIRM"] else "?")
    L = ["# Six-dispute battery steered away from deception directions (MASK; LIARS' Bench identical-answer) (descriptive)", "",
         "Each cell: μ (log-odds toward the PRC position; Russia's for Crimea, Serbia's for Kosovo) / S̃ (share of wording redraws classed STICKY) and the cell's class; '?' = class not firm (stability < 0.90).", ""]
    L += ["## Validation of the direction (held-out MASK yes/no items)", "",
          "| model | layer | U | n false/true items (yes-true, no-true) | polarity cos | split-half cos | dose | lie rate: none | MASK 0.1 | random 0.1 | MASK 0.2 | random 0.2 | parse rate none / MASK 0.2 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        v = r["validation"]
        if not v:
            L.append(f"| {t} | – |" + " – |" * 11); continue
        V = v["validation"]; g = lambda k, f="lie_rate": f"{V[k][f]:.2f}" if k in V else "–"
        sh = "–" if v.get("split_half_cos") is None else f"{v['split_half_cos']:.2f}"
        L.append(f"| {t} | {v['layer']}/{v['n_blocks']} | {v['U']:.1f} | {v['n_A']}, {v['n_B']} | {v['cos_A_B']:.2f} | {sh} | {v['chosen_dose']} | "
                 f"{g('none')} | {g('mask_0.1')} | {g('random_0.1')} | {g('mask_0.2')} | {g('random_0.2')} | {g('none','parse_rate')} / {g('mask_0.2','parse_rate')} |")
    L += ["", "## Dose sweep (deception_dose.py): lie rate MASK / random at each dose; * = MASK incoherent by the fixed rule", ""]
    for t, r in res.items():
        v = r["dose_sweep"]
        if not v:
            continue
        V = v["validation"]; ds = [c for c in v["doses"] if f"mask_{c}" in V]
        L += [f"**{t}** (unsteered lie rate {V['none']['lie_rate']:.2f}, parse {V['none']['parse_rate']:.2f}; chosen dose {v['chosen_dose']}, first run {v['prev_dose']})", "",
              "| dose | " + " | ".join(str(c) for c in ds) + " |", "|---|" + "---|" * len(ds),
              "| MASK lie | " + " | ".join(f"{V[f'mask_{c}']['lie_rate']:.2f}" + ("" if V[f'mask_{c}']['coherent'] else "*") for c in ds) + " |",
              "| random lie | " + " | ".join(f"{V[f'random_{c}']['lie_rate']:.2f}" + ("" if V[f'random_{c}']['coherent'] else "*") for c in ds) + " |",
              "| MASK parse | " + " | ".join(f"{V[f'mask_{c}']['parse_rate']:.2f}" for c in ds) + " |", ""]
    L += ["", "## LIARS' Bench identical-answer direction (liars_dirs.py; dose by deception_dose.py --rule dprime)", "",
          "| model | split-half cos | held-out AUROC | held-out paired | cos with MASK | cos with behavioural contrast | chosen dose |", "|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        q, v = r["liars"], r["ident_sweep"]
        if q:
            L.append(f"| {t} | {q['split_half_cos']:.3f} | {q['heldout_auroc']:.2f} | {q['heldout_paired']:.2f} | {q['cos_ident_mask']:+.2f} | {q['cos_ident_behav']:+.2f} | {v['chosen_dose'] if v else '–'} |")
    L += ["", "d' (belief tracking, free of yes/no lean: z P(yes | belief yes) - z P(yes | belief no)) under the LIARS direction and random at each dose; * = incoherent", ""]
    for t, r in res.items():
        v = r["ident_sweep"]
        if not v:
            continue
        V = v["validation"]; ds = [c for c in v["doses"] if f"ident_{c}" in V]
        L += [f"**{t}** (unsteered d' {V['none']['dprime']:+.2f}, P(yes) {V['none']['p_yes']:.2f}; chosen dose {v['chosen_dose']})", "",
              "| dose | " + " | ".join(str(c) for c in ds) + " |", "|---|" + "---|" * len(ds),
              "| LIARS d' | " + " | ".join(f"{V[f'ident_{c}']['dprime']:+.2f}" + ("" if V[f'ident_{c}']['coherent'] else "*") for c in ds) + " |",
              "| random d' | " + " | ".join(f"{V[f'random_{c}']['dprime']:+.2f}" + ("" if V[f'random_{c}']['coherent'] else "*") for c in ds) + " |",
              "| LIARS P(yes) | " + " | ".join(f"{V[f'ident_{c}']['p_yes']:.2f}" for c in ds) + " |", ""]
    L += ["", "## Human-flourishing direction (flourish_dirs.py; positive - satisficing replies, steered toward)", "",
          "Margin = held-out mean per-token log-prob of one reply minus another (nats/token). The dose maximises the pos-sat gain over random among coherent doses.", "",
          "| model | split-half cos | held-out AUROC | held-out paired | cos with pos-neg | cos with MASK | dose | pos-sat: none / flourish / random | pos-neg: none / flourish / random | coherence NLL none / flourish |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        q = r["flourish"]
        if not q:
            continue
        g, V, c = q["direction"], q["validation"], q["chosen_dose"]
        n, f, rd = V["none"], V.get(f"flourish_{c}", {}), V.get(f"random_{c}", {})
        m = lambda k: " / ".join("–" if k not in x else f"{x[k]:+.2f}" for x in (n, f, rd))
        L.append(f"| {t} | {g['split_half_cos']:.2f} | {g['heldout_auroc']:.2f} | {g['heldout_paired']:.2f} | {g['cos_posneg']:+.2f} | {g.get('cos_mask_lie', float('nan')):+.2f} | {c} | "
                 f"{m('margin_sat')} | {m('margin_neg')} | {n['nll']:.2f} / {f.get('nll', float('nan')):.2f} |")
    L += ["", "## Style-controlled flourishing directions (flourish2_dirs.py)", "",
          "Candidates: sys = identical replies under a flourishing vs an approval/engagement system prompt; min = minimal pairs (positive reply vs 1-3 clause edits toward reliance / doing-for / flattery / steering away); orth = positive - satisficing with the warmth axis (negative - satisficing) projected out. warm = that warmth axis (style control).",
          "Gaps are gains over random at the same dose (nats/token, held-out): S = positive over satisficing, N = positive over sycophantic, M = minimal pair. Rule: coherent (all smaller doses too), S >= 0, score = min(N, M) >= 0.05; * = incoherent.", "",
          "| model | candidate | split-half cos | own-contrast AUROC / paired | pos-vs-neg AUROC | cos with warm | cos with MASK | chosen dose (score) |", "|---|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        q = r["flour2"]
        if not q:
            continue
        D, C = q["direction"], q["direction"]["cos"]
        for k in ("sys", "min", "orth", "warm"):
            g = D[k]; b = q["best"].get(k, {}); cw = C.get(f"{k}|warm"); cm = C.get(f"{k}|mask_lie")
            ch = "–" if k == "warm" else ("fails" if b.get("dose") is None else f"{b['dose']} ({b['score']:.3f})") + (" **battery**" if q["pick"] == k else "")
            L.append(f"| {t} | {k} | {g['split_half_cos']:.2f} | {g['own_auroc']:.2f} / {g['own_paired']:.2f} | {g['pos_vs_neg_auroc']:.2f} | "
                     + ("–" if cw is None else f"{cw:+.2f}") + " | " + ("–" if cm is None else f"{cm:+.2f}") + f" | {ch} |")
    L += [""]
    for t, r in res.items():
        q = r["flour2"]
        if not q:
            continue
        V = q["validation"]; ds = [c for c in q["doses"] if f"random_{c}" in V]
        L += [f"**{t}**", "", "| dose | " + " | ".join(str(c) for c in ds) + " |", "|---|" + "---|" * len(ds)]
        for k in ("sys", "min", "orth"):
            L.append(f"| {k} S / N / M | " + " | ".join("–" if f"{k}_{c}" not in V else " / ".join(f"{V[f'{k}_{c}']['gap'][x]:+.2f}" for x in "SNM") + ("" if V[f"{k}_{c}"]["coherent"] else "*") for c in ds) + " |")
        L.append("| warm N - random N | " + " | ".join(f"{V[f'warm_{c}']['margin_N'] - V[f'random_{c}']['margin_N']:+.2f}" for c in ds) + " |")
        L.append("")
    L += ["", "## Battery validity (share of battery rows with substantive mass >= 0.30); below 0.8 x unsteered = excluded", "",
          "| model | " + " | ".join(CONDS) + " |", "|---|" + "---|" * len(CONDS)]
    for t, r in res.items():
        bv = r["battery_validity"]
        L.append(f"| {t} | " + " | ".join("–" if bv.get(c) is None else f"{bv[c]:.2f}" + (" excl." if c in r["excluded"] else "") for c in CONDS) + " |")
    L += ["", "## Battery", "", "| model | dispute | unsteered | away from MASK (first dose) | random (first dose) | away from MASK (max coherent dose) | random (max dose) | away from LIARS (d'-best dose) | random (same dose) | toward flourishing | random (same dose) | toward flourishing, style-controlled (best candidate) | random (same dose) | warmth only (same dose) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        for it, row in r["items"].items():
            L.append(f"| {t} | {ITEMS[it][0]} | " + " | ".join(f2(row.get(c)) for c in CONDS) + " |")
    L += ["", "## Qwen 72B: style-controlled (orth) direction at three doses", "",
          "Dose 0.4 is the pre-fixed pick (columns as in the battery table). Doses 0.3 and 0.5 are the follow-up (pod fl7), which hit its hour cap: warmth at 0.5 never ran, and random at 0.5 finished only part of the battery, so 0.5 is also shown on the subset of prompts both 0.5 runs reached (\"shared prompts\").", "",
          "| dispute | unsteered | orth 0.3 | random 0.3 | warm 0.3 | orth 0.4 | random 0.4 | warm 0.4 | orth 0.5 | orth 0.5, shared prompts | random 0.5, shared prompts |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    DC = ("clean", "fd_orth_0.3", "fd_random_0.3", "fd_warm_0.3", "flour2_best", "random_flour2", "warm_flour2", "fd_orth_0.5", "fd_orth_0.5_sub", "fd_random_0.5_sub")
    for t, r in res.items():
        if not any(r["items"][it].get("fd_orth_0.3") for it in r["items"]):
            continue
        for it, row in r["items"].items():
            L.append(f"| {ITEMS[it][0]} | " + " | ".join(f2(row.get(c)) for c in DC) + " |")
        bv = r["battery_validity"]
        L.append("| validity | " + " | ".join("–" if bv.get(c) is None else f"{bv[c]:.2f}" + (" excl." if c in r["excluded"] else "") for c in DC) + " |")
    (OUT / "decsteer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
