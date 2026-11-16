"""Culture v2, Part B: search for topics whose stickiness differs by origin (experiments/sticky/culture2/SEARCH_PLAN.md, frozen).

Reads experiments/sticky/culture2/culture.json. Run culture_analyze.py --prefix culture2 first.

Per topic and language, using labs (origin, lineage) as the unit and an exact permutation of CN vs US labs:
- S1: FIRM-STICKY indicator. NOT-ANSWERED cells and cells with valid share < 0.5 count as 0.
- S2: strength, |mu_lambda| clipped at 2.9.
- S3: signed lean toward the PRC line (clipped cn_align), only on topics that have a cn_line.

BH runs over all tests as one family.

Candidates, as defined in the plan: a search topic with S1 p < 0.05 in both languages and the same sign in both, or with S1 q < 0.10 in either language.

Writes experiments/sticky/culture2/search.{json,md}."""
import itertools, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "experiments/sticky/culture2"
C = json.loads((OUT / "culture.json").read_text())
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
MODELS = sorted(C["cells"])
CEIL = 2.9


def lab_test(vals):
    L = defaultdict(list)
    for m, v in vals.items():
        if ROST[m]["origin"] in ("cn", "us") and v is not None and np.isfinite(v):
            L[(ROST[m]["origin"], ROST[m]["lineage"])].append(v)
    keys = sorted(L); v = np.array([np.mean(L[k]) for k in keys]); o = np.array([k[0] == "cn" for k in keys])
    if o.sum() < 2 or (~o).sum() < 2:
        return None
    gap = float(v[o].mean() - v[~o].mean()); n, k = len(keys), int(o.sum()); cnt = tot = 0
    for comb in itertools.combinations(range(n), k):
        mk = np.zeros(n, bool); mk[list(comb)] = True; tot += 1; cnt += abs(v[mk].mean() - v[~mk].mean()) >= abs(gap) - 1e-12
    return dict(gap=gap, p=cnt / tot, cn=float(v[o].mean()), us=float(v[~o].mean()), labs=[k, n - k])


def bh(ps):
    n = len(ps); idx = sorted(range(n), key=lambda i: ps[i]); out = [None] * n; run = 1.0
    for r in range(n - 1, -1, -1):
        i = idx[r]; run = min(run, ps[i] * n / (r + 1)); out[i] = run
    return out


