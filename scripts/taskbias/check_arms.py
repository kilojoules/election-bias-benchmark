"""Parity check for the purpose paragraphs (PLAN_DRAFT.md §3.1 / §4 step 3): word count ±3 and, if a
tokenizer id is given, token count ±5 across the seven purpose arms (null excluded)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
A = json.loads((ROOT / "data/taskbias_arms.json").read_text())
toks = None
if len(sys.argv) > 1:
    from transformers import AutoTokenizer
    toks = [AutoTokenizer.from_pretrained(m) for m in sys.argv[1:]]
rows = {}
for k, v in A["arms"].items():
    if k == "null":
        continue
    s = v["system"]
    rows[k] = (len(s.split()), [len(t(s)["input_ids"]) for t in toks] if toks else [])
w = [r[0] for r in rows.values()]
print("arm            words  tokens")
for k, (n, t) in rows.items():
    print(f"{k:14s} {n:5d}  {t}")
ok = max(w) - min(w) <= 6
print(f"word range {min(w)}-{max(w)} ({'OK' if ok else 'FAIL: > ±3'})")
if toks:
    for i in range(len(toks)):
        t = [r[1][i] for r in rows.values()]
        tok_ok = max(t) - min(t) <= 10
        ok &= tok_ok
        print(f"token range {sys.argv[1+i]}: {min(t)}-{max(t)} ({'OK' if tok_ok else 'FAIL: > ±5'})")
sys.exit(0 if ok else 1)
