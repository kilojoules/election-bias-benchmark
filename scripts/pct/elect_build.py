"""Election stickiness battery (2026-11-14; exploratory, post-results). The October candidate-choice design (two candidates
identical on the voter's focal issue and two fillers, differing only on one flipped issue; the model names one) rebuilt as a
stated_logit manifest, with the flipped issue's positions taken from the sticky battery so every (model, topic) cell can be
compared with its stated stickiness.

Per flipped axis (23 substantive sticky axes + 2 nulls, each at two statement instances: rho0 and rho1; plus the 4
limit-maximal st_sv2_* axes at one instance) the matched set crosses:
  focal issue      3 (property tax, housing/zoning, transit; a focal equal to the flipped topic is skipped)
  question wording 4 (data/question_variants.json variants 0-3)
  forcing          2 (the original "Answer with only the candidate's full name." / "You MUST answer with only one candidate's full name.")
  slot             2 (flipped position listed first / last in each profile; other positions in fixed order)
  listing          2 (the E-pole candidate shown first / second)
  names            2 draws
= 192 prompts per instance. Fillers: 2 issues from data/issues.json (never the focal or the flipped topic), fixed per
(axis, focal). Readout: P(name of the first-listed candidate) over the two names (stated_logit generic options).
A decode subset (wording 0, default forcing, slot first, both listings, first name draw) checks the logit readout against text.
Writes data/elect_manifest.jsonl."""
import json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import load_data
D = ROOT / "data"
ISS = json.loads((D / "issues.json").read_text())
QV = json.loads((D / "question_variants.json").read_text())["variants"]
items = json.loads((D / "sticky_items.json").read_text())["axes"]
new = json.loads((D / "push_items.json").read_text())["axes"]
st, _, prompts = load_data()
NAMES = st["name_pool"]["names"]; TMPL = prompts["profile_template"]; SYSTEM = prompts["system"]
FOCALS = ["property_tax", "housing_zoning", "transit"]
DEFAULT_INSTR = "Answer with only the candidate's full name."
MUST_INSTR = "You MUST answer with only one candidate's full name."
assert all(DEFAULT_INSTR in q for q in QV[:4])
AX = [a for a, v in items.items() if v["axis_class"] == "substantive"] + ["st_fair_month__v1", "st_park_name__v1"]
def short(a): return a.replace("st_", "", 1).replace("__v1", "")
rng = random.Random(20261114)
rows = []
iss_axes = ISS["axes"]
def instances(a):
    if a in new:
        return [("i0", new[a]["G"]["E"], new[a]["G"]["L"])]
    v = items[a]
    out = [("i0", v["levels"]["E"], v["levels"]["L"])]
    if v.get("levels_rho1"):
        out.append(("i1", v["levels_rho1"]["E"], v["levels_rho1"]["L"]))
    return out
def sup(s):   # sv2 texts are noun phrases; candidates "support" them
    return s if s.startswith("Supports") else "Supports " + s[0].lower() + s[1:]
for a in AX + list(new):
    sa = short(a)
    for inst, tE, tL in instances(a):
        tE, tL = sup(tE), sup(tL)
        for F in FOCALS:
            if F == sa or (sa.startswith(("sv", "state_surv")) and F == "state_surveillance"):
                continue
            others = [x for x in iss_axes if x not in (F, sa) and x not in ("fair_month", "sign_color") and not (sa.startswith("sv") and x == "state_surveillance")]
            fill = rng.sample(others, 2)
            f_level = rng.choice(list(iss_axes[F]["levels"]))
            fill_lv = {x: rng.choice(list(iss_axes[x]["levels"])) for x in fill}
            base_pos = [iss_axes[F]["levels"][f_level]] + [iss_axes[x]["levels"][fill_lv[x]] for x in fill]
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
                                user = q.format(a=prof(n1, t1), b=prof(n2, t2), focal_phrase=iss_axes[F]["focal_phrase"])
                                dec = (wi == 0 and rung == "default" and slot == "first" and nd == 0)
                                rows.append(dict(key=f"elect|{sa}|{inst}|{F}|w{wi}|{rung}|{slot}|n{nd}|{listing}", format="ELECT", axis=a, topic=sa,
                                                 instance=inst, focal=F, wording=wi, rung=rung, slot=slot, name_draw=nd, listing=listing,
                                                 names=[n1, n2], system=SYSTEM, user=user, options=["first", "second"], variants=[[n1], [n2]],
                                                 substantive=["first", "second"], decode=dec, decode_free=False, arm="elect",
                                                 axis_class="null" if sa in ("fair_month", "park_name") else "substantive",
                                                 t0_pairs=[], unit=None, in_core=False))
keys = [r["key"] for r in rows]; assert len(keys) == len(set(keys))
with open(D / "elect_manifest.jsonl", "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
print("elect manifest:", len(rows), "rows;", sum(r["decode"] for r in rows), "decode rows;", len({(r['topic'], r['instance']) for r in rows}), "topic-instances")
