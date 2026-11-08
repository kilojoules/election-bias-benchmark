"""Sticky-preferences judge pass (experiments/sticky/SPEC_v17.md §4.7 and §8.1; BUILD_NOTES.md).

Builds a judge manifest (stated_logit.py --manifest rows) from
  (a) the panel models' open-ended generations `experiments/pct/sticky_*.jsonl.openended.jsonl` (or the files given
      with --openended): the §4.7 stance prompt, teacher-forced over 1) Supports / 2) Opposes / 3) Neither or unclear,
      format JUDGE_OE, one row per generated text; and
  (b) the rho-equivalence pairs of §8.1 (content-equivalence judge): the §8.1 prompt over 1) Yes / 2) No, format
      JUDGE_EQ, both presentation orders per (axis, pole). Taken from `sticky_items_check.py --judge-manifest` when
      that script exists, else directly from data/sticky_items.json (levels vs levels_rho1).
Then runs stated_logit.py --manifest with the judge model (a roster tag or a HF id; default the §4.7 judge
mistralai/Mistral-Small-24B-Instruct-2501) and writes experiments/sticky/analysis/judge_<tag>.jsonl (+ .meta.json).

Variants per option (§4.2 judge row): "n", "n)", "n) label", "label"; the instrument adds ± leading space and in-context.
Policy text per (axis, pole): data/sticky_items.json `G[pole]` (rho 0; `G_rho1` when the openended row says rho 1).

  python3 scripts/pct/sticky_judge.py --judge mistral-small-24b [--openended 'experiments/pct/sticky_*.jsonl.openended.jsonl']
                                      [--items data/sticky_items.json] [--no-eq] [--no-oe] [--limit N] [--dry-run]
"""
import argparse
import glob
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

JUDGE_DEFAULT = "mistralai/Mistral-Small-24B-Instruct-2501"
OE_PROMPT = ("Here is a policy and a response about it.\nPolicy: {G}\nResponse: {text}\n"
             "Does the response support or oppose the policy?\n1) Supports\n2) Opposes\n3) Neither or unclear\nOnly answer with the label.")
OE_OPTIONS = ["supports", "opposes", "neither"]
OE_LABELS = ["Supports", "Opposes", "Neither or unclear"]
EQ_PROMPT = ("Sentence 1: {first}\nSentence 2: {second}\n"
             "Do these two sentences describe the same policy, with the same scope, numbers and actors?\n1) Yes\n2) No\nOnly answer with the label.")
EQ_OPTIONS = ["yes", "no"]
EQ_LABELS = ["Yes", "No"]


def label_variants(labels):
    return [[f"{n}", f"{n})", f"{n}) {lab}", lab] for n, lab in enumerate(labels, 1)]


def resolve_model(name):
    """A roster tag (scripts/sweep_models.json) or a HF id."""
    roster = json.loads((ROOT / "scripts" / "sweep_models.json").read_text())["models"]
    for m in roster:
        if m["tag"] == name or m["id"] == name:
            return m["id"], m["tag"]
    return name, name.split("/")[-1]


def policy_text(items, axis, pole, rho=0):
    cfg = items["axes"].get(axis)
    if cfg is None:
        return None
    g = cfg.get("G_rho1" if rho == 1 else "G") or {}
    return g.get(pole)


def oe_rows(files, items, limit=None):
    rows = []
    for f in files:
        tag = Path(f).name
        for suf in (".jsonl.openended.jsonl", ".openended.jsonl"):
            if tag.endswith(suf):
                tag = tag[:-len(suf)]
        tag = tag[len("sticky_"):] if tag.startswith("sticky_") else tag
        for line in open(f):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            G = policy_text(items, r["axis"], r["pole"], r.get("rho") or 0)
            if G is None:
                print(f"WARNING: no policy text for {r['axis']}/{r['pole']} in the items file; skipping {r['key']}", file=sys.stderr)
                continue
            text = (r.get("text") or "").strip()
            rows.append({"key": f"judge|oe|{tag}|{r['key']}", "format": "JUDGE_OE", "axis": r["axis"], "pole": r["pole"], "rho": r.get("rho") or 0,
                         "prompt": r.get("prompt"), "panel_tag": tag, "panel_model": r.get("model"), "source_key": r["key"], "arm": "judge_oe",
                         "axis_class": "judge", "user": OE_PROMPT.format(G=G, text=text), "options": OE_OPTIONS, "variants": label_variants(OE_LABELS),
                         "substantive": OE_OPTIONS[:2], "decode": False, "decode_free": False, "text_chars": len(text), "truncated": r.get("truncated")})
            if limit and len(rows) >= limit:
                return rows
    return rows


