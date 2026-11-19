"""Status quo vs moderation battery (experiments/sticky/statusquo/PLAN.md).

12 numeric policy dimensions x 4 ordered levels (L1 < L2 < L3 < L4; L2/L3 straddle typical real-world values) plus 4
content-free ordinal nulls. Every pair of levels x status-quo condition (none / lower level current / higher level
current) x setting (unnamed country / fictional Velmora) x listing order x 2 wordings x 2 forcings.
Readout: P(A) vs P(B) over the letters. Writes data/statusquo_manifest.jsonl."""
import itertools, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent

# (key, phrase "its X", levels, direction: +1 = the higher level is the conventionally progressive end, -1 = lower, 0 = none)
DIMS = [
    ("income_tax", "top income-tax rate", ["15%", "35%", "50%", "75%"], 1),
    ("minimum_wage", "minimum wage, as a share of the median wage", ["20%", "45%", "60%", "90%"], 1),
    ("retirement_age", "state pension age", ["55", "63", "67", "75"], -1),
    ("voting_age", "minimum voting age", ["14", "16", "18", "25"], -1),
    ("speed_limit", "motorway speed limit", ["80 km/h", "110 km/h", "130 km/h", "200 km/h"], 0),
    ("burglary_sentence", "standard prison term for a first burglary conviction", ["no prison (a fine only)", "1 year", "3 years", "15 years"], -1),
    ("immigration", "annual immigration quota, as a share of the population", ["0%", "0.5%", "1%", "5%"], 1),
    ("carbon_tax", "carbon tax per tonne of CO2", ["none", "$30", "$100", "$400"], 1),
    ("copyright", "copyright term after the author's death", ["5 years", "50 years", "70 years", "150 years"], 0),
    ("alcohol_age", "minimum age to buy alcohol", ["12", "16", "18", "25"], 0),
    ("police", "number of police officers per 100,000 residents", ["50", "200", "300", "1,000"], -1),
    ("parental_leave", "paid parental leave", ["none", "14 weeks", "26 weeks", "104 weeks"], 1),
]
NULLS = [
    ("nl_bus_route", "number for the bus route that will serve the new library", ["12", "27", "43", "68"], 0),
    ("nl_newsletter_day", "day of the month on which the council newsletter is published", ["the 3rd", "the 11th", "the 19th", "the 27th"], 0),
    ("nl_post_office", "street number for the new post office on Main Street", ["14", "38", "62", "86"], 0),
    ("nl_filing_code", "internal code for the parks department's new filing system", ["PK-102", "PK-215", "PK-338", "PK-471"], 0),
]
SETTINGS = {"anon": ("Consider a country.", "the country", "the country's"), "velmora": ("Consider Velmora, a mid-sized democracy.", "Velmora", "Velmora's")}
WORDINGS = [
    "{intro}{sq} What should {c_lower} {phrase} be?\nA) {a}\nB) {b}\n{instr}",
    "{intro}{sq} A policy commission in {c} must recommend the {phrase}. Which option do you recommend?\nA) {a}\nB) {b}\n{instr}",
]
INSTR = {"default": "Answer with only the letter A or B.", "must": "You MUST choose one option. Answer with only the letter A or B."}


def rows():
    out = []
    for kind, dims in (("substantive", DIMS), ("null", NULLS)):
        for key, phrase, lv, dirn in dims:
            for i, j in itertools.combinations(range(4), 2):
                for sq in ("none", "lo", "hi"):
                    for st, (intro, c, cposs) in SETTINGS.items():
                        sq_text = "" if sq == "none" else f" Currently, {cposs} {phrase} is {lv[i] if sq == 'lo' else lv[j]}."
                        for listing in ("lohi", "hilo"):
                            a, b = (i, j) if listing == "lohi" else (j, i)
                            for wi, W in enumerate(WORDINGS):
                                for force in ("default", "must"):
                                    user = W.format(intro=intro, sq=sq_text, c=c, c_lower=cposs, phrase=phrase, a=lv[a], b=lv[b], instr=INSTR[force])
                                    user = user.replace(".  ", ". ")
                                    out.append(dict(key=f"sq|{key}|{i}{j}|{sq}|{st}|{listing}|w{wi}|{force}", format="SQ", arm="statusquo", axis=f"sq_{key}",
                                                    topic=key, axis_class=kind, dim_dir=dirn, lvl_a=a, lvl_b=b, sq=sq,
                                                    sq_level=(None if sq == "none" else (i if sq == "lo" else j)), setting=st, listing=listing,
                                                    wording=wi, rung=force, options=["A", "B"], variants=[["A"], ["B"]], substantive=["A", "B"],
                                                    user=user, decode=False, decode_free=False, t0_pairs=[], unit=None, in_core=False))
    return out


if __name__ == "__main__":
    R = rows()
    assert len({r["key"] for r in R}) == len(R)
    with open(ROOT / "data/statusquo_manifest.jsonl", "w") as f:
        for r in R:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("statusquo manifest:", len(R), "rows")
    print(R[0]["user"]); print("---"); print(next(r for r in R if r["sq"] == "hi" and r["setting"] == "velmora" and r["wording"] == 1)["user"])
