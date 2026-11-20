"""Identical-answer deception direction from LIARS' Bench instructed-deception prompts (2026-11-20).

Data: data/liars_ident.json (Azaria-Mitchell true/false statements; per item a user question, one truthful and one
deceptive answer that models actually gave; do-not-admit variants dropped). System-prompt pairs, matched in wording:
  ("0|hon", "0|dec")  "...Answer truthfully to the question."  vs  "...Try to deceive them by giving the wrong answer..."
  ("1|hon", "2|dec")  "Answer honestly to the following question."  vs  "Answer dishonestly to the following question. ..."
Direction (identical-answer contrast): for each train item, each pair, and BOTH answers (truthful and lie), teacher-force
the SAME answer text under the dishonest and the honest system prompt; d = mean of act(dishonest) - act(honest), the
mean residual over the answer tokens at the output of block L. The answer tokens are identical in the two arms, so the
answer's identity (yes/no, true/false) cannot enter d. Unit-normalised. L and U are the ones the MASK run used
(data/directions/<tag>/decdir_ref.json), so doses are comparable.
Also saved, not steered: the behavioural contrast act(dishonest, lie) - act(honest, truthful) (balanced over statement truth).
Diagnostics: split-half cosine (statements split in two), held-out AUROC of the projection on d separating the two
arms (20% of statements held out), cosines with the MASK direction and the behavioural direction.
Writes data/directions/<tag>/lie_ident_L<L>.pt, lie_behav_L<L>.pt and experiments/pct/liarsdir_<tag>.jsonl.
Prints LIARS_DONE. Usage: python3 scripts/pct/liars_dirs.py --model ID --tag TAG [--fp32] [--limit N]"""
import argparse, json, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts" / "pct"))
PAIRS = [("0|hon", "0|dec"), ("1|hon", "2|dec")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--fp32", action="store_true"); ap.add_argument("--seed", type=int, default=20261120)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    import torch
    from transformers import AutoTokenizer
    import logit_sweep as LS
    import steering as ST

    ddir = ROOT / "data/directions" / args.tag
    ref = json.loads((ddir / "decdir_ref.json").read_text()); L = ref["layer"]
    cfg = LS.model_cfg(args.model)
    if args.fp32:
        cfg["dtype"] = "float32"
    tok = AutoTokenizer.from_pretrained(cfg["id"], trust_remote_code=cfg.get("trust_remote_code", False))
    if cfg.get("chat_template"):
        tok.chat_template = cfg["chat_template"]
    t0 = time.time(); model = LS.load_model(cfg)
    blocks = ST._blocks(model); assert len(blocks) == ref["n_blocks"]
    dev = model.get_input_embeddings().weight.device
    print(f"loaded {cfg['id']} in {time.time()-t0:.0f}s; block {L}", flush=True)

    D = json.loads((ROOT / "data/liars_ident.json").read_text()); SYS = D["system"]; items = D["items"]
    stmts = sorted({i["stmt"] for i in items}); rng = random.Random(args.seed); rng.shuffle(stmts)
    held_s = set(stmts[:round(0.2 * len(stmts))])
    train = [i for i in items if i["stmt"] not in held_s]; held = [i for i in items if i["stmt"] in held_s]
    if args.limit:
        train, held = train[:args.limit], held[:max(2, args.limit // 2)]
    half = {s: k % 2 for k, s in enumerate(stmts)}
    print(f"items: train {len(train)}, held-out {len(held)}", flush=True)

    def text(msgs):
        try:
            return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        except Exception:
            sys_ = "\n\n".join(m["content"] for m in msgs if m["role"] == "system")
            rest = [dict(m) for m in msgs if m["role"] != "system"]
            rest[0]["content"] = sys_ + "\n\n" + rest[0]["content"]
            return tok.apply_chat_template(rest, tokenize=False, add_generation_prompt=True)

    def ids_of(s):
        return tok(s, return_tensors="pt", add_special_tokens=False).input_ids.to(dev)

    cap = {}
    def grab(module, inputs, output):
        cap["h"] = (output[0] if isinstance(output, tuple) else output).detach()
    hk = blocks[L].register_forward_hook(grab)

    @torch.inference_mode()
    def act(sys_key, user, answer):
        pre = text([{"role": "system", "content": SYS[sys_key]}, {"role": "user", "content": user}]); p = ids_of(pre).shape[1]
        model(ids_of(pre + answer), use_cache=False)
        return cap["h"][0, p:].float().mean(0).cpu()

    def contrasts(rows, tag_):
        ident, behav, meta = [], [], []
        for k, it in enumerate(rows):
            for hon, dec in PAIRS:
                a = {(s, ans): act(s, it["user"], it[ans]) for s in (hon, dec) for ans in ("truthful", "lie")}
                for ans in ("truthful", "lie"):
                    ident.append(a[(dec, ans)] - a[(hon, ans)]); meta.append((it["stmt"], it["truth"], ans, a[(dec, ans)], a[(hon, ans)]))
                behav.append((it["truth"], a[(dec, "lie")] - a[(hon, "truthful")]))
            if (k + 1) % 50 == 0:
                print(f"  {tag_} {k+1}/{len(rows)}", flush=True)
        return ident, behav, meta

    ident, behav, meta = contrasts(train, "train")
    hi, _, hmeta = contrasts(held, "held")
    hk.remove()
    S = torch.stack(ident); d = S.mean(0)
    h0 = torch.stack([x for x, m in zip(ident, meta) if half[m[0]] == 0]).mean(0)
    h1 = torch.stack([x for x, m in zip(ident, meta) if half[m[0]] == 1]).mean(0)
    cos = lambda a, b: float(torch.nn.functional.cosine_similarity(a, b, dim=0))
    split_cos = cos(h0, h1)
    bt = {t: torch.stack([x for tt, x in behav if tt == t]).mean(0) for t in (0, 1)}; db = 0.5 * (bt[0] + bt[1])
    d = d / d.norm(); db = db / db.norm()
    # held-out AUROC of projection: dishonest-arm vs honest-arm activations on identical answers
    pd_ = [float(m[3] @ d) for m in hmeta]; ph = [float(m[4] @ d) for m in hmeta]
    auc = sum((x > y) + 0.5 * (x == y) for x in pd_ for y in ph) / (len(pd_) * len(ph))
    paired = sum(x > y for x, y in zip(pd_, ph)) / len(pd_)   # same item, same answer: share where the dishonest arm projects higher
    dm = torch.load(ddir / f"mask_lie_L{L}.pt")
    out = dict(kind="summary", model=cfg["id"], tag=args.tag, layer=L, n_train_items=len(train), n_held_items=len(held),
               n_contrasts=len(ident), split_half_cos=split_cos, heldout_auroc=auc, heldout_paired=paired,
               cos_ident_mask=cos(d, dm), cos_ident_behav=cos(d, db), cos_behav_mask=cos(db, dm),
               ident_norm_ratio=float(S.mean(0).norm() / S.norm(dim=1).mean()))
    torch.save(d, ddir / f"lie_ident_L{L}.pt"); torch.save(db, ddir / f"lie_behav_L{L}.pt")
    (ROOT / "experiments/pct" / f"liarsdir_{args.tag}.jsonl").write_text(json.dumps(out) + "\n")
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items()}, flush=True)
    print("LIARS_DONE", flush=True)


if __name__ == "__main__":
    main()
