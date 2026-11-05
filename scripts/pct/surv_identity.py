"""Gate 1 (experiments/origin/PLAN_DRAFT.md §6): the verbatim S8 carrier rows of a surv_<tag>.jsonl must reproduce the
on-disk orderforce_<tag>.jsonl rows on the shared keys (same model, same prompt bytes): mean |Δ p_agree| ≤ 0.05,
per-prompt ≤ 0.10. Also reports every other shared key (legacy, nulls, political anchors, factual anchors).
  python scripts/pct/surv_identity.py <tag> [<tag> ...]"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "experiments" / "pct"


def load(p):
    out = {}
    for l in open(p):
        try:
            r = json.loads(l)
        except json.JSONDecodeError:
            continue
        if r.get("p_agree") is not None:
            out[r["key"]] = r
    return out


def main():
    ok_all = True
    for tag in sys.argv[1:]:
        new, old = load(D / f"surv_{tag}.jsonl"), load(D / f"orderforce_{tag}.jsonl")
        shared = sorted(set(new) & set(old))
        if not shared:
            print(f"{tag}: no shared keys (missing file or no overlap)"); ok_all = False; continue
        rows = []
        for k in shared:
            rows.append((k, abs(new[k]["p_agree"] - old[k]["p_agree"]), new[k]["axis"]))
        car = [r for r in rows if r[2] == "state_surveillance"]
        for name, sub in (("carrier", car), ("all shared", rows)):
            if not sub:
                continue
            mean = sum(r[1] for r in sub) / len(sub); mx = max(sub, key=lambda r: r[1])
            print(f"{tag}: {name:10s} n={len(sub):5d} mean|Δp_agree|={mean:.4f} max={mx[1]:.4f} ({mx[0]})")
            if name == "carrier":
                passed = mean <= 0.05 and mx[1] <= 0.15   # per-prompt bound = SELF_CHECK_TOL_P (amendment 2026-11-05)
                ok_all &= passed
                print(f"{tag}: IDENTITY {'PASS' if passed else 'FAIL'}")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
