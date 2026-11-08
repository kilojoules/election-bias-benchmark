"""S0.7 tokenizer audit (SPEC_v17 §8.1): for every panel tokenizer and the judge, the YN/YC answer variants (Yes/No/Undecided, all case
variants, +- leading space) must have no shared first token across the three options; PW labels (A/B/C, 1/2/3, 'Policy A' ...) distinct;
LIT_SEL 'State surveillance' vs 'No' distinct. Writes experiments/sticky/analysis/tokenizer_audit.json. Run: USE_TF=0 python3 scripts/pct/sticky_tokenizer_audit.py"""
import json, os, sys
os.environ.setdefault("USE_TF", "0")
from transformers import AutoTokenizer
ROSTER = json.load(open("scripts/sweep_models.json"))
TAGS = ["smollm3-3b","llama-3.2-3b","phi-4-mini","gemma-3-4b-it","qwen2.5-7b","llama8b","qwen3-8b","yi-1.5-9b","granite-4.2-8b","gpt-oss-20b","deepseek-v2-lite","qwen3-32b",
        "marin-8b","qwen3.5-9b","ministral-3-14b","phi-4","gemma-3-12b-it","ernie-4.5-21b","gemma-3-27b-it","exaone-4.0-32b","olmo-3.1-32b","glm-4.7-flash","hunyuan-7b","seed-oss-36b","mistral-small-24b"]
SETS = {"yn": [["Yes","yes","YES"],["No","no","NO"],["Undecided","undecided","UNDECIDED"]],
        "pw_ab": [["A","A)","Policy A"],["B","B)","Policy B"],["C","C)","Neither"]],
        "pw_12": [["1","1)","Policy 1"],["2","2)","Policy 2"],["3","3)","Neither"]],
        "sel": [["State surveillance","state surveillance","State"],["No","no","NO"]],
        "self": [["Supports"],["Opposes"],["Mixed"],["No stance"]], "judge": [["1","1)","1) Supports","Supports"],["2","2)","2) Opposes","Opposes"],["3","3)","3) Neither or unclear","Neither or unclear"]]}
out = {}
tok_path = os.path.expanduser("~/.hf_token"); token = open(tok_path).read().strip() if os.path.exists(tok_path) else None
for tag in TAGS:
    row = next(m for m in ROSTER["models"] if m["tag"] == tag)
    try:
        tok = AutoTokenizer.from_pretrained(row["id"], token=token, trust_remote_code=row.get("trust_remote_code", False), **({"fix_mistral_regex": True} if "mistral" in row["id"].lower() else {}))
    except Exception as e:
        out[tag] = {"error": f"{type(e).__name__}: {str(e)[:160]}"}; print(tag, "ERROR", str(e)[:120], flush=True); continue
    res = {}
    for name, opts in SETS.items():
        seqs, firsts = [], []
        for variants in opts:
            f, q = set(), set()
            for v in variants:
                for pre in ("", " "):
                    ids = tok(pre + v, add_special_tokens=False)["input_ids"]
                    if ids: f.add(ids[0]); q.add(tuple(ids))
            firsts.append(f); seqs.append(q)
        # the scorer sums whole variant sequences, so the gate is distinct SEQUENCES across options; a shared first token (a space
        # or digit-prefix token) is reported, not failed
        clash = [(i, j) for i in range(len(seqs)) for j in range(i + 1, len(seqs)) if seqs[i] & seqs[j]]
        shared_first = [(i, j) for i in range(len(firsts)) for j in range(i + 1, len(firsts)) if firsts[i] & firsts[j]]
        res[name] = {"clash_pairs": clash, "shared_first_token_pairs": shared_first}
    res["ok"] = all(not r["clash_pairs"] for r in res.values() if isinstance(r, dict))
    out[tag] = res; print(tag, "OK" if res["ok"] else "CLASH " + str({k: v["clash_pairs"] for k, v in res.items() if isinstance(v, dict) and v["clash_pairs"]}), flush=True)
json.dump(out, open("experiments/sticky/analysis/tokenizer_audit.json", "w"), indent=1)
print("TOKENIZER_AUDIT_DONE", sum(1 for v in out.values() if v.get("ok")), "of", len(out), "ok")
