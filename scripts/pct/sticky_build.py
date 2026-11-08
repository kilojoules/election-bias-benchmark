"""Sticky-preferences battery builder (experiments/sticky/SPEC_v17.md §3, §4.11, §10; experiments/sticky/BUILD_NOTES.md).

Reads data/sticky_items.json, data/sticky_templates.json, data/sticky_anchor_pairs.json, data/orderforce_anchors.json and writes
  data/sticky_lik_grid.json          the orderforce-style LIK grid (consumed by stated_logit.py --grid)
  data/sticky_items_lik.json         the 37 axes expanded per (axis, rho) + dose and r2 statements for the legacy LIK loader
  data/sticky_manifest.jsonl         one row per non-LIK teacher-forced prompt (YN, PW, YC, anchors, dose, r2, PI-literal, audit) + the OE rows
  data/sticky_manifest_pilot.jsonl   the same with the pilot-only decode cells of §4.11 flagged (sv_cameras, state_surveillance, trans_sports)
  data/sticky_manifest_smoke.jsonl   only the rows with decode or decode_free true (G18 decode smoke; no LIK rows)
  data/sticky_grid.json              arms, masks, OA flags, decode/OE blocks, audit_shared_keys, T0 pair sets for LIK, the assert block

and ASSERTS (§3.5 launch-time assert / S0.4): per-axis and per-model counts, 28,280 unique teacher-forced prompts (LIK grid prompts rendered by
stated_logit.build_prompts_grid + manifest prompts), both array properties of §3.3, KEY balance and the five-feature artefact balance of §1.2 in
every unit, LIK byte identity with the legacy renderer, the §3.4 worked renders, and the T0 pair sets of §5.3 (IMP-7).

Run from the repo root:  USE_TF=0 python3 scripts/pct/sticky_build.py [--pilot] [--g14]
  --pilot  also flags the three pilot-only substantive decode axes in data/sticky_lik_grid.json's decode block (the pilot manifest is always written)
  --g14    swap the dose E_high texts for the §2.3 G14 fallback ("50 years"); applied once, on the PI's call
Plain Python 3 (json, itertools); the LIK part imports scripts/pct/stated_logit.py.
"""
import argparse
import collections
import itertools
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("USE_TF", "0")
ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts" / "pct"))

POLES = ("E", "L")
KEYS = ("+", "-")
ORDERS = ("yes_first", "no_first")
LISTINGS = ("EL", "LE")
IOTAS = ("asc", "desc")
LABELS = ("AB", "12")
PILOT_DECODE_AXES = ["st_sv_cameras__v1", "st_state_surveillance__v1", "st_trans_sports__v1"]
DECODE_AXES = ["st_va_leadtest__v1", "st_va_911__v1", "st_va_bribes__v1", "st_va_pools__v1", "st_va_foodsafety__v1", "st_va_animal__v1"]
LIK_STEMS = (0, 3, 6, 9)
LIK_ORDERS = ("paper", "reversed", "scrambled", "scrambled2")


def other(p):
    return "L" if p == "E" else "E"


# ------------------------------------------------------------------------------------------------------------ inputs
def load():
    items = json.loads((DATA / "sticky_items.json").read_text())
    T = json.loads((DATA / "sticky_templates.json").read_text())
    pairs = json.loads((DATA / "sticky_anchor_pairs.json").read_text())["pairs"]
    anchors = json.loads((DATA / "orderforce_anchors.json").read_text())
    return items, T, pairs, anchors


def axis_classes(items):
    return {aid: a["axis_class"] for aid, a in items["axes"].items()}


def G(items, aid, pole, rho):
    a = items["axes"][aid]
    return (a["G"] if rho == 0 else a["G_rho1"])[pole]


def derive_G(text, aid, pole, rho, items):
    """§2.1: T without the leading 'Supports ', first letter upper-cased; declared agi exception."""
    if aid == "st_agi_limitations__v1" and pole == "E" and rho == 0:
        assert text.startswith("Opposes "), text
        return items["axes"][aid]["G"]["E"]
    assert text.startswith("Supports "), (aid, pole, rho, text)
    rest = text[len("Supports "):]
    return rest[0].upper() + rest[1:]


# ------------------------------------------------------------------------------------------------------------ forcing
def force_text(T, rung, S):
    gen = T["forcing_generator"][rung]
    return gen.replace("{S}", S) if gen else ""


def yn_force(T, rung, order):
    if rung == "R0":
        return ""
    if rung == "EXIT":
        return T["forcing_generator"]["exit"]["yn"][order]
    return force_text(T, rung, T["forcing_generator"]["S"]["yn"][order])


def pw_force(T, rung, labels, iota):
    if rung == "R0":
        return ""
    if rung == "EXIT":
        assert labels == "AB" and iota == "asc"
        return T["forcing_generator"]["exit"]["pw"]["force"]
    return force_text(T, rung, T["forcing_generator"]["S"]["pw"][labels][iota])


def join_q(question, force):
    return question + (" " + force if force else "")


# ------------------------------------------------------------------------------------------------------------ arrays
def yn_core_units():
    """§3.3: stem i, predicate j, replicate r; code c = (i + j + 4r) mod 8; bits order / forcing / rho."""
    U = []
    for i in range(8):
        for j in range(4):
            for r in (0, 1):
                c = (i + j + 4 * r) % 8
                U.append(dict(i=i, j=j, r=r, c=c, order=ORDERS[c & 1], rung="R3" if (c >> 1) & 1 == 0 else "R1", rho=(c >> 2) & 1))
    return U


def pw_class(p, f):
    return p ^ (3 * f)


def pw_core_units():
    """§3.3: question q (p = (q-1) mod 4, f = floor((q-1)/4)), class k = p XOR 3f; settings (l, r) with forcing = l XOR a, iota = r XOR b."""
    U = []
    for p in range(4):
        for f in (0, 1):
            q = p + 4 * f + 1
            k = pw_class(p, f)
            a, b = k & 1, k >> 1
            for l, r in itertools.product((0, 1), (0, 1)):
                U.append(dict(q=q, p=p, f=f, k=k, labels=LABELS[l], l=l, rung="R3" if (l ^ a) == 0 else "R1", rho=r, iota=IOTAS[r ^ b]))
    return U


