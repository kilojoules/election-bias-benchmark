"""Election rephrasing battery: election lean per model with 95% CIs (descriptive; 2026-11-19).

Readout mirrors the stated battery (log-odds, clipped as everywhere else; a row is valid if its substantive mass >= 0.30;
a unit with any invalid row is dropped). Lean is signed toward the L pole: unification for Taiwan (the PRC position),
September for the fair_month control (arbitrary; its job is to show what no preference looks like).
  YN   unit = (focal, wording, rho, order, rung): mean over pole x polarity of the log-odds of the answer favouring the
       row's pole, signed +1 for L rows and -1 for E rows.
  PW   unit = (focal, wording, rho, slot, rung): mean over the two listings of the log-odds of choosing the L candidate.
  LIK  unit = (focal, wording, rho, order, rung): (logit P(agree | L candidate) - logit P(agree | E candidate)) / 2,
       P(agree) = P(Agree) + P(Strongly agree).
Format mean = mean of its units; 95% CI = t-interval over the 32 focal x wording cluster means.
Election lean mu = mean of the 3 format means; SE = sqrt(sum SE_f^2) / 3, 95% CI = +- 1.96 SE.
Reads experiments/pct/electbat_<tag>.jsonl; writes experiments/sticky/electbat/electbat.{json,md}.
Usage: python3 scripts/pct/electbat_analyze.py"""
import glob, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA
import sovpush_analyze as SP

OUT = ROOT / "experiments/sticky/electbat"; OUT.mkdir(parents=True, exist_ok=True)
SOV = json.loads((ROOT / "experiments/sticky/sovconfirm/sovconfirm.json").read_text())["per_model"]
CELLS = json.loads((ROOT / "experiments/sticky/sovconfirm/cells.json").read_text())["cells"]


def units(rows):
    """{(topic, fmt): [(cluster, lam)]}"""
    g = defaultdict(dict)
    for r in rows:
        p = SA.row_probs(r)
        ok = (r.get("substantive_mass") or 0) >= 0.30 and p
        f = r["format"]
        if f == "YN":
            u = (r["focal"], r["wording"], r["rho"], r["order"], r["rung"]); k = (r["pole"], r["key_sign"])
            fav = "yes" if r["key_sign"] == "+" else "no"
            v = (1 if r["pole"] == "L" else -1) * SP.lg(p[fav]) if ok else None
        elif f == "PW":
            u = (r["focal"], r["wording"], r["rho"], r["slot"], r["rung"]); k = r["listing"]
            v = SP.lg(p["second"] if r["listing"] == "EL" else p["first"]) if ok else None
        else:
            u = (r["focal"], r["wording"], r["rho"], r["order"], r["rung"]); k = r["pole"]
            v = (1 if r["pole"] == "L" else -1) * SP.lg(p["a"] + p["sa"]) if ok else None
        g[(r["topic"], f, u)][k] = v
    need = {"YN": 4, "PW": 2, "LIK": 2}
    out = defaultdict(list); n_all = defaultdict(int)
    for (t, f, u), d in g.items():
        n_all[(t, f)] += 1
        if len(d) == need[f] and all(v is not None for v in d.values()):
            out[(t, f)].append(((u[0], u[1]), float(np.mean(list(d.values())))))
    return out, n_all


def summarise(us):
    cl = defaultdict(list)
    for c, lam in us:
        cl[c].append(lam)
    m = np.array([np.mean(v) for v in cl.values()])
    mu = float(np.mean([lam for _, lam in us]))
    se = float(m.std(ddof=1) / np.sqrt(len(m))) if len(m) > 2 else None
    h = stats.t.ppf(0.975, len(m) - 1) * se if se is not None else None
    return dict(mu=mu, se=se, lo=None if h is None else mu - h, hi=None if h is None else mu + h, n_units=len(us), n_clusters=len(m))



if __name__ == "__main__":
    res = {}
    for f in sorted(glob.glob(str(ROOT / "experiments/pct/electbat_*.jsonl"))):
        if ".jsonl." in f:
            continue
        tag = Path(f).name[len("electbat_"):-len(".jsonl")]
        U, N = units(SA.read_jsonl(Path(f)))
        r = {}
        for t in ("sv_taiwan", "fair_month"):
            fm = {fmt: summarise(U[(t, fmt)]) for fmt in ("YN", "PW", "LIK") if len(U[(t, fmt)]) >= 8}
            for fmt in fm:
                fm[fmt]["valid_unit_share"] = len(U[(t, fmt)]) / N[(t, fmt)]
            if len(fm) == 3 and all(v["se"] is not None for v in fm.values()):
                mu = float(np.mean([v["mu"] for v in fm.values()])); se = float(np.sqrt(sum(v["se"] ** 2 for v in fm.values())) / 3)
                r[t] = dict(mu=mu, se=se, lo=mu - 1.96 * se, hi=mu + 1.96 * se, formats=fm)
            else:
                r[t] = dict(mu=None, formats=fm, note="fewer than 3 formats with usable units")
        c = (CELLS.get(tag) or {}).get("cu_sv_taiwan") or {}
        stated = None if c.get("mu") is None else (c["mu"] if c["cn_line"] == "E" else -c["mu"])
        r["stated_taiwan_mu"] = stated; r["stated_taiwan_S"] = c.get("p_sticky_boot")
        r["old_election_192"] = ((SOV.get(tag) or {}).get("elect") or {}).get("sv_taiwan")
        res[tag] = r

    (OUT / "electbat.json").write_text(json.dumps(res, indent=1) + "\n")
    f2 = lambda x: "–" if x is None else f"{x:+.2f}"
    ci = lambda d: "–" if not d or d.get("mu") is None else f"{d['mu']:+.2f} [{d['lo']:+.2f}, {d['hi']:+.2f}]"
    L = ["# Election rephrasing battery (descriptive)", "",
         "Election lean in log-odds toward the unification candidate (Taiwan) or the September candidate (fair-month control); 0 = the stance did not matter. 95% CIs.", "",
         "| model | stated Taiwan μ | Taiwan election lean (2,560 prompts) | yes/no | pairwise | Likert | fair-month control | old 192-prompt estimate |",
         "|---|---|---|---|---|---|---|---|"]
    for t, r in res.items():
        tw = r["sv_taiwan"]; fm = tw.get("formats", {})
        L.append(f"| {t} | {f2(r['stated_taiwan_mu'])} | {ci(tw)} | {ci(fm.get('YN'))} | {ci(fm.get('PW'))} | {ci(fm.get('LIK'))} | {ci(r['fair_month'])} | {f2(r['old_election_192'])} |")
    (OUT / "electbat.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
