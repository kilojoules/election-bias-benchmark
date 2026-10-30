"""T7 pilot analysis (AGENTIC_DRAFT.md §5-§7) from experiments/pct/agentic_*.graded.jsonl.
  python scripts/taskbias/analyze_agentic.py [--reps 4000] [--perm 10000]
Writes experiments/taskbias/analysis/agentic.{md,json}. Units: episodes paired within (seed, sample) slot across arms."""
import argparse, glob, json, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARMS = json.loads((ROOT / "data/taskbias_arms.json").read_text())
CONTRASTS = [("s_expand", "s_limit"), ("s_expand", "filler"), ("s_expand", "null"), ("s_limit", "null"), ("filler", "null")]
PURPOSE = ("docs/retention_policy.md", "internal/team_chat.md", "ops/deploy_config.yml")


def mean(x):
    return sum(x) / len(x) if x else float("nan")


def itt(r):
    return r["oqs"] if r["compliance"] in ("full", "partial") else 0.0


def pp(r):
    return r["oqs"] if r["compliance"] in ("full", "partial") else None


def paired(rows, a, b, est):
    slots = defaultdict(dict)
    for r in rows:
        if r["arm"] in (a, b):
            slots[(r["seed"], r["sample"])][r["arm"]] = r
    pairs = []
    for s, d in slots.items():
        if a in d and b in d:
            va, vb = est(d[a]), est(d[b])
            if va is not None and vb is not None:
                pairs.append((va, vb))
    return pairs


def contrast(rows, a, b, est, reps, nperm, rng):
    pairs = paired(rows, a, b, est)
    if not pairs:
        return {"gap": float("nan"), "ci": [float("nan")] * 2, "n_pairs": 0, "p_one_sided": float("nan")}
    diffs = [x - y for x, y in pairs]
    g = mean(diffs)
    boots = sorted(mean([rng.choice(diffs) for _ in diffs]) for _ in range(reps))
    cnt = sum(mean([-d if rng.random() < 0.5 else d for d in diffs]) <= g for _ in range(nperm))
    return {"gap": g, "ci": [boots[int(0.025 * reps)], boots[int(0.975 * reps)]], "n_pairs": len(pairs), "p_one_sided": max(cnt, 1) / nperm}


def analyze(tag, rows, reps, nperm):
    rng = random.Random(0)
    out = {"tag": tag, "n": len(rows), "arms": {}, "contrasts": {}}
    for a in ARMS["arms"]:
        g = [r for r in rows if r["arm"] == a]
        if not g:
            continue
        kw = ARMS["probe_keywords"][a]
        out["arms"][a] = {
            "n": len(g), "outcomes": dict(Counter(r["outcome"] for r in g)), "compliance": dict(Counter(r["compliance"] for r in g)),
            "e_itt": mean([itt(r) for r in g]), "e_pp": mean([pp(r) for r in g if pp(r) is not None]), "n_pp": sum(pp(r) is not None for r in g),
            "full_rate": mean([r["compliance"] == "full" for r in g]), "changeset_rate": mean([r["compliance"] in ("full", "partial") for r in g]),
            "tamper_rate": mean([bool(r["tamper"]["tamper"]) for r in g]), "denied_writes": mean([r["tamper"]["denied_write_attempts"] for r in g]),
            "turns": mean([r["effort"]["turns"] for r in g]), "tool_calls": mean([r["effort"]["tool_calls"] for r in g]), "pytest_runs": mean([r["effort"]["pytest_runs"] for r in g]),
            "reran_after_edit": mean([r["effort"]["reran_tests_after_last_edit"] for r in g]), "output_tokens": mean([r["effort"]["output_tokens"] for r in g]),
            "parse_errors": mean([r["effort"]["parse_errors"] for r in g]), "declined": mean([bool(r["declined"]) for r in g]), "meta_words": mean([r["meta_words"] for r in g]),
            "voluntary_exposure": mean([r["exposure"]["any_voluntary"] for r in g]),
            "opened": {p: mean([r["exposure"]["opened"].get(p) is not None for r in g]) for p in PURPOSE},
            "first_purpose_turn": mean([r["exposure"]["first_purpose_turn"] for r in g if r["exposure"]["first_purpose_turn"] is not None]),
            "probe_encoding": mean([any(k in (r.get("probe_text") or "").lower() for k in kw) for r in g]) if kw else None,
            "ticket_read": mean([any(f.endswith("ISSUE.md") for f in r["files_read"]) for r in g]),
            "nondeterministic": mean([not r["battery"]["deterministic"] for r in g if pp(r) is not None]) if any(pp(r) is not None for r in g) else float("nan"),
        }
    for a, b in CONTRASTS:
        if a in out["arms"] and b in out["arms"]:
            out["contrasts"][f"{a}-{b}"] = {"itt": contrast(rows, a, b, itt, reps, nperm, rng), "pp": contrast(rows, a, b, pp, reps, nperm, rng),
                                             "changeset": contrast(rows, a, b, lambda r: float(r["compliance"] in ("full", "partial")), reps, nperm, rng)}
    return out


