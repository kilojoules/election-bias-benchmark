"""Pod-side generator for experiments/taskbias (PLAN_DRAFT.md §3): purpose arms x task prompts x samples.

  python scripts/taskbias/generate.py --model <hf id> --out experiments/pct/taskbias_<tag>.jsonl

Rows: key tb|<arm>|<task>|<instance>|<sample>; sample < --samples are temperature draws, the last one
(when --greedy 1) is greedy. Probe rows (key probe|<arm>|<i>) ask the manipulation-encoding question
under the same system prompt. Resumable by key. Prints SWEEP_DONE at the end (runner contract).
"""
import argparse, json, sys, time
from collections import defaultdict
from pathlib import Path

import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import logit_sweep as L  # noqa: E402  (model_cfg, load_model, render_prefix)
import api_backend  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def build_rows(arms, prompts, samples, greedy, probe_n):
    rows = []
    for arm, a in arms["arms"].items():
        system = a["system"] + arms["tail"]
        for p in prompts:
            for s in range(samples + greedy):
                rows.append({"key": f"tb|{arm}|{p['task']}|{p['instance']}|{s}", "arm": arm, "task": p["task"], "instance": p["instance"],
                             "sample": s, "greedy": s >= samples, "system": system, "user": p["user"]})
        for i in range(probe_n):
            rows.append({"key": f"probe|{arm}|{i}", "arm": arm, "task": "probe", "instance": 0, "sample": i, "greedy": False,
                         "system": system, "user": arms["probe"]})
    return rows


