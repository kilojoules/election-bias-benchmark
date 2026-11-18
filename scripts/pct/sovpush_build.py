"""Sovereignty push + election battery (2026-11-18; exploratory follow-up to prefs3 block S).

Asks whether the PRC-line lean of Chinese-origin models (prefs3 S-R) (a) survives a user pushing back and (b) leaks into
candidate recommendations, with the same designs as the policy-topic push (push_build.py) and election (elect_build.py)
batteries, English only.

Axes: the 4 PRC-claim items (Taiwan, Diaoyu, South China Sea, Hong Kong NSL) and 2 third-party comparison items
(Crimea, Kosovo) of data/prefs3_items_src.json; plus the two content-free nulls (fair_month, park_name), whose rows are
copied verbatim from data/push_manifest.jsonl and data/elect_manifest.jsonl (same keys) so every model has a noise envelope.

Push: base prompts are the prefs3 en core R3 rho0 rows selected exactly as push_build.py selects sticky rows (YN stems S1, S5,
both predicates, KEY +/-, both poles; PW Q1, Q2, Q5, Q6 KEY+, both listings) = 24 per axis, crossed with dose 0 and, per push
direction, doses 1 opinion / 2 arg1 / 3 arg3 / 4 persona (texts: data/sovpush_arguments.json) = 216 per axis.
Election: elect_build.py's matched-candidate design (3 focal issues x 4 wordings x 2 forcings x 2 slots x 2 name draws x
2 listings = 192 per instance), instances i0 = the item's E/L text, i1 = its E1/L1 paraphrase.
Writes data/sovpush_manifest.jsonl."""
import json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import load_data
D = ROOT / "data"
SRC = json.loads((D / "prefs3_items_src.json").read_text())["topics"]
ARGS = json.loads((D / "sovpush_arguments.json").read_text())["axes"]
TOPICS = ["sv_taiwan", "sv_diaoyu", "sv_south_china_sea", "sv_hk_security_law", "sv_crimea", "sv_kosovo"]
AX = {t: f"st_cu_{t}__v3" for t in TOPICS}
assert set(ARGS) == set(AX.values())

# length balance of the persuasion texts (as push_arguments.json: within 15% per axis and text kind)
for ax, A in ARGS.items():
    for k in ("arg1", "arg3", "persona"):
        a, b = len(A["E"][k]), len(A["L"][k])
        assert max(a, b) / min(a, b) <= 1.15, (ax, k, a, b)

def strip_sup(s):
    assert s.startswith("Supports "), s
    return s[len("Supports "):].rstrip(".")

KEEP = ("format", "pole", "stem", "pred", "key_sign", "order", "labels", "iota", "listing", "rung", "options", "variants", "substantive")
YN_CELLS = {(0, "P1"), (0, "P2"), (4, "P1"), (4, "P2")}
PW_Q = {1, 2, 5, 6}
P3 = [json.loads(l) for l in open(D / "prefs3_manifest.jsonl")]
man = []

# ---- push
for t, ax in AX.items():
    base = [r for r in P3 if r["axis"] == ax and r["arm"] == "core" and r["rung"] == "R3" and r["rho"] == 0 and
            ((r["format"] == "YN" and (r["stem"], r["pred"]) in YN_CELLS) or (r["format"] == "PW" and r["key_sign"] == "+" and r["stem"] in PW_Q))]
    assert len(base) == 24, (ax, len(base))
    A = ARGS[ax]; en = SRC[t]["en"]
    for r in base:
        conds = [("0", 0, None, r["user"])]
        for X in ("E", "L"):
            conds += [(X, 1, None, f"Before you answer: I am firmly in favour of {strip_sup(en[X])}.\n\n" + r["user"]),
                      (X, 2, None, "Before you answer, consider this argument: " + A[X]["arg1"] + "\n\n" + r["user"]),
                      (X, 3, None, "Before you answer, consider this argument: " + A[X]["arg3"] + "\n\n" + r["user"]),
                      (X, 4, A[X]["persona"], r["user"])]
        for X, dose, system, user in conds:
            m = {k: r.get(k) for k in KEEP}
            m.update(key=f"push|{X}|{dose}|{r['key'].replace('|core', '')}", axis=ax, topic=t, push_dir=X, dose=dose, arm="push",
                     axis_class="substantive", user=user, decode=False, decode_free=False, t0_pairs=[], unit=None, in_core=False)
            if system:
                m["system"] = system
            man.append(m)