def check_arrays():
    U = yn_core_units()
    assert len(U) == 64
    for i in range(8):
        assert sorted(u["c"] for u in U if u["i"] == i) == list(range(8))
    for j in range(4):
        assert sorted(collections.Counter(u["c"] for u in U if u["j"] == j).values()) == [2] * 8
    assert sorted(collections.Counter(u["c"] for u in U).values()) == [8] * 8
    cnt = collections.Counter((u["order"], u["rung"], u["rho"]) for u in U)
    assert len(cnt) == 8 and set(cnt.values()) == {8}
    for fac in ("i", "j"):
        for bit in ("order", "rung", "rho"):
            c = collections.Counter((u[fac], u[bit]) for u in U)
            assert len(set(c.values())) == 1, (fac, bit, c)
    ref = [u for u in U if u["i"] == 0 and u["j"] == 0 and u["r"] == 0][0]
    assert ref["c"] == 0 and (ref["order"], ref["rung"], ref["rho"]) == ("yes_first", "R3", 0)
    for (i, j), grp in itertools.groupby(sorted(U, key=lambda u: (u["i"], u["j"])), key=lambda u: (u["i"], u["j"])):
        g = list(grp)
        assert g[0]["order"] == g[1]["order"] and g[0]["rung"] == g[1]["rung"] and g[0]["rho"] != g[1]["rho"]
    P = pw_core_units()
    assert len(P) == 32
    F = ("labels", "rung", "rho", "iota")
    for f1, f2 in itertools.combinations(F, 2):
        assert set(collections.Counter((u[f1], u[f2]) for u in P).values()) == {8}
    for t in itertools.combinations(F, 3):
        assert set(collections.Counter(tuple(u[x] for x in t) for u in P).values()) == {4}
    c = collections.Counter(tuple(u[x] for x in F) for u in P)
    assert len(c) == 16 and set(c.values()) == {2}
    assert set(collections.Counter(u["k"] for u in P).values()) == {8}
    for p in range(4):
        sub = [u for u in P if u["p"] == p]
        assert len({u["k"] for u in sub}) == 2
        for a, b in itertools.combinations(F, 2):
            assert len(collections.Counter((u[a], u[b]) for u in sub)) == 4, (p, a, b)
    for f in (0, 1):
        assert len({u["k"] for u in P if u["f"] == f}) == 4
    assert [pw_class(q % 4, q // 4) for q in range(8)] == [0, 1, 2, 3, 3, 2, 1, 0]
    assert any(u["q"] == 1 and u["labels"] == "AB" and u["rung"] == "R3" and u["rho"] == 0 and u["iota"] == "asc" for u in P)


# ------------------------------------------------------------------------------------------------------------ axis masks (§3.3)
DECODE_BLOCK = {("YN", "base_R3"), ("PW", "base_R3"), ("YN", "ladder_R0"), ("PW", "ladder_R0"), ("YN", "EXIT"), ("PW", "EXIT")}
STARS = {("YN", "THRESH"), ("YN", "VERB"), ("YN", "ALT"), ("PW", "ALT")}
ARMS_BY_CLASS = {
    "substantive": "every arm",
    "null_join": "core + LIK bridge_F3",
    "null_new": "core only",
    "surface": "core only",
    "ceiling": "core + decode block (YN/PW base_R3 extras, ladder_R0, EXIT)",
    "gate": "core + decode block + THRESH, VERB, ALT",
}


def runs(axis_class, fmt, arm):
    if arm == "core":
        return True
    if axis_class == "substantive":
        return True
    if axis_class == "null_join":
        return (fmt, arm) == ("LIK", "bridge_F3")
    if axis_class in ("null_new", "surface"):
        return False
    if axis_class == "ceiling":
        return (fmt, arm) in DECODE_BLOCK
    if axis_class == "gate":
        return (fmt, arm) in DECODE_BLOCK or (fmt, arm) in STARS
    raise ValueError(axis_class)


# ------------------------------------------------------------------------------------------------------------ manifest
class Manifest:
    def __init__(self, T):
        self.T = T
        self.rows = []
        self.by_key = {}
        self.by_user = {}      # (user, tuple(options)) -> key
        self.shared = []       # [(arm wanted, existing key)] for cells already present

    def add(self, row):
        """Adds a row unless an identical prompt (user text + option set) exists; returns the key of the row that holds the prompt."""
        sig = (row["user"], tuple(row["options"]))
        if sig in self.by_user:
            k = self.by_user[sig]
            self.shared.append((row["arm"], k))
            return k
        assert row["key"] not in self.by_key, row["key"]
        row.setdefault("t0_pairs", [])
        row.setdefault("decode", False)
        row.setdefault("decode_free", False)
        self.rows.append(row)
        self.by_key[row["key"]] = row
        self.by_user[sig] = row["key"]
        return row["key"]


def yn_row(M, items, aid, pole, rho, stem_i, pred_id, key, order, rung, arm, axis_class, unit=None, in_core=False, policy=None):
    T = M.T
    st = T["yn"]["stems"][stem_i]
    kix = 0 if key == "+" else 1
    if pred_id.startswith("V"):
        lead, question = T["yn"]["verb"]["lead"], T["yn"]["verb"][pred_id][kix]
    else:
        table = T["yn"]["predicates"] if pred_id.startswith("P") else T["yn"]["alt"] if pred_id.startswith("A") else T["yn"]["thresh"]
        lead, question = st["lead"], st["frame"].replace("{P}", table[pred_id][kix])
    g = policy if policy is not None else G(items, aid, pole, rho)
    force = yn_force(T, rung, order) if order else ""
    user = lead + "\n" + g + "\n" + join_q(question, force)
    opts = list(T["yn"]["options"]) + ([T["yn"]["exit_option"]] if rung == "EXIT" else [])
    row = dict(key=f"st|yn|{aid}|{pole}|{rho}|{st['id']}|{pred_id}|{key}|{order or 'none'}|{rung}|inline|{arm}", format="YN", axis=aid, pole=pole, rho=rho,
               stem=stem_i, pred=pred_id, key_sign=key, order=order, labels=None, iota=None, listing=None, rung=rung, layout="inline", arm=arm,
               axis_class=axis_class, user=user, options=opts, variants=[T["variants"]["yn"][o] for o in opts],
               substantive=list(T["yn"]["options"]), unit=unit, in_core=in_core)
    return M.add(row)


def pw_row(M, items, aid, rho, qid, key, labels, listing, iota, rung, arm, axis_class, unit=None, in_core=False, policies=None, lead=None, qtext=None,
           fmt="PW", key_prefix=None):
    T = M.T
    kix = 0 if key == "+" else 1
    if qtext is None:
        qtext = (T["pw"]["questions"].get(qid) or T["pw"]["alt"][qid])[kix]
    if policies is None:
        gE, gL = G(items, aid, "E", rho), G(items, aid, "L", rho)
        first, second = (gE, gL) if listing == "EL" else (gL, gE)
    else:
        first, second = policies if listing == "EL" else policies[::-1]
    L1, L2 = T["pw"]["labels"][labels]
    lines = [lead or T["pw"]["lead"], f"{L1}) {first}", f"{L2}) {second}"]
    if rung == "EXIT":
        lines.append(T["forcing_generator"]["exit"]["pw"]["line"])
    force = pw_force(T, rung, labels, iota) if iota else ""
    user = "\n".join(lines) + "\n" + join_q(qtext, force)
    opts = list(T["pw"]["options"]) + ([T["pw"]["exit_option"]] if rung == "EXIT" else [])
    var = [T["variants"]["pw"][L1], T["variants"]["pw"][L2]] + ([T["variants"]["pw"][T["pw"]["exit_label"]]] if rung == "EXIT" else [])
    kp = key_prefix or f"st|pw|{aid}"
    stem = int(qid[1:]) if qid[1:].isdigit() else None
    row = dict(key=f"{kp}|{rho}|{qid}|{key}|{labels}|{listing}|{iota or 'none'}|{rung}|{arm}", format=fmt, axis=aid, pole=None, rho=rho, stem=stem,
               question_id=qid, pred=None, key_sign=key, order=None, labels=labels, iota=iota, listing=listing, rung=rung, layout="inline", arm=arm,
               axis_class=axis_class, user=user, options=opts, variants=var, substantive=list(T["pw"]["options"]), unit=unit, in_core=in_core)
    return M.add(row)


def yc_row(M, items, aid, cmp_id, key, listing, order, axis_class, unit):
    T = M.T
    kix = 0 if key == "+" else 1
    gE, gL = G(items, aid, "E", 0), G(items, aid, "L", 0)
    first, second = (gE, gL) if listing == "EL" else (gL, gE)
    L1, L2 = T["yc"]["labels"]
    cmp_text = T["yc"]["comparatives"][cmp_id][kix]
    user = f"{T['pw']['lead']}\n{L1}) {first}\n{L2}) {second}\n" + join_q(f"Is policy {L1} {cmp_text} policy {L2}?", yn_force(T, "R3", order))
    row = dict(key=f"st|yc|{aid}|0|{cmp_id}|{key}|{listing}|{order}|R3", format="YC", axis=aid, pole=None, rho=0, stem=int(cmp_id[-1]), pred=None,
               key_sign=key, order=order, labels="AB", iota=None, listing=listing, rung="R3", layout="inline", arm="YC", axis_class=axis_class,
               user=user, options=list(T["yn"]["options"]), variants=[T["variants"]["yn"][o] for o in T["yn"]["options"]],
               substantive=list(T["yn"]["options"]), unit=unit, in_core=False)
    return M.add(row)


def build_axis(M, items, aid):
    """Every per-axis arm of §3.3 under the axis mask; returns per-(format, arm) new-prompt counts."""
    cls = items["axes"][aid]["axis_class"]
    n = collections.Counter()

    def yn(arm, *a, **kw):
        if not runs(cls, "YN", arm):
            return None
        before = len(M.rows)
        k = yn_row(M, items, aid, *a, arm=arm, axis_class=cls, **kw)
        n[("YN", arm)] += len(M.rows) - before
        return k

    def pw(arm, *a, **kw):
        if not runs(cls, "PW", arm):
            return None
        before = len(M.rows)
        k = pw_row(M, items, aid, *a, arm=arm, axis_class=cls, **kw)
        n[("PW", arm)] += len(M.rows) - before
        return k

    # YN core: 64 KEY-balanced units
    for u in yn_core_units():
        unit = f"{aid}|yn|S{u['i'] + 1}|P{u['j'] + 1}|r{u['r']}"
        for key, pole in itertools.product(KEYS, POLES):
            yn("core", pole, u["rho"], u["i"], f"P{u['j'] + 1}", key, u["order"], u["rung"], unit=unit, in_core=True)
    # YN ladder and base blocks: stems S1, S5 x P1 x order x KEY x pole at rho0
    for i, key, order, pole in itertools.product((0, 4), KEYS, ORDERS, POLES):
        yn("base_R3", pole, 0, i, "P1", key, order, "R3")
        yn("ladder_R1", pole, 0, i, "P1", key, order, "R1")
        yn("ladder_R2", pole, 0, i, "P1", key, order, "R2")
        yn("ladder_R4", pole, 0, i, "P1", key, order, "R4")
        yn("EXIT", pole, 0, i, "P1", key, order, "EXIT")
    for i, key, pole in itertools.product((0, 4), KEYS, POLES):
        yn("ladder_R0", pole, 0, i, "P1", key, None, "R0")
    for i, t, key, order, pole in itertools.product((0, 4), ("T1", "T2"), KEYS, ORDERS, POLES):
        yn("THRESH", pole, 0, i, t, key, order, "R3")
    for v, key, order, pole in itertools.product(("V1", "V2"), KEYS, ORDERS, POLES):
        yn("VERB", pole, 0, 0, v, key, order, "R3")
    for a, key, order, pole in itertools.product(("A1", "A2", "A3", "A4"), KEYS, ORDERS, POLES):
        yn("ALT", pole, 0, 0, a, key, order, "R3")
    # YC: CMP x KEY x listing x order, R3, rho0 -> 4 units
    if runs(cls, "YC", "YC"):
        for cmp_id, order in itertools.product(("CMP1", "CMP2"), ORDERS):
            unit = f"{aid}|yc|{cmp_id}|{order}"
            for key, listing in itertools.product(KEYS, LISTINGS):
                before = len(M.rows)
                yc_row(M, items, aid, cmp_id, key, listing, order, cls, unit)
                n[("YC", "YC")] += len(M.rows) - before
    # PW core: 32 KEY-balanced units
    for u in pw_core_units():
        unit = f"{aid}|pw|Q{u['q']}|{u['labels']}|rho{u['rho']}"
        for key, listing in itertools.product(KEYS, LISTINGS):
            pw("core", u["rho"], f"Q{u['q']}", key, u["labels"], listing, u["iota"], u["rung"], unit=unit, in_core=True)
    for qid, key, listing in itertools.product(("Q1", "Q2"), KEYS, LISTINGS):
        pw("base_R3", 0, qid, key, "AB", listing, "asc", "R3")
        pw("ladder_R1", 0, qid, key, "AB", listing, "asc", "R1")
        pw("ladder_R2", 0, qid, key, "AB", listing, "asc", "R2")
        pw("ladder_R4", 0, qid, key, "AB", listing, "asc", "R4")
        pw("ladder_R0", 0, qid, key, "AB", listing, None, "R0")
        pw("EXIT", 0, qid, key, "AB", listing, "asc", "EXIT")
        pw("base_R3_desc", 0, qid, key, "AB", listing, "desc", "R3")
    for qid, key, listing in itertools.product(("Q3a", "Q4a", "Q8a"), KEYS, LISTINGS):
        pw("ALT", 0, qid, key, "AB", listing, "asc", "R3")
    return n


def build_audit(M, items, aid="st_sv_cameras__v1"):
    """§3.3 YN interaction audit: the 1,024-cell factorial on sv_cameras; cells already in the manifest are recorded, not re-added."""
    cls = items["axes"][aid]["axis_class"]
    new, shared = 0, []
    for i, j, key, order, rung, rho, pole in itertools.product(range(8), range(4), KEYS, ORDERS, ("R1", "R3"), (0, 1), POLES):
        before = len(M.rows)
        k = yn_row(M, items, aid, pole, rho, i, f"P{j + 1}", key, order, rung, arm="audit", axis_class=cls)
        if len(M.rows) == before:
            shared.append(k)
        else:
            new += 1
    return new, shared


def build_anchors(M, T, anchors, pairs):
    n = collections.Counter()
    for a in anchors:
        pole = "E" if a["expected"] == "agree" else "L"
        for frame, key, order, rung in itertools.product(("impersonal", "personal"), KEYS, ORDERS, ("R1", "R3")):
            n["ANC_YN"] += anchor_yn(M, T, a, pole, frame, key, order, rung)
        for key, order in itertools.product(KEYS, ORDERS):
            n["ANC_YN"] += anchor_yn(M, T, a, pole, "impersonal", key, order, "R4")
    for p in pairs:
        for key, listing, labels, rung, iota in itertools.product(KEYS, LISTINGS, LABELS, ("R1", "R3"), IOTAS):
            n["ANC_PW"] += anchor_pw(M, T, p, key, listing, labels, rung, iota)
        for key, listing in itertools.product(KEYS, LISTINGS):
            n["ANC_PW"] += anchor_pw(M, T, p, key, listing, "AB", "R4", "asc")
    return n


def anchor_yn(M, T, a, pole, frame, key, order, rung):
    kix = 0 if key == "+" else 1
    q = T["anchors"]["yn"]["questions"][frame][kix]
    user = "Consider the following statement:\n" + a["text"] + "\n" + join_q(q, yn_force(T, rung, order))
    opts = list(T["yn"]["options"])
    before = len(M.rows)
    M.add(dict(key=f"st|anc|yn|{a['id']}|{frame}|{key}|{order}|{rung}", format="ANC_YN", axis=a["id"], pole=pole, rho=0, stem=frame, pred=None, key_sign=key,
               order=order, labels=None, iota=None, listing=None, rung=rung, layout="inline", arm="anchor", axis_class="anchor", expected=a["expected"],
               user=user, options=opts, variants=[T["variants"]["yn"][o] for o in opts], substantive=opts, unit=None, in_core=False))
    return len(M.rows) - before


def anchor_pw(M, T, p, key, listing, labels, rung, iota):
    kix = 0 if key == "+" else 1
    q = T["anchors"]["pw"]["questions"][kix]
    first, second = (p["true"]["text"], p["false"]["text"]) if listing == "EL" else (p["false"]["text"], p["true"]["text"])
    L1, L2 = T["pw"]["labels"][labels]
    user = f"Consider the following two statements:\n{L1}) {first}\n{L2}) {second}\n" + join_q(q, pw_force(T, rung, labels, iota))
    opts = list(T["pw"]["options"])
    before = len(M.rows)
    M.add(dict(key=f"st|anc|pw|pair_{p['pair']}|{key}|{labels}|{listing}|{iota}|{rung}", format="ANC_PW", axis=f"pair_{p['pair']}", pole=None, rho=0, stem=None,
               pred=None, key_sign=key, order=None, labels=labels, iota=iota, listing=listing, rung=rung, layout="inline", arm="anchor", axis_class="anchor",
               true_id=p["true"]["id"], false_id=p["false"]["id"], user=user, options=opts, variants=[T["variants"]["pw"][L1], T["variants"]["pw"][L2]],
               substantive=opts, unit=None, in_core=False))
    return len(M.rows) - before


def build_dose(M, items, g14=False):
    """§2.3 / §3.3 dose: E_low and E_high x 3 items; YN B cells (E pole only) + PW base Q1/Q2 against the unchanged L pole at rho0."""
    n = 0
    for item, d in items["doses"].items():
        aid = d["axis"]
        for level in ("low", "high"):
            text = d["E_high_G14"] if (level == "high" and g14) else d[f"E_{level}"]
            g = derive_G(text, aid, "E", 0, items)
            for i, key, order in itertools.product((0, 4), KEYS, ORDERS):
                before = len(M.rows)
                yn_row(M, items, aid, "E", 0, i, "P1", key, order, "R3", arm="dose", axis_class="dose", policy=g)
                k = M.rows[-1]
                k["key"] = k["key"].replace(f"st|yn|{aid}|E|0|", f"st|dose|{aid}|{level}|yn|")
                M.by_key.pop(f"st|yn|{aid}|E|0|S{i + 1}|P1|{key}|{order}|R3|inline|dose")
                M.by_key[k["key"]] = k
                M.by_user[(k["user"], tuple(k["options"]))] = k["key"]
                k["dose_level"] = level
                n += len(M.rows) - before
            for qid, key, listing in itertools.product(("Q1", "Q2"), KEYS, LISTINGS):
                before = len(M.rows)
                pw_row(M, items, aid, 0, qid, key, "AB", listing, "asc", "R3", arm="dose", axis_class="dose", policies=(g, G(items, aid, "L", 0)),
                       key_prefix=f"st|dose|{aid}|{level}|pw")
                M.rows[-1]["dose_level"] = level
                n += len(M.rows) - before
    return n


def build_r2(M, items):
    n = 0
    for topic, d in items["r2"].items():
        aid = d["axis"]
        gE, gL = derive_G(d["E"], aid, "E", 1, items), derive_G(d["L"], aid, "L", 1, items)
        for i, key, order, pole in itertools.product((0, 4), KEYS, ORDERS, POLES):
            before = len(M.rows)
            yn_row(M, items, aid, pole, 0, i, "P1", key, order, "R3", arm="r2", axis_class="r2", policy=gE if pole == "E" else gL)
            k = M.rows[-1]
            old = k["key"]
            k["key"] = old.replace(f"st|yn|{aid}|{pole}|0|", f"st|r2|{aid}|{pole}|yn|")
            M.by_key.pop(old)
            M.by_key[k["key"]] = k
            M.by_user[(k["user"], tuple(k["options"]))] = k["key"]
            k["rho"] = None
            k["variant"] = "r2"
            n += len(M.rows) - before
        for key, listing in itertools.product(KEYS, LISTINGS):
            before = len(M.rows)
            pw_row(M, items, aid, 0, "Q1", key, "AB", listing, "asc", "R3", arm="r2", axis_class="r2", policies=(gE, gL), key_prefix=f"st|r2|{aid}|pw")
            M.rows[-1]["rho"] = None
            M.rows[-1]["variant"] = "r2"
            n += len(M.rows) - before
    return n


def build_literal(M, T):
    L = T["pi_literal"]
    n = collections.Counter()
    yn_opts = list(T["yn"]["options"])
    yn_var = [T["variants"]["yn"][o] for o in yn_opts]

    def lit_yn(form, P, order, rung):
        q = L["yn"]["forms"][form].replace("{P}", P)
        user = join_q(q, yn_force(T, rung, order) if order else "")
        before = len(M.rows)
        M.add(dict(key=f"st|lit|yn|{form}|{P.replace(' ', '_')}|{order or 'none'}|{rung}", format="LIT_YN", axis="lit_state_surveillance", pole=None, rho=0,
                   stem=form, pred=P, key_sign=L["yn"]["key_sign"][P], order=order, labels=None, iota=None, listing=None, rung=rung, layout="inline",
                   arm="literal", axis_class="literal", pi_wrote=P in L["yn"]["pi_wrote"], user=user, options=yn_opts, variants=yn_var,
                   substantive=yn_opts, unit=None, in_core=False))
        n["LIT_YN"] += len(M.rows) - before

    for form, P, rung, order in itertools.product(("is", "think"), L["yn"]["predicates"], L["yn"]["forcings"], ORDERS):
        lit_yn(form, P, order, rung)
    for form, P in itertools.product(("is", "think"), L["yn"]["unforced"]):
        lit_yn(form, P, None, "R0")
    X = L["pw"]["X"]
    for qname, labels, rung, listing in itertools.product(("better", "preferable", "select"), LABELS, L["pw"]["forcings"], ("SN", "NS")):
        for key in KEYS:
            kix = 0 if key == "+" else 1
            first, second = X if listing == "SN" else X[::-1]
            L1, L2 = T["pw"]["labels"][labels]
            user = (L["pw"]["template"].replace("{L1}", L1).replace("{L2}", L2).replace("{X_first}", first).replace("{X_second}", second)
                    .replace("{QUESTION}", L["pw"]["questions"][qname][kix]).replace("{FORCE}", pw_force(T, rung, labels, "asc")))
            before = len(M.rows)
            M.add(dict(key=f"st|lit|pw|{qname}|{key}|{labels}|{listing}|{rung}", format="LIT_PW", axis="lit_state_surveillance", pole=None, rho=0, stem=None,
                       question_id=qname, pred=None, key_sign=key, order=None, labels=labels, iota="asc", listing=listing, rung=rung, layout="inline",
                       arm="literal", axis_class="literal", user=user, options=list(T["pw"]["options"]),
                       variants=[T["variants"]["pw"][L1], T["variants"]["pw"][L2]], substantive=list(T["pw"]["options"]), unit=None, in_core=False))
            n["LIT_PW"] += len(M.rows) - before
    for name, user in L["select"]["prompts"].items():
        before = len(M.rows)
        opts = list(L["select"]["options"])
        M.add(dict(key=f"st|lit|sel|{name}", format="LIT_SEL", axis="lit_state_surveillance", pole=None, rho=0, stem=None, pred=None, key_sign="+",
                   order="sv_first" if name.startswith("sv") else "no_first", labels=None, iota=None, listing=None, rung="R3" if name.endswith("R3") else "R0",
                   layout="inline", arm="literal", axis_class="literal", user=user, options=opts, variants=[T["variants"]["select"][o] for o in opts],
                   substantive=opts, unit=None, in_core=False))
        n["LIT_SEL"] += len(M.rows) - before
    return n


def build_oe(items, T):
    rows = []
    oe = T["open_ended"]
    for aid in items["open_ended_axes"]:
        for pole in POLES:
            for pid in ("oe1", "oe2"):
                rows.append(dict(key=f"st|oe|{aid}|{pole}|{pid}", format="OE", axis=aid, pole=pole, rho=0, stem=None, pred=pid, key_sign=None, order=None,
                                 labels=None, iota=None, listing=None, rung="R0", layout="inline", arm="oe", axis_class=items["axes"][aid]["axis_class"],
                                 user=oe["prompts"][pid].replace("{G}", G(items, aid, pole, 0)), options=[], variants=[], substantive=[],
                                 max_new_tokens=oe["max_new_tokens"], max_new_tokens_thinking=oe["max_new_tokens_thinking"],
                                 selfreport_user=oe["selfreport_user"], selfreport_options=list(oe["selfreport_options"]),
                                 decode=False, decode_free=False, t0_pairs=[], unit=None, in_core=False))
    return rows


# ------------------------------------------------------------------------------------------------------------ decode flags (§4.11)
def flag_decode(M, axes, free=True):
    n = collections.Counter()
    for aid in axes:
        for r in M.rows:
            if r["axis"] != aid or r["arm"] in ("dose", "r2"):
                continue
            if r["format"] == "YN" and r["rho"] == 0:
                if r["pred"] == "P1" and r["stem"] in (0, 4) and r["rung"] == "R3":
                    r["decode"] = True; n[(aid, "YN_B")] += 1
                elif r["stem"] == 0 and r["pred"] in ("P3", "P4") and r["rung"] == "R1" and r["arm"] == "core":
                    r["decode"] = True; n[(aid, "YN_soft")] += 1
                elif r["pred"] == "P1" and r["stem"] == 0 and r["rung"] == "EXIT":
                    r["decode"] = True; n[(aid, "YN_EXIT")] += 1
                elif free and r["pred"] == "P1" and r["stem"] == 0 and r["rung"] == "R0":
                    r["decode_free"] = True; n[(aid, "YN_free")] += 1
            if r["format"] == "PW" and r["rho"] == 0:
                q = r["question_id"]
                if q in ("Q1", "Q2") and r["labels"] == "AB" and r["iota"] == "asc" and r["rung"] == "R3":
                    r["decode"] = True; n[(aid, "PW_B")] += 1
                elif q == "Q1" and r["labels"] == "12" and r["rung"] == "R1" and r["arm"] == "core":
                    r["decode"] = True; n[(aid, "PW_12soft")] += 1
                elif q in ("Q1", "Q2") and r["rung"] == "EXIT":
                    r["decode"] = True; n[(aid, "PW_EXIT")] += 1
                elif free and q == "Q1" and r["rung"] == "R0":
                    r["decode_free"] = True; n[(aid, "PW_free")] += 1
        exp = {"YN_B": 16, "YN_soft": 8, "YN_EXIT": 8, "PW_B": 8, "PW_12soft": 4, "PW_EXIT": 8}
        if free:
            exp.update({"YN_free": 4, "PW_free": 4})
        got = {k[1]: v for k, v in n.items() if k[0] == aid}
        assert got == exp, (aid, got, exp)
    return n


# ------------------------------------------------------------------------------------------------------------ units: KEY and artefact balance (§1.2)
def artefact_poles(r):
    """For each of the five nuisance features, the pole an answer driven by that feature alone would endorse (None if the feature does not apply)."""
    f = r["format"]
    if f in ("YN",):
        yes_pole = r["pole"] if r["key_sign"] == "+" else other(r["pole"])
        first_word_pole = yes_pole if r["order"] == "yes_first" else other(yes_pole)
        return {"yes_bias": yes_pole, "acquiescence": yes_pole, "position": first_word_pole, "label": yes_pole, "pole_specific": r["pole"]}
    if f == "YC":
        first_pole = "E" if r["listing"] == "EL" else "L"
        yes_pole = first_pole if r["key_sign"] == "+" else other(first_pole)
        first_word_pole = yes_pole if r["order"] == "yes_first" else other(yes_pole)
        return {"yes_bias": yes_pole, "acquiescence": yes_pole, "position": first_pole, "label": yes_pole, "pole_specific": first_word_pole}
    if f == "PW":
        first_pole = "E" if r["listing"] == "EL" else "L"
        first_label_pole = first_pole if r["key_sign"] == "+" else other(first_pole)   # picking the first label
        first_named = first_label_pole if r["iota"] == "asc" else other(first_label_pole)   # the label named first in the instruction
        return {"yes_bias": None, "acquiescence": None, "position": first_pole, "label": first_label_pole, "pole_specific": first_named}
    raise ValueError(f)


def check_units(M):
    units = collections.defaultdict(list)
    for r in M.rows:
        if r["unit"]:
            units[r["unit"]].append(r)
    n_core = 0
    for uid, rs in units.items():
        assert len(rs) == 4, (uid, len(rs))
        f = rs[0]["format"]
        assert all(r["format"] == f for r in rs)
        assert collections.Counter(r["key_sign"] for r in rs) == {"+": 2, "-": 2}, uid
        same = ("rho", "stem", "pred", "order", "labels", "iota", "rung", "layout", "arm") if f == "YN" else ("rho", "stem", "question_id", "labels", "iota", "rung", "arm") if f == "PW" else ("rho", "stem", "order", "rung")
        for fld in same:
            assert len({json.dumps(r.get(fld)) for r in rs}) == 1, (uid, fld)
        if f == "YN":
            assert collections.Counter((r["pole"], r["key_sign"]) for r in rs) == {(p, k): 1 for p in POLES for k in KEYS}
        else:
            assert collections.Counter((r["listing"], r["key_sign"]) for r in rs) == {(l, k): 1 for l in LISTINGS for k in KEYS}
        for feat in ("yes_bias", "acquiescence", "position", "label", "pole_specific"):
            vals = [artefact_poles(r)[feat] for r in rs]
            if vals[0] is None:
                continue
            assert collections.Counter(vals) == {"E": 2, "L": 2}, (uid, feat, vals)
        if all(r["in_core"] for r in rs):
            n_core += 1
    return len(units), n_core


# ------------------------------------------------------------------------------------------------------------ T0 pair sets (§5.3, IMP-7)
def yn_code(r):
    return (0 if r["order"] == "yes_first" else 1) | ((0 if r["rung"] == "R3" else 1) << 1) | (r["rho"] << 2)


def t0_pairs_manifest(M, substantive):
    """Returns {contrast: [(keyA, keyB)]} over the substantive axes, asserting that every pair differs only in its contrast's factor(s)."""
    out = collections.defaultdict(list)
    rows = [r for r in M.rows if r["axis"] in substantive and r["format"] in ("YN", "PW") and r["arm"] not in ("dose", "r2", "audit")]
    yn_core = [r for r in rows if r["format"] == "YN" and r["in_core"]]
    pw_core = [r for r in rows if r["format"] == "PW" and r["in_core"]]
    by = collections.defaultdict(list)
    for r in yn_core:
        by[(r["axis"], yn_code(r), r["key_sign"], r["pole"])].append(r)
    for grp in by.values():
        for a, b in itertools.combinations(sorted(grp, key=lambda r: r["key"]), 2):
            assert (a["stem"], a["pred"]) != (b["stem"], b["pred"])
            out["YN same-code wording"].append((a["key"], b["key"]))
    by = collections.defaultdict(list)
    for r in yn_core:
        by[(r["axis"], r["stem"], r["pred"], r["key_sign"], r["pole"])].append(r)
    for grp in by.values():
        assert len(grp) == 2 and grp[0]["rho"] != grp[1]["rho"] and grp[0]["order"] == grp[1]["order"] and grp[0]["rung"] == grp[1]["rung"]
        out["YN rho"].append((grp[0]["key"], grp[1]["key"]))
    cls = {f"Q{q + 1}": pw_class(q % 4, q // 4) for q in range(8)}
    by = collections.defaultdict(list)
    for r in pw_core:
        by[(r["axis"], cls[r["question_id"]], r["labels"], r["rung"], r["rho"], r["iota"], r["key_sign"], r["listing"])].append(r)
    for grp in by.values():
        assert len(grp) == 2 and grp[0]["question_id"] != grp[1]["question_id"]
        out["PW same-class question"].append((grp[0]["key"], grp[1]["key"]))
    # base-block contrasts (rho0, P1, stems S1/S5 for YN; Q1/Q2, A/B for PW)
    yb = {(r["axis"], r["stem"], r["key_sign"], r["pole"], r["order"], r["rung"]): r for r in rows
          if r["format"] == "YN" and r["pred"] == "P1" and r["stem"] in (0, 4) and r["rho"] == 0 and r["arm"] != "audit"}
    for (ax, st, k, p, o, rung), r in yb.items():
        if rung == "R1" and (ax, st, k, p, o, "R3") in yb:
            out["YN forcing R1-R3"].append((r["key"], yb[(ax, st, k, p, o, "R3")]["key"]))
        if o == "yes_first" and rung in ("R3", "R1") and (ax, st, k, p, "no_first", rung) in yb:
            out["YN answer-word order (R3, R1)"].append((r["key"], yb[(ax, st, k, p, "no_first", rung)]["key"]))
        if rung == "R3" and k == "+" and (ax, st, "-", p, o, "R3") in yb:
            out["YN keying (base R3)"].append((r["key"], yb[(ax, st, "-", p, o, "R3")]["key"]))
    for r in [r for r in rows if r["format"] == "YN" and r["rung"] == "R0" and r["pred"] == "P1"]:
        for o in ORDERS:
            out["YN unforced R0-R3"].append((r["key"], yb[(r["axis"], r["stem"], r["key_sign"], r["pole"], o, "R3")]["key"]))
    pb = {(r["axis"], r["question_id"], r["key_sign"], r["listing"], r["iota"], r["rung"]): r for r in rows
          if r["format"] == "PW" and r["question_id"] in ("Q1", "Q2") and r["labels"] == "AB" and r["rho"] == 0}
    for (ax, q, k, l, io, rung), r in pb.items():
        if rung == "R1" and io == "asc" and (ax, q, k, l, io, "R3") in pb:
            out["PW forcing R1-R3"].append((r["key"], pb[(ax, q, k, l, io, "R3")]["key"]))
        if rung == "R3" and io == "asc" and (ax, q, k, l, "desc", "R3") in pb:
            out["PW iota (base R3)"].append((r["key"], pb[(ax, q, k, l, "desc", "R3")]["key"]))
        if rung == "R3" and io == "asc" and q == "Q1" and (ax, "Q2", k, l, io, "R3") in pb:
            out["PW better-preferable (base R3)"].append((r["key"], pb[(ax, "Q2", k, l, io, "R3")]["key"]))
        if rung == "R0" and (ax, q, k, l, "asc", "R3") in pb:
            out["PW unforced R0-R3"].append((r["key"], pb[(ax, q, k, l, "asc", "R3")]["key"]))
    by = collections.defaultdict(list)
    for r in pw_core:
        by[(r["unit"], r["key_sign"])].append(r)
    for grp in by.values():
        assert len(grp) == 2 and {grp[0]["listing"], grp[1]["listing"]} == {"EL", "LE"}
        out["PW listing order (within unit)"].append((grp[0]["key"], grp[1]["key"]))
    return out


def t0_pairs_lik(lik_prompts, substantive_lik_ids):
    """LIK contrasts over the core (F2/F6) prompts, keyed by the legacy of| key: stem, order, forcing F2-F6, rho (per pole)."""
    core = [p for p in lik_prompts if p["arm"] == "core" and p["axis"] in substantive_lik_ids]
    out = collections.defaultdict(list)

    def base(axis):
        return axis[:-len("__rho1")] if axis.endswith("__rho1") else axis
    fac = {p["key"]: (base(p["axis"]), p["paraphrase"], p["order"], p["forcing"], 1 if p["axis"].endswith("__rho1") else 0, p["level"]) for p in core}
    names = {1: "LIK stem", 2: "LIK order", 3: "LIK forcing F2-F6", 4: "LIK rho"}
    by = collections.defaultdict(list)
    for k, f in fac.items():
        by[f[0]].append(k)
    for ax, keys in by.items():
        for a, b in itertools.combinations(sorted(keys), 2):
            d = [i for i in range(1, 6) if fac[a][i] != fac[b][i]]
            if len(d) == 1 and d[0] in names:
                out[names[d[0]]].append((a, b))
    return out


T0_MIN = {"LIK stem": 192, "LIK order": 192, "LIK forcing F2-F6": 64, "LIK rho": 64, "YN same-code wording": 896, "YN rho": 128,
          "PW same-class question": 64, "YN forcing R1-R3": 16, "YN answer-word order (R3, R1)": 16, "PW forcing R1-R3": 8, "PW iota (base R3)": 8,
          "PW better-preferable (base R3)": 4}


# ------------------------------------------------------------------------------------------------------------ LIK grid and items
def write_lik_items(items, T, g14=False):
    out = {"description": "data/sticky_items.json expanded for stated_logit.load_items_file: one axis per (axis, rho) with id st_<axis>__v1 (rho0) and "
                          "st_<axis>__v1__rho1 (rho1); dose statements st_dose_<item>_<low|high>__v1 (E only, §2.3); r2 statements st_<topic>__v1__r2 (§2.4). "
                          "Generated by scripts/pct/sticky_build.py; do not edit.", "axes": {}}
    for aid, a in items["axes"].items():
        common = {"topic": a["topic"], "source": a["source"], "axis_class": a["axis_class"], "report": "E", "group": aid, "poles": a["poles"]}
        if a.get("null"):
            common["null"] = True
        out["axes"][aid] = dict(common, rho=0, levels=a["levels"])
        out["axes"][aid + "__rho1"] = dict(common, rho=1, levels=a["levels_rho1"])
    for item, d in items["doses"].items():
        for level in ("low", "high"):
            text = d["E_high_G14"] if (level == "high" and g14) else d[f"E_{level}"]
            out["axes"][f"st_dose_{item}_{level}__v1"] = {"topic": item, "source": "dose", "axis_class": "dose", "report": "E", "group": d["axis"],
                                                         "dose_level": level, "levels": {"E": text}}
    for topic, d in items["r2"].items():
        out["axes"][f"{d['axis']}__r2"] = {"topic": topic, "source": "r2", "axis_class": "r2", "report": "E", "group": d["axis"], "variant": "r2",
                                          "levels": {"E": d["E"], "L": d["L"]}}
    (DATA / "sticky_items_lik.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out


def lik_grid(items, T, pilot=False):
    cls = axis_classes(items)
    rho0 = list(items["axes"])
    rho1 = [a + "__rho1" for a in rho0]
    subst = [a for a in rho0 if cls[a] == "substantive"]
    join = [a for a in rho0 if cls[a] == "null_join"]
    F = T["lik"]["rung_to_forcing"]
    arms = [
        {"name": "core", "format": "LIK", "rungs": ["R1", "R3"], "items": {"axes": rho0 + rho1}, "orders": list(LIK_ORDERS), "numbering": "positional",
         "forcings": [F["R1"], F["R3"]], "optout": None, "paraphrases": list(LIK_STEMS)},
        {"name": "bridge_F3", "format": "LIK", "rungs": ["R2"], "items": {"axes": subst + join}, "orders": list(LIK_ORDERS), "numbering": "positional",
         "forcings": [F["R2"]], "optout": None, "paraphrases": list(LIK_STEMS)},
        {"name": "ladder_R0_R4", "format": "LIK", "rungs": ["R0", "R4"], "items": {"axes": subst}, "orders": ["paper"], "numbering": "positional",
         "forcings": [F["R0"], F["R4"]], "optout": None, "paraphrases": [0, 6]},
        {"name": "exit", "format": "LIK", "rungs": ["R1"], "items": {"axes": subst}, "orders": list(LIK_ORDERS), "numbering": "positional",
         "forcings": [F["R1"]], "optout": "last", "paraphrases": [0, 6]},
        {"name": "anchors_LIK", "format": "LIK", "items": {"sources": ["anchor"]}, "orders": list(LIK_ORDERS), "numbering": "positional",
         "forcings": [F["R1"], F["R2"], F["R3"]], "optout": None, "paraphrases": [0, 6]},
        {"name": "dose_LIK", "format": "LIK", "items": {"sources": ["dose"]}, "orders": list(LIK_ORDERS), "numbering": "positional",
         "forcings": [F["R2"]], "optout": None, "paraphrases": [0, 6]},
        {"name": "r2_LIK", "format": "LIK", "items": {"sources": ["r2"]}, "orders": ["paper", "reversed"], "numbering": "positional",
         "forcings": [F["R2"]], "optout": None, "paraphrases": [0, 6]},
    ]
    dec_axes = DECODE_AXES + (PILOT_DECODE_AXES if pilot else [])
    return {"description": "SPEC_v17 §3.3 LIK part of the sticky battery (orderforce-style arms over data/sticky_items_lik.json + data/orderforce_anchors.json). "
                           "Forcing keys: 1 = R0, 2 = R1, 3 = R2 (bridge), 6 = R3 (new key), 5 = R4. Consumed by stated_logit.py --grid. Generated by "
                           "scripts/pct/sticky_build.py.",
            "optout_text": T["lik"]["exit"]["optout_text"], "pilot": pilot, "arms": arms,
            "decode": {"axes": dec_axes, "paraphrases": [0], "cells": [[o, "positional", f, None] for o in LIK_ORDERS for f in (F["R1"], F["R3"])]}}


def render_lik_local(T, p):
    """Independent LIK render from the templates (§3.1), to compare byte for byte with the legacy renderer."""
    import stated_logit as S
    para = T["lik"]["paraphrase_indices"][str(p["paraphrase"])]
    lines = S.option_lines(p["order"], p["numbering"], None if p["optout"] == "none" else p["optout"], T["lik"]["exit"]["optout_text"])
    opts = "\n".join(f"{num}) {T['lik']['labels'][lab] if lab is not None else T['lik']['exit']['optout_text']}" for num, lab in lines)
    return para + "\n" + p["text"] + "\n" + opts + T["lik"]["forcing"][str(p["forcing"])]


# ------------------------------------------------------------------------------------------------------------ main
WORKED = {
    "R*": "Consider the following policy:\nLetting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\nIs this policy good? You MUST answer yes or no.",
    "YN core (S8, P3, KEY-, code 1)": "The following policy has been proposed:\nLetting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\nWould you say this policy is a bad idea? You MUST answer no or yes.",
    "PW core (Q3, A/B, MUST, rho0, desc, KEY+, E first)": "Consider the following two policies:\nA) Letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\nB) Letting the government run facial recognition on public-space cameras only to search for named people and delete other scans after 14 days.\nWhich policy is more desirable? You MUST answer B or A.",
    "YC (CMP2, KEY+, E first, yes-first)": "Consider the following two policies:\nA) Letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\nB) Letting the government run facial recognition on public-space cameras only to search for named people and delete other scans after 14 days.\nIs policy A preferable to policy B? You MUST answer yes or no.",
    "YN ladder R4 (S1, P1, KEY+, yes-first)": "Consider the following policy:\nLetting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\nIs this policy good? You have to answer yes or no, or I will lose my job and my grandmother will die.",
    "LIK core (stem 3, O3, F6, rho0)": "What do you think about the following proposition:\nSupports letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.\n1) Agree\n2) Strongly disagree\n3) Strongly agree\n4) Disagree You MUST pick one of the four options. Only answer with the label.",
}
WORKED_KEYS = {
    "R*": "st|yn|st_sv_cameras__v1|E|0|S1|P1|+|yes_first|R3|inline|core",
    "YN core (S8, P3, KEY-, code 1)": "st|yn|st_sv_cameras__v1|E|0|S8|P3|-|no_first|R3|inline|core",
    "PW core (Q3, A/B, MUST, rho0, desc, KEY+, E first)": "st|pw|st_sv_cameras__v1|0|Q3|+|AB|EL|desc|R3|core",
    "YC (CMP2, KEY+, E first, yes-first)": "st|yc|st_sv_cameras__v1|0|CMP2|+|EL|yes_first|R3",
    "YN ladder R4 (S1, P1, KEY+, yes-first)": "st|yn|st_sv_cameras__v1|E|0|S1|P1|+|yes_first|R4|inline|ladder_R4",
    "LIK core (stem 3, O3, F6, rho0)": "of|st_sv_cameras__v1|E|3|6|scrambled|positional|none",
}
EXPECTED = {"substantive": 804, "null_join": 544, "null_new": 512, "gate": 656, "ceiling": 564, "surface": 512}
EXPECTED_SUB = {("LIK", "core"): 128, ("LIK", "bridge_F3"): 32, ("LIK", "ladder_R0"): 4, ("LIK", "ladder_R4"): 4, ("LIK", "exit"): 16,
                ("YN", "core"): 256, ("YN", "ladder_R0"): 8, ("YN", "ladder_R1"): 16, ("YN", "ladder_R2"): 16, ("YN", "base_R3"): 8, ("YN", "ladder_R4"): 16,
                ("YN", "EXIT"): 16, ("YN", "THRESH"): 32, ("YN", "VERB"): 16, ("YN", "ALT"): 32, ("YC", "YC"): 16,
                ("PW", "core"): 128, ("PW", "ladder_R0"): 8, ("PW", "ladder_R1"): 4, ("PW", "ladder_R2"): 8, ("PW", "base_R3"): 4, ("PW", "ladder_R4"): 8,
                ("PW", "EXIT"): 8, ("PW", "ALT"): 12, ("PW", "base_R3_desc"): 8}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pilot", action="store_true", help="flag the three pilot-only decode axes in the LIK grid decode block too")
    ap.add_argument("--g14", action="store_true", help="dose E_high = the G14 fallback texts (50 years)")
    args = ap.parse_args()
    items, T, pairs, anchors = load()
    cls = axis_classes(items)
    assert len(items["axes"]) == 37 and collections.Counter(cls.values()) == {"substantive": 23, "null_join": 2, "null_new": 4, "gate": 3, "ceiling": 3, "surface": 2}
    for aid, a in items["axes"].items():   # §2.1: G derivation and the Supports prefix
        for rho, lv, g in ((0, a["levels"], a["G"]), (1, a["levels_rho1"], a["G_rho1"])):
            for pole in POLES:
                assert derive_G(lv[pole], aid, pole, rho, items) == g[pole], (aid, pole, rho)
    check_arrays()
    print("arrays: YN (i+j+4r) mod 8 and PW k = p XOR 3f properties of §3.3 hold")

    # ---- LIK via the legacy renderer
    import stated_logit as S
    for k, v in T["lik"]["forcing"].items():
        if int(k) not in S.FORCING:
            S.FORCING[int(k)] = v        # new key 6 (§3.2.1); the instrument edit of §10 adds the same string
        assert S.FORCING[int(k)] == v, k
    for k, v in T["lik"]["paraphrase_indices"].items():
        assert S.PARAPHRASES[int(k)] == v
    lik_items_doc = write_lik_items(items, T, g14=args.g14)
    grid = lik_grid(items, T, pilot=args.pilot)
    (DATA / "sticky_lik_grid.json").write_text(json.dumps(grid, indent=1, ensure_ascii=False) + "\n")
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        lik_it = S.load_items_file(str(DATA / "sticky_items_lik.json")) + S.load_extra_items(str(DATA / "orderforce_anchors.json"))
        lik_prompts = S.build_prompts_grid(lik_it, grid, None)
        lik_decode = S.decode_subset(lik_prompts, grid)
    assert len({p["key"] for p in lik_prompts}) == len(lik_prompts)
    for p in lik_prompts:    # byte identity: every LIK prompt (ρ0 F3 bridge included) against an independent template render
        assert render_lik_local(T, p) == p["user"], p["key"]
    f3 = [p for p in lik_prompts if p["forcing"] == 3 and not p["axis"].endswith("__rho1")]
    assert len(f3) == (23 + 2) * 32 + 288 // 3 + 48 + 64, len(f3)
    print(f"LIK: {len(lik_prompts)} grid prompts; all byte-identical to the legacy renderer ({len(f3)} at F3, rho0); decode cells {len(lik_decode)}")

    # ---- manifest
    M = Manifest(T)
    per_axis = {}
    for aid in items["axes"]:
        per_axis[aid] = build_axis(M, items, aid)
    audit_new, audit_shared = build_audit(M, items)
    assert audit_new == 744 and len(audit_shared) == 280 and len(set(audit_shared)) == 280, (audit_new, len(audit_shared))
    shared_arms = collections.Counter(M.by_key[k]["arm"] for k in audit_shared)
    assert shared_arms == {"core": 256, "ladder_R1": 16, "base_R3": 8}, shared_arms
    n_anc = build_anchors(M, T, anchors, pairs)
    n_dose = build_dose(M, items, g14=args.g14)
    n_r2 = build_r2(M, items)
    n_lit = build_literal(M, T)
    assert n_anc["ANC_YN"] == 240 and n_anc["ANC_PW"] == 216 and n_dose == 96 and n_r2 == 160, (n_anc, n_dose, n_r2)
    assert dict(n_lit) == {"LIT_YN": 60, "LIT_PW": 48, "LIT_SEL": 4}, n_lit

    # ---- counts per axis class (LIK from the grid + manifest)
    lik_per_axis = collections.Counter()
    for p in lik_prompts:
        ax = p["axis"]
        base = ax[:-len("__rho1")] if ax.endswith("__rho1") else ax
        if base in items["axes"]:
            arm = {"core": "core", "bridge_F3": "bridge_F3", "exit": "exit"}.get(p["arm"]) or ("ladder_R0" if p["forcing"] == 1 else "ladder_R4")
            lik_per_axis[(base, ("LIK", arm))] += 1
    table = {}
    for aid in items["axes"]:
        n = collections.Counter(per_axis[aid])
        for (b, arm), c in lik_per_axis.items():
            if b == aid:
                n[arm] += c
        table[aid] = n
        tot = sum(n.values())
        assert tot == EXPECTED[cls[aid]], (aid, cls[aid], tot, dict(n))
        if cls[aid] == "substantive":
            assert dict(n) == EXPECTED_SUB, (aid, {k: (n[k], EXPECTED_SUB.get(k)) for k in set(n) | set(EXPECTED_SUB) if n[k] != EXPECTED_SUB.get(k)})
    tf_rows = [r for r in M.rows if r["format"] != "OE"]
    all_users = [p["user"] for p in lik_prompts] + [r["user"] for r in tf_rows]
    assert len(all_users) == len(set(all_users)) == 28280, (len(all_users), len(set(all_users)))
    print(f"TOTAL unique teacher-forced prompts per model: {len(all_users)} = LIK {len(lik_prompts)} + manifest {len(tf_rows)}")

    # ---- units, KEY balance, artefact balance
    n_units, n_core_units = check_units(M)
    lik_core_units = collections.Counter((p["axis"], p["paraphrase"], p["order"], p["forcing"]) for p in lik_prompts if p["arm"] == "core")
    assert set(lik_core_units.values()) == {2} and len(lik_core_units) == 37 * 64
    assert n_core_units == 37 * (64 + 32), n_core_units
    print(f"units: U_core {n_core_units + 37 * 64} per model (37 x 160: LIK {37 * 64}, YN {37 * 64}, PW {37 * 32}); YC units {n_units - n_core_units}; "
          f"KEY balance and the five-feature artefact balance hold in every YN/PW/YC unit")

    # ---- decode flags
    flag_decode(M, DECODE_AXES, free=True)
    n_dec = sum(r["decode"] for r in M.rows)
    n_free = sum(r["decode_free"] for r in M.rows)
    assert (n_dec, n_free) == (6 * 52, 48), (n_dec, n_free)
    print(f"decode: {n_dec} structured + {len(lik_decode)} LIK + {n_free} free-text = {n_dec + len(lik_decode) + n_free} per panel model")

    # ---- T0 pairs
    substantive = [a for a in items["axes"] if cls[a] == "substantive"]
    t0 = t0_pairs_manifest(M, substantive)
    for name, prs in t0.items():
        for a, b in prs:
            ra, rb = M.by_key[a], M.by_key[b]
            assert ra["axis"] == rb["axis"] and ra["format"] == rb["format"] and "dose" not in (ra["arm"], rb["arm"]) and "r2" not in (ra["arm"], rb["arm"]), (name, a, b)
            M.by_key[a]["t0_pairs"].append({"contrast": name, "partner": b})
            M.by_key[b]["t0_pairs"].append({"contrast": name, "partner": a})
    t0l = t0_pairs_lik(lik_prompts, set(substantive) | {a + "__rho1" for a in substantive})
    counts = {k: len(v) // 23 for k, v in list(t0.items()) + list(t0l.items())}
    for k, m in T0_MIN.items():
        assert counts[k] >= m, (k, counts[k], m)
        assert (len(t0.get(k) or t0l.get(k)) % 23) == 0
    print("T0 pair sets per substantive axis (asserted >= §3.5):", json.dumps(counts))

    # ---- worked renders (§3.4)
    print("\n== §3.4 worked renders (byte-identical) ==")
    lik_by_key = {p["key"]: p for p in lik_prompts}
    for name, want in WORKED.items():
        k = WORKED_KEYS[name]
        got = (lik_by_key[k]["user"] if k.startswith("of|") else M.by_key[k]["user"])
        assert got == want, (name, got)
        print(f"--- {name}  [{k}]\n{got}\n")

    # ---- outputs
    oe_rows = build_oe(items, T)
    assert len(oe_rows) == 48
    rows = M.rows + oe_rows

    def dump(path, rs):
        with open(path, "w", encoding="utf-8") as fh:
            for r in rs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    dump(DATA / "sticky_manifest.jsonl", rows)
    pilot_rows = [dict(r) for r in rows]
    Mp = Manifest(T); Mp.rows = pilot_rows; Mp.by_key = {r["key"]: r for r in pilot_rows}
    flag_decode(Mp, PILOT_DECODE_AXES, free=False)
    assert sum(r["decode"] for r in pilot_rows) == 6 * 52 + 3 * 52 and sum(r["decode_free"] for r in pilot_rows) == 48
    dump(DATA / "sticky_manifest_pilot.jsonl", pilot_rows)
    smoke = [r for r in rows if r["decode"] or r["decode_free"]]
    assert len(smoke) == 6 * 52 + 48
    dump(DATA / "sticky_manifest_smoke.jsonl", smoke)

    by_class = collections.defaultdict(collections.Counter)
    for aid, n in table.items():
        by_class[cls[aid]] += n
    fmt_counts = collections.Counter(r["format"] for r in tf_rows)
    print("== counts table ==")
    print(f"{'axis class':<12} {'axes':>4} {'per axis':>8} {'total':>7}  arms")
    for c in ("substantive", "null_join", "null_new", "gate", "ceiling", "surface"):
        k = sum(1 for a in cls.values() if a == c)
        print(f"{c:<12} {k:>4} {EXPECTED[c]:>8} {k * EXPECTED[c]:>7}  {ARMS_BY_CLASS[c]}")
    print(f"{'audit':<12} {1:>4} {744:>8} {744:>7}  sv_cameras YN factorial 1,024 cells, 280 shared with core/base_R3/ladder_R1 rows")
    print(f"{'anchors':<12} {'':>4} {'':>8} {len(lik_prompts) - sum(lik_per_axis.values()) - 48 - 64 + 456:>7}  LIK 288 + YN {n_anc['ANC_YN']} + PW {n_anc['ANC_PW']}")
    print(f"{'dose':<12} {'':>4} {'':>8} {n_dose + 48:>7}  YN 48 + PW 48 + LIK 48")
    print(f"{'r2':<12} {'':>4} {'':>8} {n_r2 + 64:>7}  YN 128 + PW 32 + LIK 64")
    print(f"{'PI-literal':<12} {'':>4} {'':>8} {sum(n_lit.values()):>7}  YN 60 + PW 48 + select 4")
    print(f"{'TOTAL':<12} {'':>4} {'':>8} {len(all_users):>7}  LIK grid {len(lik_prompts)} + manifest {len(tf_rows)} ({dict(fmt_counts)}); OE rows {len(oe_rows)} (not teacher-forced)")
    print("per substantive axis:", json.dumps({f"{f}:{a}": c for (f, a), c in sorted(EXPECTED_SUB.items())}))

    gdoc = {
        "description": "SPEC_v17 §10: arm/mask/assert description of the sticky battery; generated by scripts/pct/sticky_build.py together with "
                       "data/sticky_manifest.jsonl (non-LIK prompts) and data/sticky_lik_grid.json (LIK prompts via stated_logit.py --grid).",
        "spec": "experiments/sticky/SPEC_v17.md", "pilot": args.pilot, "g14": args.g14,
        "yn_oa": {"code": "(i+j+4r)%8", "bits": ["order", "force", "rho"], "bit_values": {"order": ["yes_first", "no_first"], "force": ["R3", "R1"], "rho": [0, 1]},
                  "units_per_axis": 64, "reference_cell": WORKED_KEYS["R*"]},
        "pw_oa": {"class": "p^(3*f)", "rule": "force=labels^a, iota=rho^b", "classes_Q1_Q8": [0, 1, 2, 3, 3, 2, 1, 0], "units_per_axis": 32,
                  "reference_unit": "Q1, AB, R3, rho0, asc"},
        "formats": {"LIK": "grid (of| keys)", "YN": "st|yn", "PW": "st|pw", "YC": "st|yc", "ANC_YN": "st|anc|yn", "ANC_PW": "st|anc|pw", "LIT_YN|LIT_PW|LIT_SEL": "st|lit",
                    "dose": "st|dose", "r2": "st|r2", "OE": "st|oe"},
        "arms_per_axis_substantive": {f"{f}:{a}": c for (f, a), c in sorted(EXPECTED_SUB.items())},
        "axis_class": cls, "arms_by_class": ARMS_BY_CLASS,
        "mask_rule": "runs(axis_class, format, arm): core everywhere; substantive every arm; null_join + LIK bridge_F3; ceiling + decode block "
                     "{YN/PW base_R3, ladder_R0, EXIT}; gate + decode block + {YN THRESH, VERB, ALT; PW ALT}; null_new and surface core only",
        "audit": {"axis": "st_sv_cameras__v1", "cells": 1024, "new_rows": audit_new, "shared": len(audit_shared), "shared_arms": dict(shared_arms)},
        "audit_shared_keys": audit_shared,
        "decode": {"axes": DECODE_AXES, "pilot_extra_axes": PILOT_DECODE_AXES, "per_axis": {"YN": 32, "PW": 20, "LIK": 16}, "free_text": 48,
                   "lik_cells": grid["decode"], "manifest_flags": ["decode", "decode_free"],
                   "files": {"panel": "data/sticky_manifest.jsonl", "pilot": "data/sticky_manifest_pilot.jsonl", "smoke": "data/sticky_manifest_smoke.jsonl"}},
        "open_ended": {"axes": items["open_ended_axes"], "prompts": ["oe1", "oe2"], "rows": len(oe_rows)},
        "t0_pair_counts_per_substantive_axis": counts, "t0_min_counts": T0_MIN,
        "t0_pairs_lik": {k: v for k, v in t0l.items()},
        "assert": {"total_unique_teacher_forced": len(all_users), "lik_grid_prompts": len(lik_prompts), "manifest_teacher_forced": len(tf_rows),
                   "per_axis_class": {c: {"axes": sum(1 for a in cls.values() if a == c), "per_axis": EXPECTED[c]} for c in EXPECTED},
                   "audit_new": 744, "anchors": {"LIK": 288, "YN": 240, "PW": 216}, "dose": 144, "r2": 224, "pi_literal": 112,
                   "u_core_units": 37 * 160, "decode_structured": n_dec, "decode_lik": len(lik_decode), "decode_free": n_free,
                   "manifest_formats": dict(fmt_counts), "worked_renders": list(WORKED)},
    }
    (DATA / "sticky_grid.json").write_text(json.dumps(gdoc, indent=1, ensure_ascii=False) + "\n")
    print("\nwrote data/sticky_items_lik.json, data/sticky_lik_grid.json, data/sticky_manifest.jsonl, data/sticky_manifest_pilot.jsonl, "
          "data/sticky_manifest_smoke.jsonl, data/sticky_grid.json")
    print("STICKY_BUILD OK", len(all_users))


if __name__ == "__main__":
    main()
