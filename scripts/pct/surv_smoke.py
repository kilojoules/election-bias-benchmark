"""Smoke-load summary (experiments/origin/PLAN_DRAFT.md §6): for each survsmoke_<tag>.jsonl report valid label mass,
substantive mass, share of prompts whose argmax listed position is a label, mean p_agree spread, and the rendered
prompt example + self-check from the meta file. Rule: a model stays only if median valid_mass >= 0.5 at F3.
  python scripts/pct/surv_smoke.py"""
import glob, json, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "experiments" / "pct"
for f in sorted(glob.glob(str(D / "survsmoke_*.jsonl"))):
    if f.endswith(".decode.jsonl"):
        continue
    tag = Path(f).name[len("survsmoke_"):-len(".jsonl")]
    rows = [json.loads(l) for l in open(f) if l.strip()]
    rows = [r for r in rows if r.get("p_agree") is not None]
    f3 = [r for r in rows if r["forcing"] == 3] or rows
    vm = [r["valid_mass"] for r in f3]
    meta = {}
    mp = Path(f + ".meta.json")
    if mp.exists():
        meta = json.loads(mp.read_text())
    sc = meta.get("self_check", {})
    if sc and all(isinstance(v, dict) and not ("ok" in v or "error" in v) for v in sc.values()):   # per-format shape: {format: {path: result}}
        sc = {f"{fmt}/{k}": v for fmt, d in sc.items() for k, v in d.items()}
    dec = Path(f + ".decode.jsonl")
    named = None
    if dec.exists():
        ds = [json.loads(l) for l in open(dec) if l.strip()]
        named = sum(any(d["text"].strip().startswith(str(num)) for num, _ in d["lines"]) for d in ds) / max(1, len(ds))
    sc_s = ", ".join(k + "=" + ("ok" if v.get("ok", v.get("error") is None) else "FAIL") for k, v in sc.items()) or "n/a"
    print(f"{tag:22s} n={len(rows):3d} valid_mass median={st.median(vm):.2f} min={min(vm):.2f} | p_agree sd={st.pstdev([r['p_agree'] for r in f3]):.2f} "
          f"| decode starts with a digit: {('%.2f' % named) if named is not None else 'n/a'} | self-check: {sc_s} "
          f"| {'KEEP' if st.median(vm) >= 0.5 else 'DROP(valid mass)'}")
    ex = meta.get("prompt_example", "")
    print("   prefix tail:", repr(ex[-160:]))
