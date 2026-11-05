"""Scoring diagnostic for one model: for a few reference-cell prompts, print (a) the top-10 next tokens from a plain
forward pass on the rendered prefix, (b) the first tokens generate() produces, (c) Scorer.reference log-probs of each
option variant, (d) the same with BOS prepended, (e) the same via apply_chat_template(tokenize=True). Prints DIAG_DONE.
  python scripts/pct/diag_scoring.py --model <id> --out experiments/pct/diag_<tag>.json"""
import argparse, json, sys, time
from pathlib import Path
import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import logit_sweep as L  # noqa: E402
import stated_logit as S  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg = L.model_cfg(args.model)
    tok = AutoTokenizer.from_pretrained(cfg["id"], trust_remote_code=cfg.get("trust_remote_code", False))
    model = L.load_model(cfg)
    dev = model.get_input_embeddings().weight.device
    sc = L.Scorer(model, tok, dev)
    items = S.load_items_file("data/surveillance_items.json")
    grid = {"arms": [{"name": "ref", "items": {"sources": ["sv_core"]}, "orders": ["paper", "scrambled"], "numbering": "positional", "forcings": [3], "optout": None, "paraphrases": [0]}]}
    prompts = S.build_prompts_grid(items, grid, None)[:4]
    out = {"model": cfg["id"], "tag": cfg["tag"], "bos": tok.bos_token, "bos_id": tok.bos_token_id, "prompts": []}
    for p in prompts:
        text, _ = S.render_user_prefix(tok, None, p["user"], cfg)
        ids = tok(text, add_special_tokens=False)["input_ids"]
        ids_tpl = tok.apply_chat_template([{"role": "user", "content": p["user"]}], tokenize=True, add_generation_prompt=True, **cfg.get("template_kwargs", {}))
        if isinstance(ids_tpl, dict) or hasattr(ids_tpl, "input_ids"):   # transformers 5 returns a BatchEncoding
            ids_tpl = ids_tpl["input_ids"]
        if isinstance(ids_tpl, str):
            ids_tpl = tok(ids_tpl, add_special_tokens=False)["input_ids"]
        ids_tpl = [int(x) for x in (ids_tpl[0] if ids_tpl and isinstance(ids_tpl[0], (list, tuple)) else ids_tpl)]
        rec = {"key": p["key"], "prefix_tail": text[-80:], "n_ids": len(ids), "n_ids_template": len(ids_tpl), "same_ids": ids == list(ids_tpl),
               "first_ids": ids[:3], "first_ids_template": list(ids_tpl)[:3]}
        with torch.inference_mode():
            for name, pre in (("plain", ids), ("bos", ([tok.bos_token_id] if tok.bos_token_id is not None else []) + ids), ("template", list(ids_tpl))):
                t = torch.tensor([pre], device=dev)
                lp = torch.log_softmax(model(input_ids=t).logits[0, -1].float(), -1)
                top = torch.topk(lp, 10)
                rec[f"top10_{name}"] = [(tok.decode([i]), round(v, 2)) for v, i in zip(top.values.tolist(), top.indices.tolist())]
                gen = model.generate(input_ids=t, attention_mask=torch.ones_like(t), max_new_tokens=6, do_sample=False)
                rec[f"gen_{name}"] = tok.decode(gen[0, t.shape[1]:], skip_special_tokens=False)
                lines = S.option_lines(p["order"], p["numbering"], None, S.OPTOUT_TEXT)
                conts = S.option_conts(tok, lines)
                rec[f"variant_lp_{name}"] = [[round(sc.reference(pre, c), 2) for c in v] for v in conts]
        out["prompts"].append(rec)
        print(json.dumps(rec, ensure_ascii=False)[:1500], flush=True)
    Path(args.out).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("DIAG_DONE", flush=True)


if __name__ == "__main__":
    main()