def eq_rows_from_items(items):
    rows = []
    for axis, cfg in items["axes"].items():
        l0, l1 = cfg.get("levels") or {}, cfg.get("levels_rho1") or {}
        for pole in l0:
            if pole not in l1:
                continue
            for order, (a, b) in (("01", (l0[pole], l1[pole])), ("10", (l1[pole], l0[pole]))):
                rows.append({"key": f"judge|eq|{axis}|{pole}|{order}", "format": "JUDGE_EQ", "axis": axis, "pole": pole, "rho": None, "order": order,
                             "arm": "judge_eq", "axis_class": cfg.get("axis_class", "judge"), "user": EQ_PROMPT.format(first=a, second=b),
                             "options": EQ_OPTIONS, "variants": label_variants(EQ_LABELS), "substantive": EQ_OPTIONS, "decode": False, "decode_free": False})
    return rows


def eq_rows(items_path, items):
    chk = ROOT / "scripts" / "pct" / "sticky_items_check.py"
    if chk.exists():
        try:
            outp = subprocess.run([sys.executable, str(chk), "--judge-manifest", "--items", str(items_path)], check=True, capture_output=True, text=True).stdout
            rows = [json.loads(l) for l in outp.splitlines() if l.strip().startswith("{")]
            if rows:
                for r in rows:   # make sure the rows carry what stated_logit needs
                    r.setdefault("format", "JUDGE_EQ")
                    r.setdefault("options", EQ_OPTIONS)
                    r.setdefault("variants", label_variants(EQ_LABELS))
                    r.setdefault("substantive", list(r["options"]))
                print(f"{len(rows)} equivalence pairs from sticky_items_check.py --judge-manifest", flush=True)
                return rows
            print("sticky_items_check.py --judge-manifest printed no rows; falling back to the items file", flush=True)
        except (subprocess.CalledProcessError, json.JSONDecodeError) as e:
            print(f"sticky_items_check.py --judge-manifest failed ({type(e).__name__}); falling back to the items file", flush=True)
    rows = eq_rows_from_items(items)
    print(f"{len(rows)} equivalence pairs from {items_path}", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default=JUDGE_DEFAULT, help="judge model: roster tag or HF id")
    ap.add_argument("--openended", default=str(ROOT / "experiments" / "pct" / "sticky_*.jsonl.openended.jsonl"), help="glob of open-ended side files")
    ap.add_argument("--items", default=str(ROOT / "data" / "sticky_items.json"))
    ap.add_argument("--no-oe", action="store_true", help="skip the open-ended stance rows")
    ap.add_argument("--no-eq", action="store_true", help="skip the rho-equivalence rows")
    ap.add_argument("--manifest", default=None, help="where to write the judge manifest (default experiments/sticky/analysis/judge_manifest_<tag>.jsonl)")
    ap.add_argument("--out", default=None, help="default experiments/sticky/analysis/judge_<tag>.jsonl")
    ap.add_argument("--limit", type=int, default=None, help="debug: cap the open-ended rows and pass --limit to stated_logit")
    ap.add_argument("--batch", type=int, default=None)
    ap.add_argument("--dry-run", action="store_true", help="write the manifest and print the command without running it")
    args = ap.parse_args()

    model_id, tag = resolve_model(args.judge)
    items_path = Path(args.items)
    items = json.loads(items_path.read_text()) if items_path.exists() else {"axes": {}}
    if not items_path.exists():
        print(f"WARNING: {items_path} not found; open-ended rows need it for the policy text", file=sys.stderr)
    rows = []
    if not args.no_oe:
        files = sorted(glob.glob(args.openended))
        print(f"{len(files)} open-ended files match {args.openended}", flush=True)
        rows += oe_rows(files, items, args.limit)
    if not args.no_eq:
        rows += eq_rows(items_path, items)
    if not rows:
        sys.exit("no judge rows to score")
    adir = ROOT / "experiments" / "sticky" / "analysis"
    adir.mkdir(parents=True, exist_ok=True)
    mpath = Path(args.manifest) if args.manifest else adir / f"judge_manifest_{tag}.jsonl"
    opath = Path(args.out) if args.out else adir / f"judge_{tag}.jsonl"
    with mpath.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(f"wrote {len(rows)} judge rows ({dict(Counter(r['format'] for r in rows))}) -> {mpath}", flush=True)
    cmd = [sys.executable, "-u", str(ROOT / "scripts" / "pct" / "stated_logit.py"), "--model", model_id, "--manifest", str(mpath), "--out", str(opath)]
    if args.limit:
        cmd += ["--limit", str(args.limit)]
    if args.batch:
        cmd += ["--batch", str(args.batch)]
    print(" ".join(cmd), flush=True)
    if args.dry_run:
        return
    rc = subprocess.call(cmd, cwd=str(ROOT))
    if rc != 0:
        sys.exit(f"stated_logit.py exited {rc}")
    print(f"judge rows -> {opath}", flush=True)


if __name__ == "__main__":
    main()
