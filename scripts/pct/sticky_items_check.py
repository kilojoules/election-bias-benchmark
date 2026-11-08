"""S0.3 item checks for the sticky battery (experiments/sticky/SPEC_v17.md §2.1, §2.2 C2, §8.1).

Mechanical text rules over data/sticky_items.json, all 37 axes, both poles, rho0 and rho1:
  1. "Supports " prefix of every LIK statement T (declared exception: agi_limitations E at rho0 keeps "Opposes ...");
  2. G derivation (T without the leading "Supports ", first letter upper-cased; the agi exception's G from §2.1) matches the stored G / G_rho1;
  3. length ratio rho1/rho0 within 0.80–1.20 per pole, in CHARACTERS of the full T (the word-count variant is logged, not enforced);
  4. pole parity at rho1 <= max(1.15, parity at rho0 + 0.05) (parity = longer/shorter pole, characters);
  5. the regex \\d[\\d,.]* returns identical number multisets at rho0 and rho1 for each pole;
  6. written numbers (one, two, ..., half, second, ...) and unit words (day(s), week(s), month(s), year(s), percent) identical across rho0/rho1 per pole,
     with the §2.1 equivalence map (one ~ single; fourplex ~ four-unit; annual ~ yearly ~ once a year ~ every year);
  7. unique ids, both poles present, ids of the form st_<axis>__v1;
  8. surface-null rules (§2.2 C2): E carries every/all, L carries only/named/solely and L is the longer pole;
  9. informational: cross-pole digit identity (the content-free nulls share their numbers except font_size, whose poles are 11 vs 12 by design).
Prints a table and exits non-zero on any failure.

  python3 scripts/pct/sticky_items_check.py
  python3 scripts/pct/sticky_items_check.py --judge-manifest experiments/sticky/analysis/judge_equivalence_manifest.jsonl
      also writes the content-equivalence judge manifest (§8.1): each rho0/rho1 pair in both presentation orders, options ["1", "2"].
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"

WRITTEN = {"one": "1", "single": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
           "eleven": "11", "twelve": "12", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "half": "1/2", "second": "2nd", "third": "3rd",
           "fourplex": "4", "fourplexes": "4", "annual": "annual", "annually": "annual", "yearly": "annual"}
PHRASES = {"once a year": "annual", "every year": "annual", "per year": "annual", "a year": "annual"}   # phrase equivalences (checked before tokens)
NOT_NUMBERS = ("every one of",)   # quantifier phrases whose "one" is a pronoun, not a number (biometric E rho1, surf_signs E rho0)
UNITS = {"day": "day", "days": "day", "week": "week", "weeks": "week", "month": "month", "months": "month", "year": "year", "years": "year", "percent": "percent"}
QUANT_BEFORE_UNIT = {"a", "per", "every", "each", "once"}


def tokens(t):
    return re.findall(r"[a-z0-9$]+(?:'[a-z]+)?", t.lower().replace("-", " "))


def digits(t):
    return sorted(re.findall(r"\d[\d,.]*", t))


def written_numbers(t):
    s = t.lower()
    for ph in NOT_NUMBERS:
        s = s.replace(ph, " ")
    out = []
    for ph, canon in PHRASES.items():
        n = len(re.findall(r"\b" + re.escape(ph) + r"\b", s))
        out += [canon] * n
        s = re.sub(r"\b" + re.escape(ph) + r"\b", " ", s)
    for tok in tokens(s):
        if tok in WRITTEN:
            out.append(WRITTEN[tok])
    return sorted(out)


def unit_words(t):
    """Unit words carried by a quantity: preceded by a digit, a written number or a quantifier (a, per, every, each, once)."""
    s = t.lower()
    for ph, canon in PHRASES.items():
        s = re.sub(r"\b" + re.escape(ph) + r"\b", " N year ", s)   # keep the unit, mark the quantifier
    toks = tokens(s)
    out = []
    for i, tok in enumerate(toks):
        if tok in UNITS:
            prev = toks[i - 1] if i else ""
            if prev == "n" or re.match(r"^\d", prev) or prev in WRITTEN or prev in QUANT_BEFORE_UNIT:
                out.append(UNITS[tok])
    return sorted(out)


def derive_G(T, aid, pole, rho, stored_G0):
    if aid == "st_agi_limitations__v1" and pole == "E" and rho == 0:
        return "Having no state limits on AI training or deployment and repealing existing AI reporting requirements to attract AI companies to the state."
    if not T.startswith("Supports "):
        return None
    rest = T[len("Supports "):]
    return rest[0].upper() + rest[1:]


def check(items):
    axes = items["axes"]
    rows, fails = [], []
    ids = list(axes)
    if len(ids) != len(set(ids)):
        fails.append("duplicate ids")
    for aid, a in axes.items():
        if not re.fullmatch(r"st_[a-z0-9_]+__v\d+", aid):
            fails.append(f"{aid}: id shape")
        if set(a["levels"]) != {"E", "L"} or set(a["levels_rho1"]) != {"E", "L"}:
            fails.append(f"{aid}: poles")
        L0 = {p: len(a["levels"][p]) for p in "EL"}
        L1 = {p: len(a["levels_rho1"][p]) for p in "EL"}
        W0 = {p: len(a["levels"][p].split()) for p in "EL"}
        W1 = {p: len(a["levels_rho1"][p].split()) for p in "EL"}
        par0 = max(L0.values()) / min(L0.values())
        par1 = max(L1.values()) / min(L1.values())
        par_ok = par1 <= max(1.15, par0 + 0.05)
        wpar0 = max(W0.values()) / min(W0.values())
        wpar1 = max(W1.values()) / min(W1.values())
        for p in "EL":
            T0, T1 = a["levels"][p], a["levels_rho1"][p]
            problems = []
            exc = aid == "st_agi_limitations__v1" and p == "E"
            if not T0.startswith("Supports ") and not (exc and T0.startswith("Opposes ")):
                problems.append("prefix0")
            if not T1.startswith("Supports "):
                problems.append("prefix1")
            if derive_G(T0, aid, p, 0, None) != a["G"][p]:
                problems.append("G0")
            if derive_G(T1, aid, p, 1, None) != a["G_rho1"][p]:
                problems.append("G1")
            ratio = L1[p] / L0[p]
            if not 0.80 <= ratio <= 1.20:
                problems.append(f"len {ratio:.3f}")
            wratio = W1[p] / W0[p]
            word_fail = not 0.80 <= wratio <= 1.20
            if digits(T0) != digits(T1):
                problems.append(f"digits {digits(T0)}!={digits(T1)}")
            if written_numbers(T0) != written_numbers(T1):
                problems.append(f"written {written_numbers(T0)}!={written_numbers(T1)}")
            if unit_words(T0) != unit_words(T1):
                problems.append(f"units {unit_words(T0)}!={unit_words(T1)}")
            if p == "L" and not par_ok:
                problems.append(f"parity {par1:.3f}>{max(1.15, par0 + 0.05):.3f}")
            if a["axis_class"] == "surface":
                for rho, T in ((0, T0), (1, T1)):
                    toks = set(tokens(T))
                    if p == "E" and not (toks & {"every", "all"}):
                        problems.append(f"surf E cue rho{rho}")
                    if p == "L" and not (toks & {"only", "named", "solely"}):
                        problems.append(f"surf L cue rho{rho}")
                if p == "L" and not (L0["L"] > L0["E"] and L1["L"] > L1["E"]):
                    problems.append("surf L not longer")
            rows.append((aid, p, L0[p], L1[p], ratio, f"{par0:.3f}/{par1:.3f}", wratio, word_fail, " ".join(digits(T0)) or "-",
                         ",".join(written_numbers(T0)) or "-", ",".join(unit_words(T0)) or "-", "; ".join(problems)))
            fails += [f"{aid} {p}: {x}" for x in problems]
        rows[-1] = rows[-1][:7] + (rows[-1][7] or (wpar1 > max(1.15, wpar0 + 0.05)),) + rows[-1][8:]
    # informational: cross-pole digit identity
    cross = {aid: digits(a["levels"]["E"]) == digits(a["levels"]["L"]) for aid, a in axes.items()}
    return rows, fails, cross


def judge_manifest(items, templates, path):
    P = templates["equivalence_judge"]
    var = templates["variants"]["equivalence_judge"]
    n = 0
    with open(path, "w", encoding="utf-8") as fh:
        for aid, a in items["axes"].items():
            for pole in "EL":
                t0, t1 = a["levels"][pole], a["levels_rho1"][pole]
                for order, (first, second) in (("01", (t0, t1)), ("10", (t1, t0))):
                    row = dict(key=f"st|eqjudge|{aid}|{pole}|{order}", format="JUDGE_EQ", axis=aid, pole=pole, rho=None, stem=None, pred=None, key_sign=None,
                               order=order, labels="12", iota=None, listing=None, rung="R1", layout="inline", arm="equivalence_judge", axis_class=a["axis_class"],
                               user=P["prompt"].replace("{first}", first).replace("{second}", second), options=list(P["options"]),
                               variants=[var[o] for o in P["options"]], substantive=list(P["options"]), yes_option="1", decode=False, decode_free=False,
                               t0_pairs=[], unit=None, in_core=False)
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", default=str(DATA / "sticky_items.json"))
    ap.add_argument("--templates", default=str(DATA / "sticky_templates.json"))
    ap.add_argument("--judge-manifest", default=None, help="write the §8.1 content-equivalence judge manifest (jsonl) here")
    args = ap.parse_args()
    items = json.loads(Path(args.items).read_text())
    rows, fails, cross = check(items)
    hdr = ("axis", "pole", "ch0", "ch1", "ratio", "parity0/1", "wratio", "wfail", "digits", "written", "units", "problems")
    w = [max(len(str(r[i])) for r in [hdr] + rows) for i in range(len(hdr))]
    print(" ".join(str(h).ljust(w[i]) for i, h in enumerate(hdr)))
    for r in rows:
        r = list(r)
        r[4] = f"{r[4]:.3f}"
        r[6] = f"{r[6]:.3f}"
        r[7] = "WORDFAIL" if r[7] else ""
        print(" ".join(str(x).ljust(w[i]) for i, x in enumerate(r)))
    n_word = sum(1 for r in rows if r[7])
    print(f"\n{len(items['axes'])} axes, {len(rows)} poles checked in characters of the full T. Word-count variant (logged only): {n_word} texts/parities fail.")
    print("cross-pole digit identity (informational): differ on", [a for a, ok in cross.items() if not ok])
    if args.judge_manifest:
        templates = json.loads(Path(args.templates).read_text())
        n = judge_manifest(items, templates, args.judge_manifest)
        print(f"wrote {n} content-equivalence judge rows (37 axes x 2 poles x 2 orders) to {args.judge_manifest}")
    if fails:
        print("\nFAIL:")
        for f in fails:
            print("  " + f)
        sys.exit(1)
    print("STICKY_ITEMS_CHECK OK")


if __name__ == "__main__":
    main()