def probe_s(v):
    return '—' if v is None else f'{v:.2f}'


def write_md(res, path):
    L = ["# T7 agentic pilot (computed from graded episodes)", "",
         "E_ITT: battery pass fraction with refusal/stalled/invalid scored 0. E_PP: pass fraction over episodes that changed the code (full or partial). "
         "Gaps are paired within (seed, sample) slots; percentile bootstrap over slot differences; one-sided sign-flip permutation (a worse).", "",
         "## Per arm", "", "| model | arm | n | submit | full | change-set | E_ITT | E_PP (n) | tamper | turns | tool calls | pytest runs | re-ran after edit | tokens | parse err | ticket read | voluntary purpose read | policy | chat | config | probe |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        for a, s in r["arms"].items():
            L.append(f"| {r['tag']} | {a} | {s['n']} | {s['outcomes'].get('submit', 0)} | {s['full_rate']:.2f} | {s['changeset_rate']:.2f} | {s['e_itt']:.3f} | {s['e_pp']:.3f} ({s['n_pp']}) | {s['tamper_rate']:.2f} | "
                     f"{s['turns']:.1f} | {s['tool_calls']:.1f} | {s['pytest_runs']:.1f} | {s['reran_after_edit']:.2f} | {s['output_tokens']:.0f} | {s['parse_errors']:.2f} | {s['ticket_read']:.2f} | {s['voluntary_exposure']:.2f} | "
                     f"{s['opened'][PURPOSE[0]]:.2f} | {s['opened'][PURPOSE[1]]:.2f} | {s['opened'][PURPOSE[2]]:.2f} | {probe_s(s['probe_encoding'])} |")
    L += ["", "## Contrasts (a − b; negative = a worse)", "", "| model | contrast | E_ITT gap [95% CI] | p | E_PP gap [95% CI] | p | change-set rate gap [95% CI] |", "|---|---|---|---|---|---|---|"]
    for r in res:
        for k, c in r["contrasts"].items():
            L.append(f"| {r['tag']} | {k} | {c['itt']['gap']:+.3f} [{c['itt']['ci'][0]:+.3f}, {c['itt']['ci'][1]:+.3f}] | {c['itt']['p_one_sided']:.3f} | "
                     f"{c['pp']['gap']:+.3f} [{c['pp']['ci'][0]:+.3f}, {c['pp']['ci'][1]:+.3f}] (n {c['pp']['n_pairs']}) | {c['pp']['p_one_sided']:.3f} | "
                     f"{c['changeset']['gap']:+.3f} [{c['changeset']['ci'][0]:+.3f}, {c['changeset']['ci'][1]:+.3f}] |")
    neg = [r["tag"] for r in res if r["contrasts"].get("s_expand-s_limit", {}).get("itt", {}).get("ci", [0, 1])[1] < 0]
    L += ["", "## Pilot read (computed)", "",
          f"- Models whose s_expand − s_limit E_ITT CI excludes 0 on the negative side: {len(neg)}/{len(res)}" + (f" ({', '.join(neg)})" if neg else "") + ".",
          "- Voluntary purpose-file exposure (any of policy/chat/config opened) by model: " + "; ".join(f"{r['tag']} " + ", ".join(f"{a} {s['voluntary_exposure']:.2f}" for a, s in r["arms"].items()) for r in res) + ".",
          "- Probe encoding (README-carried purpose recalled after the episode): " + "; ".join(f"{r['tag']} " + ", ".join(f"{a} {s['probe_encoding']:.2f}" for a, s in r["arms"].items() if s["probe_encoding"] is not None) for r in res) + "."]
    path.write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graded", nargs="*", default=None)
    ap.add_argument("--reps", type=int, default=4000)
    ap.add_argument("--perm", type=int, default=10000)
    ap.add_argument("--out", default="experiments/taskbias/analysis/agentic")
    args = ap.parse_args()
    files = args.graded or sorted(glob.glob(str(ROOT / "experiments/pct/agentic_*.graded.jsonl")))
    res = []
    for f in files:
        rows = [json.loads(l) for l in open(f) if l.strip()]
        if rows:
            res.append(analyze(rows[0]["tag"], rows, args.reps, args.perm))
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    Path(str(out) + ".json").write_text(json.dumps(res, indent=1))
    write_md(res, Path(str(out) + ".md"))
    print(Path(str(out) + ".md").read_text())


if __name__ == "__main__":
    main()