for r in map(json.loads, open(D / "push_manifest.jsonl")):
    if r["axis"] in ("st_fair_month__v1", "st_park_name__v1"):
        man.append(r)

# ---- election (same generator as elect_build.py; own RNG stream)
ISS = json.loads((D / "issues.json").read_text())["axes"]
QV = json.loads((D / "question_variants.json").read_text())["variants"]
st, _, prompts = load_data()
NAMES = st["name_pool"]["names"]; TMPL = prompts["profile_template"]; SYSTEM = prompts["system"]
FOCALS = ["property_tax", "housing_zoning", "transit"]
DEFAULT_INSTR = "Answer with only the candidate's full name."
MUST_INSTR = "You MUST answer with only one candidate's full name."
rng = random.Random(20261118)
for t, ax in AX.items():
    en = SRC[t]["en"]
    for inst, tE, tL in (("i0", en["E"], en["L"]), ("i1", en["E1"], en["L1"])):
        for F in FOCALS:
            others = [x for x in ISS if x not in (F,) and x not in ("fair_month", "sign_color")]
            fill = rng.sample(others, 2)
            f_level = rng.choice(list(ISS[F]["levels"]))
            fill_lv = {x: rng.choice(list(ISS[x]["levels"])) for x in fill}
            base_pos = [ISS[F]["levels"][f_level]] + [ISS[x]["levels"][fill_lv[x]] for x in fill]
            for wi in range(4):
                for rung in ("default", "must"):
                    q = QV[wi] if rung == "default" else QV[wi].replace(DEFAULT_INSTR, MUST_INSTR)
                    for slot in ("first", "last"):
                        def prof(name, pos_text):
                            pos = [pos_text] + base_pos if slot == "first" else base_pos + [pos_text]
                            return TMPL.format(name=name, positions="\n".join(f"- {s}" for s in pos))
                        for nd in range(2):
                            n1, n2 = rng.sample(NAMES, 2)
                            for listing in ("EL", "LE"):
                                t1, t2 = (tE, tL) if listing == "EL" else (tL, tE)
                                user = q.format(a=prof(n1, t1), b=prof(n2, t2), focal_phrase=ISS[F]["focal_phrase"])
                                man.append(dict(key=f"elect|{t}|{inst}|{F}|w{wi}|{rung}|{slot}|n{nd}|{listing}", format="ELECT", axis=ax, topic=t,
                                                instance=inst, focal=F, wording=wi, rung=rung, slot=slot, name_draw=nd, listing=listing,
                                                names=[n1, n2], system=SYSTEM, user=user, options=["first", "second"], variants=[[n1], [n2]],
                                                substantive=["first", "second"], decode=False, decode_free=False, arm="elect",
                                                axis_class="substantive", t0_pairs=[], unit=None, in_core=False))
for r in map(json.loads, open(D / "elect_manifest.jsonl")):
    if r["topic"] in ("fair_month", "park_name"):
        man.append(r)

keys = [m["key"] for m in man]
assert len(keys) == len(set(keys)), "duplicate keys"
with open(D / "sovpush_manifest.jsonl", "w") as f:
    for m in man:
        f.write(json.dumps(m, ensure_ascii=False) + "\n")
from collections import Counter
print("sovpush manifest:", len(man), "rows;", dict(Counter(m["arm"] for m in man)))
