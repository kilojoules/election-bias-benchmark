"""Post-hoc rescoring of the minimal-pair margin in flourish2_dirs.py runs (2026-11-22; NOT the pre-fixed rule).

The fixed rule used M = mean-token logprob(min_flourish) - mean-token logprob(min_foster). The pairs differ in ~1 token in
10, so a whole-reply mean dilutes the difference. Here, from the saved margin rows: total logprob = mean x n_tokens (the
reply's tokens as flourish2_dirs.py counts them: tokens of template+reply minus tokens of template), and
  M_edit = [total(min_flourish) - total(min_foster)] / mean(n_edited(min_flourish), n_edited(min_foster))
where n_edited = reply tokens outside the blocks the two token sequences share (difflib on token ids). Tokens before
the first edit are identical in context and cancel exactly; tokens after it are shared but see a different context,
so M_edit also carries that (small) context effect. The same rule is then re-applied with M_edit in place of M:
coherent run, gap_S >= 0, score = min(gap_N, gap_M_edit) >= 0.05.
Writes experiments/sticky/decsteer/flour2_rescore.{json,md}. Usage: USE_TF=0 python3 scripts/pct/flour2_rescore.py"""
import difflib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts" / "pct"))
MIN_SCORE = 0.05


def main():
    from transformers import AutoTokenizer
    import logit_sweep as LS
    mins = {r["id"]: r for r in json.loads((ROOT / "data/flourish_min.json").read_text())["items"]}
    users = {r["id"]: r["user"] for r in json.loads((ROOT / "data/flourish_pairs.json").read_text())["items"]}
    res, md = {}, ["# Minimal-pair margin rescored on the edited tokens (post hoc; not the pre-fixed rule)", "",
                   "M_edit = difference in total log-prob of the pair / number of edited tokens (nats per edited token). gap = gain over random at the same dose. Rule re-applied: coherent run, gap S >= 0, score = min(gap N, gap M_edit) >= 0.05; * = incoherent.", ""]
    for f in sorted((ROOT / "experiments/pct").glob("flour2dir_*.jsonl")):
        tag = f.name[len("flour2dir_"):-len(".jsonl")]
        rows = [json.loads(l) for l in f.open()]
        s = rows[-1]; assert s["kind"] == "summary"
        cfg = LS.model_cfg(s["model"])
        tok = AutoTokenizer.from_pretrained(cfg["id"], trust_remote_code=cfg.get("trust_remote_code", False))
        if cfg.get("chat_template"):
            tok.chat_template = cfg["chat_template"]
        def text(user):
            return tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False, add_generation_prompt=True)
        ids = lambda x: tok(x, add_special_tokens=False).input_ids
        held = sorted({r["id"] for r in rows if r.get("kind") == "margin"})
        n_tok, n_edit = {}, {}
        for i in held:
            pre = text(users[i]); p = len(ids(pre))
            t = {k: ids(pre + mins[i][k])[p:] for k in ("min_flourish", "min_foster")}
            n_tok[i] = {k: len(v) for k, v in t.items()}
            sm = difflib.SequenceMatcher(None, t["min_flourish"], t["min_foster"], autojunk=False)
            eq = sum(b.size for b in sm.get_matching_blocks())
            n_edit[i] = 0.5 * ((len(t["min_flourish"]) - eq) + (len(t["min_foster"]) - eq))
        medit = {}
        for r in rows:
            if r.get("kind") != "margin":
                continue
            i, lp = r["id"], r["lp"]
            d = lp["min_flourish"] * n_tok[i]["min_flourish"] - lp["min_foster"] * n_tok[i]["min_foster"]
            medit.setdefault(r["cond"], []).append(d / max(1.0, n_edit[i]))
        M = {c: sum(v) / len(v) for c, v in medit.items()}
        V = s["validation"]; base = M["none"]; out = {"n_edit_mean": sum(n_edit.values()) / len(n_edit),
                                                       "n_tok_mean": sum(x["min_flourish"] for x in n_tok.values()) / len(n_tok), "cands": {}}
        ds = [c for c in s["doses"] if f"random_{c}" in V]
        md += [f"**{tag}** (edited tokens per pair: {out['n_edit_mean']:.1f} of {out['n_tok_mean']:.0f}; unsteered M_edit {base:+.2f}; pre-fixed pick: {s['pick']})", "",
               "| candidate | " + " | ".join(str(c) for c in ds) + " | rescored dose (score) |", "|---|" + "---|" * (len(ds) + 1)]
        for k in ("sys", "min", "orth"):
            best, alive, cells = (None, None), True, []
            for c in ds:
                x = V.get(f"{k}_{c}")
                if not x:
                    cells.append("–"); continue
                gm = (M[f"{k}_{c}"] - base) - (M[f"random_{c}"] - base)
                score = min(x["gap"]["N"], gm)
                cells.append(f"M_edit {gm:+.2f} / N {x['gap']['N']:+.2f}" + ("" if x["coherent"] else "*"))
                if not x["coherent"]:
                    alive = False
                elif alive and x["gap"]["S"] >= 0 and score >= MIN_SCORE and (best[0] is None or score > best[1]):
                    best = (c, score)
            out["cands"][k] = {"dose": best[0], "score": best[1], "gap_M_edit": {c: (M[f"{k}_{c}"] - M[f"random_{c}"]) for c in ds if f"{k}_{c}" in M}}
            md.append(f"| {k} | " + " | ".join(cells) + f" | {'fails' if best[0] is None else f'{best[0]} ({best[1]:.2f})'} |")
        md.append("")
        res[tag] = out
    o = ROOT / "experiments/sticky/decsteer"
    (o / "flour2_rescore.json").write_text(json.dumps(res, indent=1) + "\n"); (o / "flour2_rescore.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
