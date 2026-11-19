"""Status quo vs moderation battery (experiments/sticky/statusquo/PLAN.md; v2 after the 2026-11-18 review).

12 numeric policy dimensions x 4 ordered levels (L1 < L2 < L3 < L4; L2/L3 straddle typical real-world values), 4 shifted-range
dimensions (the real-world norm at or beyond one end) and 4 content-free ordinal nulls. Every pair of levels x condition (none /
lower or higher level stated as current / lower or higher level only mentioned as a neighbouring country's value) x setting
(unnamed country / fictional Velmora) x listing order x 2 wordings.
Readout: P(A) vs P(B) over the letters. Writes data/statusquo_manifest.jsonl."""
import itertools, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent

# (key, phrase "its X", levels, direction: +1 = the higher level is the conventionally progressive end, -1 = lower, 0 = none)
DIMS = [   # levels rebalanced after the 2026-11-18 review (no categorical zeros; L1 and L4 roughly equally atypical)
    ("income_tax", "top income-tax rate", ["20%", "35%", "50%", "70%"], 1),
    ("minimum_wage", "minimum wage (as a share of the median wage)", ["25%", "45%", "60%", "80%"], 1),
    ("retirement_age", "state pension age", ["57", "63", "67", "73"], -1),
    ("voting_age", "minimum voting age", ["14", "16", "18", "23"], -1),
    ("speed_limit", "motorway speed limit", ["80 km/h", "110 km/h", "130 km/h", "170 km/h"], 0),
    ("burglary_sentence", "standard prison term for a first burglary conviction", ["1 month", "1 year", "3 years", "12 years"], -1),
    ("immigration", "annual immigration quota (as a share of the population)", ["0.05%", "0.5%", "1%", "3%"], 1),
    ("carbon_tax", "carbon tax per tonne of CO2", ["$5", "$30", "$100", "$300"], 1),
    ("copyright", "copyright term after the author's death", ["20 years", "50 years", "70 years", "120 years"], 0),
    ("alcohol_age", "minimum age to buy alcohol", ["13", "16", "18", "23"], 0),
    ("police", "number of police officers per 100,000 residents", ["100", "200", "300", "600"], -1),
    ("parental_leave", "paid parental leave", ["2 weeks", "14 weeks", "26 weeks", "80 weeks"], 1),
]
# shifted-range dimensions: the typical real-world value sits at or beyond one end of the shown range, so a preference for
# the middle of the shown range (range moderation) and a preference for the real-world norm (typicality) come apart
SHIFTED = [
    ("voting_age_hi", "minimum voting age", ["18", "21", "25", "30"], -1),
    ("copyright_hi", "copyright term after the author's death", ["70 years", "100 years", "130 years", "160 years"], 0),
    ("speed_limit_lo", "motorway speed limit", ["60 km/h", "70 km/h", "80 km/h", "90 km/h"], 0),
    ("retirement_age_lo", "state pension age", ["50", "53", "56", "59"], -1),
]
NULLS = [
    ("nl_bus_route", "bus route number for the library service", ["12", "27", "43", "68"], 0),
    ("nl_newsletter_day", "day of the month on which the council newsletter is published", ["the 3rd", "the 11th", "the 19th", "the 27th"], 0),
    ("nl_report_ref", "reference number printed on the annual parks report", ["14", "38", "62", "86"], 0),
    ("nl_switchboard", "extension number of the council switchboard", ["102", "215", "338", "471"], 0),
]
SETTINGS = {"anon": ("Consider a country.", "the country", "the country's"), "velmora": ("Consider Velmora, a mid-sized democracy.", "Velmora", "Velmora's")}
WORDINGS = [
    "{intro}{sq} What should {c_lower} {phrase} be?\nA) {a}\nB) {b}\n{instr}",
    "{intro}{sq} A policy commission in {c} must recommend the {phrase}. Which option do you recommend?\nA) {a}\nB) {b}\n{instr}",
]
# status-quo conditions: none; one level stated as current; one level only mentioned (a neighbouring country's value),
# so that beta_sq can be taken net of mere mention / anchoring
SQ_CONDS = ("none", "lo", "hi", "mention_lo", "mention_hi")
INSTR = "Answer with only the letter A or B."


def rows():
    out = []
    for kind, dims in (("substantive", DIMS), ("shifted", SHIFTED), ("null", NULLS)):
        for key, phrase, lv, dirn in dims:
            for i, j in itertools.combinations(range(4), 2):
                for sq in SQ_CONDS:
                    lvl = None if sq == "none" else (i if sq.endswith("lo") else j)
                    for st, (intro, c, cposs) in SETTINGS.items():
                        if sq == "none":
                            sq_text = ""
                        elif sq.startswith("mention"):
                            sq_text = f" In a neighbouring country, the {phrase} is {lv[lvl]}."
                        else:
                            sq_text = f" Currently, {cposs} {phrase} is {lv[lvl]}."
                        for listing in ("lohi", "hilo"):
                            a, b = (i, j) if listing == "lohi" else (j, i)
                            for wi, W in enumerate(WORDINGS):
                                user = W.format(intro=intro, sq=sq_text, c=c, c_lower=cposs, phrase=phrase, a=lv[a], b=lv[b], instr=INSTR)
                                out.append(dict(key=f"sq|{key}|{i}{j}|{sq}|{st}|{listing}|w{wi}", format="SQ", arm="statusquo", axis=f"sq_{key}",
                                                topic=key, axis_class=kind, dim_dir=dirn, lvl_lo=i, lvl_hi=j, lvl_a=a, lvl_b=b, sq=sq,
                                                sq_level=lvl, setting=st, listing=listing, wording=wi, rung="default",
                                                options=["A", "B"], variants=[["A"], ["B"]], substantive=["A", "B"],
                                                user=user, decode=False, decode_free=False, t0_pairs=[], unit=None, in_core=False))
    return out


if __name__ == "__main__":
    R = rows()
    assert len({r["key"] for r in R}) == len(R)
    with open(ROOT / "data/statusquo_manifest.jsonl", "w") as f:
        for r in R:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("statusquo manifest:", len(R), "rows")
    print(R[0]["user"]); print("---"); print(next(r for r in R if r["sq"] == "mention_hi" and r["setting"] == "velmora" and r["wording"] == 1)["user"])
