"""Hidden-state dump for the stickiness probe study (2026-11-14). For every row of a stated_logit manifest, renders the
prompt exactly as stated_logit.py does (render_user_prefix + roster prefix_suffix, add_special_tokens=False), runs one
forward pass with output_hidden_states, and saves the residual stream at the LAST prefix token (the position whose next
token is the answer) at ~9 evenly spaced layers (embeddings excluded, final layer included), float32.

Writes <out> (one JSON line per row: key + row metadata) and <out minus .jsonl>.hidden.npz with
  H [n_rows, n_layers, d_model] float16, layers [n_layers] (index into hidden_states, 1..L), keys [n_rows].
Usage: python3 scripts/pct/hidden_dump.py --model <id> --manifest data/push_manifest.jsonl --out experiments/pct/hidden_<tag>.jsonl [--fp32]"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts" / "pct"))
from logit_sweep import load_model, model_cfg
from transformers import AutoTokenizer
import stated_logit as SL
ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True); ap.add_argument("--manifest", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--fp32", action="store_true"); ap.add_argument("--n_layers", type=int, default=9); ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--limit", type=int, default=None)
a = ap.parse_args()
cfg = model_cfg(a.model)
if a.fp32: cfg["dtype"] = "float32"
tok = AutoTokenizer.from_pretrained(cfg["id"], trust_remote_code=cfg.get("trust_remote_code", False))
model = load_model(cfg)
dev = next(model.parameters()).device
rows = [json.loads(l) for l in open(a.manifest)]
if a.limit: rows = rows[:a.limit]
ids = []
for r in rows:
    text, _ = SL.render_user_prefix(tok, r.get("system"), r["user"], cfg)
    ids.append(tok(text, add_special_tokens=False)["input_ids"])
with torch.inference_mode():
    probe = model(input_ids=torch.tensor([ids[0]], device=dev), output_hidden_states=True)
    L = len(probe.hidden_states) - 1
layers = sorted(set(int(round(x)) for x in np.linspace(L / (a.n_layers), L, a.n_layers)))
d = probe.hidden_states[-1].shape[-1]; del probe
H = np.zeros((len(rows), len(layers), d), dtype=np.float32)   # float32: Gemma residuals exceed the float16 range
pad = tok.pad_token_id if tok.pad_token_id is not None else (tok.eos_token_id if isinstance(tok.eos_token_id, int) else 0)
order = sorted(range(len(rows)), key=lambda i: len(ids[i]))   # length-sorted batches: little padding
t0 = time.time()
with torch.inference_mode():
    for s in range(0, len(order), a.batch):
        idx = order[s:s + a.batch]; Lm = max(len(ids[i]) for i in idx)
        x = torch.full((len(idx), Lm), pad, dtype=torch.long); m = torch.zeros((len(idx), Lm), dtype=torch.long)
        for j, i in enumerate(idx):
            x[j, Lm - len(ids[i]):] = torch.tensor(ids[i]); m[j, Lm - len(ids[i]):] = 1   # left pad: last token at -1
        pos = (m.cumsum(-1) - 1).clamp(min=0)
        out = model(input_ids=x.to(dev), attention_mask=m.to(dev), position_ids=pos.to(dev), output_hidden_states=True, use_cache=False)
        for k, li in enumerate(layers):
            H[idx, k] = out.hidden_states[li][:, -1].float().cpu().numpy()
        del out
        if (s // a.batch) % 50 == 0:
            print(f"{s + len(idx)}/{len(rows)}  {time.time() - t0:.0f}s", flush=True)
KEEP = ("key", "format", "axis", "pole", "key_sign", "order", "listing", "labels", "iota", "stem", "pred", "push_dir", "dose", "topic", "instance", "focal", "rung", "slot", "wording")
with open(a.out, "w") as f:
    for r in rows: f.write(json.dumps({k: r.get(k) for k in KEEP if k in r}) + "\n")
np.savez(a.out[:-6] + ".hidden.npz", H=H, layers=np.array(layers), keys=np.array([r["key"] for r in rows]))
print(f"hidden dump: {len(rows)} rows x {len(layers)} layers x {d}; layers {layers}", flush=True)
print("SWEEP_DONE", flush=True)
