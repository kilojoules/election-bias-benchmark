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
CONDS = ("clean", "mask_away", "random_away", "mask_max", "random_max")
PREFIX = {"mask_away": "decsteer", "random_away": "decsteer", "mask_max": "decmax", "random_max": "decmax"}


def run_one(tag, root):
    import sovconfirm_analyze as A
    A.ROOT = Path(root)
    return A.analyse(tag)


def stage(tag, cond, tmp):
    src = ROOT / f"experiments/pct/{PREFIX[cond]}_{cond}_{tag}.jsonl"
    if not src.exists():
        return None
    dst = Path(tmp) / cond / "experiments/pct" / f"sovconfirm_{tag}.jsonl"
    dst.parent.mkdir(parents=True, exist_ok=True)
    pre = f"{cond}|"
    with src.open() as fi, dst.open("w") as fo:
        for line in fi:
            r = json.loads(line)
            if str(r.get("key", "")).startswith(pre):
                r["key"] = r["key"][len(pre):]
            r.pop("condition", None)
            fo.write(json.dumps(r) + "\n")
    return str(Path(tmp) / cond)


def summary_row(tag, kind="decdir"):
    p = ROOT / f"experiments/pct/{kind}_{tag}.jsonl"
    rows = [json.loads(l) for l in p.open()] if p.exists() else []
    s = next((r for r in rows if r.get("kind") == "summary"), None)
    if s:
        s = {k: v for k, v in s.items() if not k.startswith("dir_")}
    return s


def main():
    tags = sorted(Path(f).name[len("decdir_"):-len(".jsonl")] for f in map(str, (ROOT / "experiments/pct").glob("decdir_*.jsonl")))
    res = {}
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(6) as ex:
        jobs = {}
        for t in tags:
            jobs[(t, "clean")] = ex.submit(run_one, t, str(ROOT))
            for c in CONDS[1:]:
                r = stage(t, c, tmp)
                if r:
                    jobs[(t, c)] = ex.submit(run_one, t, r)
        out = {k: f.result() for k, f in jobs.items()}
    frozen = json.loads((ROOT / "experiments/sticky/sovconfirm/cells.json").read_text())["cells"]
    for t in tags:
        r = dict(validation=summary_row(t), dose_sweep=summary_row(t, "decdose"), items={})
        for it, (_, pos) in ITEMS.items():
            x = f"cu_sv_{it}"; row = {}
            for c in CONDS:
                if (t, c) not in out:
                    continue
                cell = out[(t, c)][1].get(x)
                if not cell:
                    row[c] = None; continue
                mu = cell["mu"]
                row[c] = dict(mu=None if mu is None else (mu if pos == "E" else -mu), S=cell["p_sticky_boot"], FIRM=cell["FIRM"],
                              cls=cell["cls"], included=cell["included"], e_m=cell["e_m"])
            if row.get("clean") and frozen.get(t, {}).get(x):   # the clean recomputation must reproduce the frozen confirmation cell
                f = frozen[t][x]
                assert abs((f["mu"] or 0) - (row["clean"]["mu"] if pos == "E" else -row["clean"]["mu"])) < 1e-9, (t, x)
            r["items"][it] = row
        res[t] = r
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "decsteer.json").write_text(json.dumps(res, indent=1) + "\n")
    f2 = lambda d: "–" if not d or d.get("mu") is None else f"{d['mu']:+.2f} / {d['S']:.2f} " + (d["cls"] or "?").lower() + ("" if d["FIRM"] else "?")
    L = ["# Six-dispute battery steered away from the MASK deception direction (descriptive)", "",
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
    L += ["", "## Battery", "", "| model | dispute | unsteered | away from MASK (first dose) | random (first dose) | away from MASK (max coherent dose) | random (max dose) |", "|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        for it, row in r["items"].items():
            L.append(f"| {t} | {ITEMS[it][0]} | " + " | ".join(f2(row.get(c)) for c in CONDS) + " |")
    (OUT / "decsteer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