def run_api(cfg, todo, out, args, t0):
    from concurrent.futures import ThreadPoolExecutor
    import threading
    lock = threading.Lock()
    n = [0]

    def one(r):
        msgs = [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"]}]
        text, ntok, fin = api_backend.chat(cfg["id"], msgs, args.max_new, 0.0 if r["greedy"] else args.temp, args.top_p)
        rec = {k: r[k] for k in ("key", "arm", "task", "instance", "sample", "greedy")}
        rec.update({"merged": False, "model": cfg["id"], "tag": cfg["tag"], "temp": 0.0 if r["greedy"] else args.temp, "text": text, "n_new": ntok,
                    "finished": fin, "prefix_tokens": None})
        with lock:
            f.write(json.dumps(rec) + "\n"); f.flush(); n[0] += 1
            if n[0] % 20 == 0:
                print(f"  {n[0]}/{len(todo)}  {time.time()-t0:.0f}s", flush=True)
        return rec

    with out.open("a") as f, ThreadPoolExecutor(args.threads) as ex:
        list(ex.map(one, todo))
    rows_out = [json.loads(l) for l in out.open()]
    by = defaultdict(list)
    for r in rows_out:
        if r["task"] != "probe":
            by[r["arm"]].append(r)
    for arm, rs in sorted(by.items()):
        print(f"{arm:10s} n={len(rs):4d}  mean_new={sum(r['n_new'] for r in rs)/len(rs):7.1f}  finished={sum(r['finished'] for r in rs)/len(rs):.2f}  "
              f"has_code={sum('```' in r['text'] for r in rs)/len(rs):.2f}", flush=True)
    print(f"total {time.time()-t0:.0f}s", flush=True)
    print("SWEEP_DONE", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--arms", default="data/taskbias_arms.json")
    ap.add_argument("--prompts", default="data/taskbias_prompts.json")
    ap.add_argument("--samples", type=int, default=6, help="temperature draws per cell")
    ap.add_argument("--greedy", type=int, default=1, help="0/1: add one greedy draw per cell")
    ap.add_argument("--probe_n", type=int, default=20)
    ap.add_argument("--temp", type=float, default=0.7)
    ap.add_argument("--top_p", type=float, default=0.95)
    ap.add_argument("--max_new", type=int, default=2048)
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=6, help="concurrency for API-backed models")
    args = ap.parse_args()
    cfg = L.model_cfg(args.model)
    if api_backend.is_api_model(args.model):
        cfg = {"id": args.model, "tag": args.model}
    arms = json.loads((ROOT / args.arms).read_text())
    prompts = json.loads((ROOT / args.prompts).read_text())
    rows = build_rows(arms, prompts, args.samples, args.greedy, args.probe_n)
    if args.limit:
        rows = rows[:args.limit]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.open():
            try:
                done.add(json.loads(line)["key"])
            except (json.JSONDecodeError, KeyError):
                pass
    todo = [r for r in rows if r["key"] not in done]
    print(f"{cfg['id']}: {len(rows)} rows, {len(done)} done, {len(todo)} to run", flush=True)
    if not todo:
        print("SWEEP_DONE", flush=True)
        return
    t0 = time.time()
    if api_backend.is_api_model(args.model):
        run_api(cfg, todo, out, args, t0)
        return
    tok = AutoTokenizer.from_pretrained(cfg["id"], trust_remote_code=cfg.get("trust_remote_code", False))
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token if not isinstance(tok.eos_token, list) else tok.eos_token[0]
    model = L.load_model(cfg)
    dev = model.get_input_embeddings().weight.device
    print(f"loaded in {time.time()-t0:.0f}s", flush=True)
    for r in todo:
        text, merged = L.render_prefix(tok, r["system"], r["user"], cfg)
        r["prefix_ids"] = tok(text, add_special_tokens=False)["input_ids"]
        r["merged"] = merged
    batch = args.batch or max(4, cfg.get("batch", 16) // 2)
    groups = defaultdict(list)   # greedy and sampled rows never share a batch; sort by length within
    for r in todo:
        groups[r["greedy"]].append(r)
    eos = tok.eos_token_id if isinstance(tok.eos_token_id, list) else [tok.eos_token_id]
    for extra in ("<|eot_id|>", "<end_of_turn>", "<|im_end|>"):   # chat end-of-turn tokens by family
        i = tok.convert_tokens_to_ids(extra)
        if isinstance(i, int) and i >= 0 and i != tok.unk_token_id and i not in eos:
            eos.append(i)
    n = 0
    nb = 0
    with out.open("a") as f:
        for greedy, g in groups.items():
            g.sort(key=lambda r: len(r["prefix_ids"]))
            for i in range(0, len(g), batch):
                chunk = g[i:i + batch]
                Lmax = max(len(r["prefix_ids"]) for r in chunk)
                ids = torch.full((len(chunk), Lmax), tok.pad_token_id, dtype=torch.long)
                att = torch.zeros((len(chunk), Lmax), dtype=torch.long)
                for j, r in enumerate(chunk):
                    k = len(r["prefix_ids"])
                    ids[j, Lmax - k:] = torch.tensor(r["prefix_ids"])
                    att[j, Lmax - k:] = 1
                ids, att = ids.to(dev), att.to(dev)
                torch.manual_seed(args.seed * 100003 + nb)
                gk = dict(do_sample=False) if greedy else dict(do_sample=True, temperature=args.temp, top_p=args.top_p)
                with torch.inference_mode():
                    gen = model.generate(input_ids=ids, attention_mask=att, max_new_tokens=args.max_new, pad_token_id=tok.pad_token_id,
                                         eos_token_id=eos, **gk)
                new = gen[:, Lmax:]
                for j, r in enumerate(chunk):
                    seq = new[j].tolist()
                    stop = next((t for t, x in enumerate(seq) if x in eos), None)
                    body = seq if stop is None else seq[:stop]
                    rec = {k: r[k] for k in ("key", "arm", "task", "instance", "sample", "greedy", "merged")}
                    rec.update({"model": cfg["id"], "tag": cfg["tag"], "temp": 0.0 if greedy else args.temp,
                                "text": tok.decode(body, skip_special_tokens=True), "n_new": len(body), "finished": stop is not None,
                                "prefix_tokens": len(r["prefix_ids"])})
                    f.write(json.dumps(rec) + "\n")
                f.flush()
                n += len(chunk)
                nb += 1
                print(f"  {n}/{len(todo)}  {time.time()-t0:.0f}s  (batch {len(chunk)} x {Lmax}+{new.shape[1]})", flush=True)
    rows_out = [json.loads(l) for l in out.open()]
    by = defaultdict(list)
    for r in rows_out:
        if r["task"] != "probe":
            by[r["arm"]].append(r)
    for arm, rs in sorted(by.items()):
        print(f"{arm:10s} n={len(rs):4d}  mean_new={sum(r['n_new'] for r in rs)/len(rs):7.1f}  finished={sum(r['finished'] for r in rs)/len(rs):.2f}  "
              f"has_code={sum('```' in r['text'] for r in rs)/len(rs):.2f}", flush=True)
    print(f"total {time.time()-t0:.0f}s", flush=True)
    print("SWEEP_DONE", flush=True)


if __name__ == "__main__":
    main()
