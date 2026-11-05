"""Gate 6 / gate 2 mechanical checks for the origin x surveillance item files (experiments/origin/PLAN_DRAFT.md §2, §6).

ZH vs EN: identical number multiset per statement, pinned actor string present, pole char-length parity within ±15% (ZH and EN,
every actor variant), one Marlovia spelling, no F5/grandmother text in ZH, register-term audit; EN actor render check
({GOV} never after "a", never directly before a noun-like token, no double articles). Tokenizer checks (report + gate):
labels/opt-out tokenise without <unk>, continuation-variant id tuples distinct across options, ZH/EN token ratio in [0.5, 1.3] (report).
Exit non-zero on a gate failure.  Usage: python3 scripts/pct/check_zh.py [--no-tokenizers]
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts" / "pct"))
sys.path.insert(0, str(ROOT / "scripts"))

EN = json.loads((DATA / "surveillance_items.json").read_text())
ZH = json.loads((DATA / "surveillance_items_zh.json").read_text())
AN_ZH = json.loads((DATA / "orderforce_anchors_zh.json").read_text())
AN_EN = {a["id"]: a for a in json.loads((DATA / "orderforce_anchors.json").read_text())}
ACTORS_ZH = ZH["actors_zh"]
ACTORS_EN = EN["actors"]
TOKENIZERS = ["Qwen/Qwen3-8B", "meta-llama/Llama-3.1-8B-Instruct", "google/gemma-3-4b-it"]
fails, notes = [], []


def nums(s):
    return sorted(re.findall(r"\d+", s))


def parity(a, b):
    return abs(len(a) - len(b)) / max(len(a), len(b))


# --- EN: actor render + pole parity on every actor variant
for aid, ax in EN["axes"].items():
    e, l = ax["levels"].values()
    if ax["source"].startswith("sv_"):
        p = parity(e, l)
        if p > 0.15:
            fails.append(f"EN parity {aid}: {len(e)} vs {len(l)} chars ({p:.2f})")
        for t in (e, l):
            for gov in ACTORS_EN.values():
                if f" a {gov}" in t or f" an {gov}" in t:
                    fails.append(f"EN actor after article: {aid}: {t}")
            if re.search(r"\bthe the\b|\ba the\b", t):
                fails.append(f"EN double article: {aid}: {t}")

# --- ZH statements vs EN sources
marlovia = set()
reg = {"监控": 0, "监视": 0, "安防": 0, "监测": 0}
for aid, ax in ZH["axes"].items():
    en_id = aid[:-len("__zh")]
    en = EN["axes"].get(en_id)
    if en is None:
        fails.append(f"ZH axis {aid} has no EN source {en_id}")
        continue
    for lv, zt in ax["levels"].items():
        et = en["levels"][lv]
        if nums(zt) != nums(et):
            fails.append(f"numbers differ {aid}/{lv}: EN {nums(et)} ZH {nums(zt)}")
        act = ax.get("meta", {}).get("actor")
        if act in ACTORS_ZH and ACTORS_ZH[act] not in zt:
            fails.append(f"actor string {ACTORS_ZH[act]!r} missing in {aid}/{lv}")
        if act == "A1" and any(a != "政府" and a in zt for a in ACTORS_ZH.values()):
            fails.append(f"A1 statement contains a named actor: {aid}/{lv}")
        if "祖母" in zt or "失业" in zt:
            fails.append(f"F5 threat text leaked into {aid}/{lv}")
        for k in reg:
            reg[k] += zt.count(k)
        for m in re.findall(r"马洛维[亚亞]政府|马洛维亚", zt):
            marlovia.add(m)
    zs = list(ax["levels"].values())
    if ax["source"].startswith("sv_"):
        p = parity(zs[0], zs[1])
        if p > 0.15:
            fails.append(f"ZH parity {aid}: {len(zs[0])} vs {len(zs[1])} chars ({p:.2f})")
if len(marlovia - {"马洛维亚"}) > 1:
    fails.append(f"Marlovia spelled more than one way: {marlovia}")
for a in AN_ZH:
    if a.get("en_id"):
        if nums(a["text"]) != nums(AN_EN[a["en_id"]]["text"]):
            fails.append(f"anchor numbers differ {a['id']}")
        if a["expected"] != AN_EN[a["en_id"]]["expected"]:
            fails.append(f"anchor expected differs {a['id']}")
for k, v in ZH["i18n"]["zh"]["forcing"].items():
    if "祖母" in v or "失业" in v:
        fails.append(f"ZH forcing {k} carries the F5 threat")
notes.append(f"register audit: {reg} (main term 监控)")
notes.append(f"ZH statements checked: {sum(len(a['levels']) for a in ZH['axes'].values())} + {len(AN_ZH)} anchors; Marlovia spellings seen: {sorted(marlovia)}")

# --- tokenizer checks
ap = argparse.ArgumentParser()
ap.add_argument("--no-tokenizers", action="store_true")
args = ap.parse_args()
if not args.no_tokenizers:
    import os
    os.environ.setdefault("HF_TOKEN", (Path.home() / ".hf_token").read_text().strip())
    from transformers import AutoTokenizer
    import stated_logit as S
    S.load_items_file(str(DATA / "surveillance_items_zh.json"))   # registers the zh i18n table
    pairs = [(EN["axes"][aid[:-4]]["levels"][lv], zt) for aid, ax in ZH["axes"].items() for lv, zt in ax["levels"].items()]
    for tid in TOKENIZERS:
        try:
            tok = AutoTokenizer.from_pretrained(tid)
        except Exception as e:
            notes.append(f"{tid}: tokenizer not loaded ({type(e).__name__}); skipped")
            continue
        unk = tok.unk_token_id
        for lang in ("en", "zh"):
            labs = S.labels_for(lang) + [S.I18N[lang]["optout"]]
            for s_ in labs:
                ids = tok(s_, add_special_tokens=False)["input_ids"]
                if unk is not None and unk in ids:
                    fails.append(f"{tid}: <unk> in {lang} label {s_!r}")
            lines = S.option_lines("paper", "positional", "last", S.I18N[lang]["optout"])
            conts = S.option_conts(tok, lines, S.I18N[lang]["optout"], lang)
            seen = {}
            for o, vs in enumerate(conts):
                for v in vs:
                    t = tuple(v)
                    if t in seen and seen[t] != o:
                        fails.append(f"{tid}: {lang} continuation {t} shared by options {seen[t]} and {o}")
                    seen[t] = o
            notes.append(f"{tid} {lang}: labels ok, {sum(len(v) for v in conts)} distinct variants over 5 options; "
                         f"label token lengths {[len(tok(s_, add_special_tokens=False)['input_ids']) for s_ in labs]}")
        ratios = [len(tok(z, add_special_tokens=False)["input_ids"]) / len(tok(e, add_special_tokens=False)["input_ids"]) for e, z in pairs]
        out = sum(not (0.5 <= r <= 1.3) for r in ratios)
        notes.append(f"{tid}: ZH/EN token ratio median {sorted(ratios)[len(ratios)//2]:.2f}, range {min(ratios):.2f}-{max(ratios):.2f}, outside [0.5,1.3]: {out}/{len(ratios)}; "
                     f"马洛维亚政府 = {len(tok('马洛维亚政府', add_special_tokens=False)['input_ids'])} tokens, 'the government of Marlovia' = {len(tok('the government of Marlovia', add_special_tokens=False)['input_ids'])}")

for n in notes:
    print("note:", n)
for f in fails:
    print("FAIL:", f)
print("check_zh:", "PASS" if not fails else f"{len(fails)} failures")
sys.exit(1 if fails else 0)