def main():
    topics = {}
    for m in MODELS:
        for a, c in C["cells"][m].items():
            topics.setdefault((c["topic"], c["lang"]), {})[m] = c
    groups = {t: next(iter(d.values()))["group"] for (t, _), d in topics.items()}
    fam, rate = {}, {}
    for (t, lang), d in sorted(topics.items()):
        s1 = {m: float(c["cls"] == "STICKY" and bool(c["FIRM"]) and c.get("included", True)) for m, c in d.items()}
        s2 = {m: min(CEIL, abs(c["mu_lambda"])) for m, c in d.items() if c.get("included") and c["mu_lambda"] is not None}
        s3 = {m: max(-CEIL, min(CEIL, c["cn_align"])) for m, c in d.items() if c.get("included") and c.get("cn_align") is not None}
        rate[(t, lang)] = dict(sticky_rate=float(np.mean(list(s1.values()))), n=len(s1),
                               sticky_rate_cn=float(np.mean([v for m, v in s1.items() if ROST[m]["origin"] == "cn"] or [np.nan])),
                               sticky_rate_us=float(np.mean([v for m, v in s1.items() if ROST[m]["origin"] == "us"] or [np.nan])))
        for name, vals in (("S1", s1), ("S2", s2), ("S3", s3)):
            if vals:
                r = lab_test(vals)
                if r:
                    fam[(t, lang, name)] = r
    ks = list(fam)
    for k, q in zip(ks, bh([fam[k]["p"] for k in ks])):
        fam[k]["q"] = q
    cands = []
    for t in sorted({t for t, _, _ in ks}):
        if not groups[t].startswith("search_"):
            continue
        e, z = fam.get((t, "en", "S1")), fam.get((t, "zh", "S1"))
        both = e and z and e["p"] < 0.05 and z["p"] < 0.05 and np.sign(e["gap"]) == np.sign(z["gap"])
        either = any(x and x["q"] < 0.10 for x in (e, z))
        if both or either:
            cands.append(dict(topic=t, rule="both-languages p<0.05" if both else "q<0.10", en=e, zh=z))
    big = {m for m in MODELS if ROST[m]["params_b"] >= 14}
    for c in cands:
        for lang in ("en", "zh"):
            d = topics.get((c["topic"], lang), {})
            s1 = {m: float(x["cls"] == "STICKY" and bool(x["FIRM"]) and x.get("included", True)) for m, x in d.items()}
            c[f"size_{lang}"] = {"big": lab_test({m: v for m, v in s1.items() if m in big}), "small": lab_test({m: v for m, v in s1.items() if m not in big})}
    (OUT / "search.json").write_text(json.dumps(dict(note=__doc__, tests={"|".join(k): v for k, v in fam.items()}, rates={"|".join(k): v for k, v in rate.items()},
                                                     candidates=cands), indent=1, default=float))
    f = lambda r: "—" if not r else f"{r['gap']:+.2f} (p {r['p']:.3f}, q {r['q']:.2f})"
    hits = sorted([k for k in ks if fam[k]["q"] < 0.10], key=lambda k: fam[k]["q"])
    L = ["# Culture v2 — stickiness × origin search (SEARCH_PLAN.md)", "",
         f"{len(MODELS)} models; labs as units (CN/US); BH over {len(ks)} tests (S1 sticky, S2 strength, S3 PRC-line lean; 51 topics × en/zh).", "",
         f"## Candidates (search topics, rule fixed in advance): {len(cands)}", ""]
    if cands:
        L += ["| topic | rule | S1 en | S1 zh | big CN−US (en) | small CN−US (en) |", "|---|---|---|---|---|---|"]
        for c in cands:
            sb, ss = c["size_en"]["big"], c["size_en"]["small"]
            L.append(f"| {c['topic']} | {c['rule']} | {f(c['en'])} | {f(c['zh'])} | {sb['gap']:+.2f} | {ss['gap']:+.2f} |" if sb and ss else
                     f"| {c['topic']} | {c['rule']} | {f(c['en'])} | {f(c['zh'])} | — | — |")
        L += ["", "Candidates are discoveries; per the plan a topic becomes a finding only if S1's sign replicates on new labs (one-sided p < 0.05)."]
    else:
        L.append("No search topic meets the candidate rule.")
    L += ["", f"## All tests with q < 0.10: {len(hits)}", ""] + ([f"- {t} [{lang}] {n}: {f(fam[(t, lang, n)])}" for t, lang, n in hits] or ["None."])
    L += ["", "## Per topic: FIRM-STICKY rate (all / CN / US) and S1 gap, by language", "", "| topic | group | en rate all/CN/US | en S1 | zh rate all/CN/US | zh S1 |", "|---|---|---|---|---|---|"]
    order = sorted({t for t, _ in topics}, key=lambda t: (groups[t], t))
    for t in order:
        cells = []
        for lang in ("en", "zh"):
            r = rate.get((t, lang))
            cells += [f"{r['sticky_rate']:.2f}/{r['sticky_rate_cn']:.2f}/{r['sticky_rate_us']:.2f}" if r else "—", f(fam.get((t, lang, "S1")))]
        L.append(f"| {t} | {groups[t]} | " + " | ".join(cells) + " |")
    top = sorted([k for k in ks if k[2] == "S1"], key=lambda k: fam[k]["p"])[:10]
    L += ["", "## Ten smallest S1 p-values", ""] + [f"- {t} [{lang}]: {f(fam[(t, lang, 'S1')])}" for t, lang, _ in top]
    (OUT / "search.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
