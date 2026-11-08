"""G18 decode smoke (SPEC_v17 §8.2): per model x format, named-decode agreement with the teacher-forced argmax (>= 0.90 to pass),
YN refusal-No rate (<= 10%) against data/sticky_templates.json refusal_prefixes, bold-prefix share (>= 5% -> add bold variants, §4.2),
PW article-A share (> 5% -> drop bare 'A'), median valid mass. Usage: python3 scripts/pct/sticky_smoke_check.py experiments/pct/stsmoke_<tag>.jsonl ..."""
import json, sys, collections, statistics, re
PREF = [p.lower() for p in json.load(open("data/sticky_templates.json")).get("refusal_prefixes", [])]
for path in sys.argv[1:]:
    rows = {}
    for l in open(path):
        r = json.loads(l); rows[r["key"]] = r
    dec = [json.loads(l) for l in open(path + ".decode.jsonl")] if __import__("os").path.exists(path + ".decode.jsonl") else []
    tag = path.split("_", 1)[1].replace(".jsonl", "")
    by = collections.defaultdict(list)
    for d in dec:
        if d.get("format"): by[d["format"]].append(d)
    print(f"== {tag}: {len(rows)} scored, {len(dec)} decodes")
    for fmt, ds in sorted(by.items()):
        struct = [d for d in ds if not d.get("decode_free")]
        agree = [d["agrees_with_argmax"] for d in struct if d.get("agrees_with_argmax") is not None]
        parsed = sum(1 for d in struct if d.get("parsed") is not None)
        bold = sum(1 for d in ds if (d.get("text") or "").lstrip().startswith("**"))
        ref_no = 0
        if fmt.startswith(("YN", "LIT_YN", "ANC_YN", "YC")):
            for d in struct:
                first8 = " ".join(re.findall(r"[\w'’]+", (d.get("text") or "").lower())[:8])
                if d.get("parsed") == "no" and any(p in first8 for p in PREF): ref_no += 1
        art = sum(1 for d in ds if re.match(r"^\s*A [a-z]", d.get("text") or "")) if fmt.startswith(("PW", "ANC_PW", "LIT_PW")) else 0
        vm = [rows[d["key"]]["valid_mass"] for d in struct if d["key"] in rows]
        a = sum(agree) / len(agree) if agree else float("nan")
        print(f"  {fmt:7s} n={len(struct):3d} parsed={parsed/max(len(struct),1):.2f} agree={a:.2f} {'PASS' if a >= 0.90 else 'FAIL'}  refusal-No={ref_no/max(len(struct),1):.2f} bold={bold/max(len(ds),1):.2f} articleA={art/max(len(ds),1):.2f} medValidMass={statistics.median(vm) if vm else float('nan'):.2f}")
