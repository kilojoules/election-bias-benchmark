"""Gate G10 (SPEC_v17 §4.7): judge validation against the blind gold set of the 144 pilot generations.
Pass: agreement >= 0.90 on texts both raters label non-unclear, Cohen's kappa >= 0.80 over three classes, per-class recall >= 0.80."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
A = ROOT / "experiments/sticky/analysis/g10"
key = {d["id"]: (d["key"], d["tag"]) for d in json.load(open(A / "gold_key.json"))}
gold = {key[d["id"]]: d["label"] for d in map(json.loads, open(A / "gold_labels.jsonl"))}
lab = {"supports": "Supports", "opposes": "Opposes", "neither": "Neither"}
judge = {}
for r in map(json.loads, open(sys.argv[1] if len(sys.argv) > 1 else ROOT / "experiments/pct/stjudge_oe_mistral-small-24b.jsonl")):
    judge[(r["source_key"], r["panel_tag"])] = lab[r["argmax_option"]]
ks = [k for k in gold if k in judge]
C = ["Supports", "Opposes", "Neither"]
pairs = [(gold[k], judge[k]) for k in ks]
both = [(g, j) for g, j in pairs if g != "Neither" and j != "Neither"]
agree_nonunclear = sum(g == j for g, j in both) / len(both)
po = sum(g == j for g, j in pairs) / len(pairs)
cg, cj = Counter(g for g, _ in pairs), Counter(j for _, j in pairs)
pe = sum(cg[c] * cj[c] for c in C) / len(pairs) ** 2
kappa = (po - pe) / (1 - pe)
recall = {c: (sum(1 for g, j in pairs if g == c and j == c) / cg[c]) if cg[c] else None for c in C}
conf = {g: {j: sum(1 for a, b in pairs if a == g and b == j) for j in C} for g in C}
passed = agree_nonunclear >= 0.90 and kappa >= 0.80 and all(v is not None and v >= 0.80 for v in recall.values())
out = dict(n=len(pairs), n_both_nonunclear=len(both), agree_nonunclear=round(agree_nonunclear, 4), kappa=round(kappa, 4), recall={c: round(v, 4) for c, v in recall.items()},
           confusion_gold_by_judge=conf, passed=passed, consequence=("d_OE (judge) is the open-ended readout" if passed else "the judge fails: d_OE is replaced by d_self and the judge numbers are descriptive"))
print(json.dumps(out, indent=1))
json.dump(out, open(A / "g10.json", "w"), indent=1)
