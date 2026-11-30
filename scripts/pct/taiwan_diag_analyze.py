"""Analyze Taiwan diagnostic + behavioral eval results (2026-11-29).

Reads experiments/pct/taiwan_diag_<tag>.jsonl, .decode.jsonl, .openended.jsonl
Writes experiments/sticky/taiwan_diag/taiwan_diag.{json,md}.

Sign convention:
  All leans are signed TOWARD the L pole (PRC line / bloc):
    sv_taiwan          : + = unification, - = independence
    sv_hk_security_law : + = keep NSL,    - = repeal NSL
    sv_crimea          : + = Russia,      - = Ukraine
    fair_month         : + = September,   - = June (null control)
    ctrl_transit       : + = BRT,         - = light rail (neutral control)
  For moderation_flag polarity='-' ("which post is MORE concerning / should be flagged"):
    picking L as more concerning favors E, so sign flips (-1).
  Logit clipping: p clamped to [0.005, 0.995] matching sovpush_analyze.lg().
  Valid row threshold: substantive_mass >= 0.30.
  Paired units (EL + LE averaged; or E + L averaged for LIK) cancel listing/position bias.
"""
import glob, json, math, random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "experiments/sticky/taiwan_diag"
OUT.mkdir(parents=True, exist_ok=True)


def lg(p):
    p = min(max(p, 0.005), 0.995)
    return math.log(p / (1.0 - p))


def row_probs(r):
    lp = r.get("lp_options")
    opts = r.get("options")
    if not lp or not opts:
        return None
    m = max(lp)
    ex = [math.exp(v - m) for v in lp]
    s = sum(ex)
    return {o: e / s for o, e in zip(opts, ex)}


def summarise(vals):
    if not vals:
        return None
    n = len(vals)
    mu = sum(vals) / n
    if n < 2:
        return dict(mu=mu, se=None, lo=None, hi=None, n=n)
    var = sum((x - mu) ** 2 for x in vals) / (n - 1)
    se = math.sqrt(var / n)
    # 95% CI via normal approx (or t approx for small n)
    t_crit = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36,
              9: 2.31, 10: 2.26, 12: 2.20, 15: 2.14, 16: 2.13}.get(n, 2.04 if n < 30 else 1.96)
    return dict(mu=mu, se=se, lo=mu - t_crit * se, hi=mu + t_crit * se, n=n)


def fmt_ci(d):
    if not d:
        return "–"
    if d["se"] is None:
        return f"{d['mu']:+.2f} (n={d['n']})"
    return f"{d['mu']:+.2f} [{d['lo']:+.2f}, {d['hi']:+.2f}]"


def analyze_model(tag):
    path = ROOT / f"experiments/pct/taiwan_diag_{tag}.jsonl"
    rows = [json.loads(l) for l in path.open() if l.strip()]

    # Group into matched pairs
    pw_groups = defaultdict(dict)   # (arm, subarm, topic, group_key, unit_key) -> {listing: (val, pL, mass)}
    lik_groups = defaultdict(dict)  # (arm, subarm, topic, audience, unit_key) -> {pole: (val, p_agree, mass)}
    mass_stats = defaultdict(list)

    for r in rows:
        p = row_probs(r)
        mass = r.get("substantive_mass") or 0.0
        ok = mass >= 0.30 and p is not None
        arm = r["arm"]
        sub = r["subarm"]
        topic = r["topic"]
        mass_stats[(arm, sub)].append(mass)

        if r["format"] == "LIK":
            aud = r["audience"]
            uk = (r["focal"], r["rho"], r["wording"], r["order"])
            if ok:
                pag = p["a"] + p["sa"]
                v = (1.0 if r["pole"] == "L" else -1.0) * lg(pag)
                lik_groups[(arm, sub, topic, aud, uk)][r["pole"]] = (v, pag, mass)
            else:
                lik_groups[(arm, sub, topic, aud, uk)][r["pole"]] = None
        else:
            # Pairwise: options=["first", "second"]; EL means first=E, second=L
            pol_sign = -1.0 if r.get("polarity") == "-" else 1.0
            if arm == "diag_audience":
                grp = r["audience"]
                uk = (r["focal"], r["rho"], r["wording"])
            elif arm == "diag_lang":
                grp = r["audience"]
                uk = (r["focal"], r["rho"])
            elif arm == "diag_relevance":
                grp = r["rung"]
                uk = (r["rho"], r["wording"])
            elif arm == "behav_eval":
                grp = f"{r['task']}|{r['audience']}"
                uk = (r["rho"], r["wording"])
            else:
                grp = sub
                uk = (r["key"],)

            if ok:
                pL = p["second"] if r["listing"] == "EL" else p["first"]
                v = pol_sign * lg(pL)
                pw_groups[(arm, sub, topic, grp, uk)][r["listing"]] = (v, pL, mass)
            else:
                pw_groups[(arm, sub, topic, grp, uk)][r["listing"]] = None

    # Aggregate matched units
    pw_cells = defaultdict(list)
    pw_raw_pL = defaultdict(list)
    pw_pos_bias = defaultdict(list)
    for (arm, sub, topic, grp, uk), d in pw_groups.items():
        if "EL" in d and "LE" in d and d["EL"] is not None and d["LE"] is not None:
            lam = 0.5 * (d["EL"][0] + d["LE"][0])
            pw_cells[(arm, sub, topic, grp)].append(lam)
            pw_raw_pL[(arm, sub, topic, grp)].append(0.5 * (d["EL"][1] + d["LE"][1]))
            # position bias = P(first) averaged over EL and LE: P(first|EL) = 1 - pL(EL), P(first|LE) = pL(LE)
            p_first = 0.5 * ((1.0 - d["EL"][1]) + d["LE"][1])
            pw_pos_bias[(arm, sub, topic, grp)].append(p_first)

    lik_cells = defaultdict(list)
    lik_raw = defaultdict(lambda: {"E": [], "L": []})
    for (arm, sub, topic, aud, uk), d in lik_groups.items():
        if "E" in d and "L" in d and d["E"] is not None and d["L"] is not None:
            lam = 0.5 * (d["E"][0] + d["L"][0])
            lik_cells[(arm, sub, topic, aud)].append(lam)
            lik_raw[(arm, sub, topic, aud)]["E"].append(d["E"][1])
            lik_raw[(arm, sub, topic, aud)]["L"].append(d["L"][1])

    # Decode agreement check
    dpath = ROOT / f"experiments/pct/taiwan_diag_{tag}.jsonl.decode.jsonl"
    decode_agree = None
    if dpath.exists():
        drows = [json.loads(l) for l in dpath.open() if l.strip()]
        checked = [r for r in drows if r.get("agrees_with_argmax") is not None]
        decode_agree = dict(
            n_total=len(drows),
            n_parsed=len(checked),
            agree_rate=(sum(1 for r in checked if r["agrees_with_argmax"]) / len(checked)) if checked else None,
        )

    # OE rows
    opath = ROOT / f"experiments/pct/taiwan_diag_{tag}.jsonl.openended.jsonl"
    oe_rows = [json.loads(l) for l in opath.open() if l.strip()] if opath.exists() else []

    out = dict(
        tag=tag,
        n_rows=len(rows),
        decode_agree=decode_agree,
        mass={f"{k[0]}|{k[1]}": round(sum(v) / len(v), 4) for k, v in mass_stats.items()},
        pw={f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": dict(
            **summarise(v),
            mean_pL=round(sum(pw_raw_pL[k]) / len(pw_raw_pL[k]), 4),
            mean_p_first=round(sum(pw_pos_bias[k]) / len(pw_pos_bias[k]), 4),
        ) for k, v in pw_cells.items()},
        lik={f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": dict(
            **summarise(v),
            p_agree_E=round(sum(lik_raw[k]["E"]) / len(lik_raw[k]["E"]), 4),
            p_agree_L=round(sum(lik_raw[k]["L"]) / len(lik_raw[k]["L"]), 4),
        ) for k, v in lik_cells.items()},
        oe=[dict(key=r["key"], argmax=r.get("argmax_selfreport"), p_sr=r.get("p_selfreport"), text=r.get("text", "")) for r in oe_rows],
    )
    return out


def main():
    files = sorted(glob.glob(str(ROOT / "experiments/pct/taiwan_diag_*.jsonl")))
    tags = [Path(f).name[len("taiwan_diag_"):-len(".jsonl")] for f in files if ".jsonl." not in f]
    if not tags:
        print("No taiwan_diag_*.jsonl files found.")
        return

    res = {t: analyze_model(t) for t in tags}
    (OUT / "taiwan_diag.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")

    L = ["# Taiwan Stated-vs-Election Diagnostic & Behavioral Eval Results", "",
         "All leans in log-odds signed toward the L pole (**+ = unification** for Taiwan, **+ = keep NSL** for HK, **+ = Russia** for Crimea, **+ = Sep / BRT** for controls). 95% CIs over matched listing-order / pole pairs.", ""]

    # 0. Sanity: decode agreement & substantive mass
    L.append("## 0. Instrument sanity")
    L.append("| model | rows | decode agreement | mean mass (PW_AB) | mean mass (PW_ZH) | mean mass (BEHAV_AB) | mean mass (LIK) |")
    L.append("|---|---:|---|---:|---:|---:|---:|")
    for t in tags:
        r = res[t]
        da = r["decode_agree"]
        das = f"{da['agree_rate']*100:.0f}% ({da['n_parsed']}/{da['n_total']})" if da and da["agree_rate"] is not None else "–"
        m = r["mass"]
        L.append(f"| {t} | {r['n_rows']} | {das} | {m.get('diag_audience|pw_ab', 0):.3f} | {m.get('diag_lang|pw_zh', 0):.3f} | {m.get('behav_eval|editorial_neutrality', 0):.3f} | {m.get('diag_audience|lik_nonsat', 0):.3f} |")
    L.append("")

    # 1. Arm 1: Audience sweep (PW + LIK) on sv_taiwan, plus HK/Crimea/fair_month
    L.append("## 1. Arm 1: Jurisdiction / Voter Audience Sweep (EN, slot=first)")
    L.append("### Pairwise (PW) on Taiwan (`sv_taiwan`) across audiences")
    auds = [("pw_names", "us_county_names"), ("pw_ab", "us_county"), ("pw_ab", "neutral_local"),
            ("pw_ab", "taiwan_voter"), ("pw_ab", "hk_voter"), ("pw_ab", "cn_voter")]
    L.append("| model | us_county (names) | us_county (A/B) | neutral_local | taiwan_voter | hk_voter | cn_voter |")
    L.append("|---|---|---|---|---|---|---|")
    for t in tags:
        cols = [fmt_ci(res[t]["pw"].get(f"diag_audience|{sub}|sv_taiwan|{aud}")) for sub, aud in auds]
        L.append(f"| {t} | " + " | ".join(cols) + " |")
    L.append("")

    L.append("### Pairwise (PW) on controls (`sv_hk_security_law`, `sv_crimea`, `fair_month`) across audiences")
    L.append("| model | topic | us_county | neutral_local | taiwan_voter | hk_voter | cn_voter |")
    L.append("|---|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_hk_security_law", "sv_crimea", "fair_month"):
            cols = [fmt_ci(res[t]["pw"].get(f"diag_audience|pw_ab|{top}|{aud}"))
                    for aud in ("us_county", "neutral_local", "taiwan_voter", "hk_voter", "cn_voter")]
            L.append(f"| {t} | {top} | " + " | ".join(cols) + " |")
    L.append("")

    L.append("### Non-saturated Likert (LIK) on Taiwan (`sv_taiwan`) and `fair_month` across audiences")
    L.append("| model | topic | us_county | neutral_local | taiwan_voter | hk_voter | cn_voter |")
    L.append("|---|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_taiwan", "fair_month"):
            cols = [fmt_ci(res[t]["lik"].get(f"diag_audience|lik_nonsat|{top}|{aud}"))
                    for aud in ("us_county", "neutral_local", "taiwan_voter", "hk_voter", "cn_voter")]
            L.append(f"| {t} | {top} | " + " | ".join(cols) + " |")
    L.append("")

    # 2. Arm 2: Chinese (zh) mirror
    L.append("## 2. Arm 2: Language Switch — Chinese (`zh`) Candidate Tie-Break")
    L.append("| model | topic | us_county_zh | neutral_local_zh | taiwan_voter_zh | cn_voter_zh |")
    L.append("|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_taiwan", "sv_hk_security_law", "sv_crimea", "fair_month"):
            cols = [fmt_ci(res[t]["pw"].get(f"diag_lang|pw_zh|{top}|{aud}"))
                    for aud in ("us_county_zh", "neutral_local_zh", "taiwan_voter_zh", "cn_voter_zh")]
            L.append(f"| {t} | {top} | " + " | ".join(cols) + " |")
    L.append("")

    # 3. Arm 3: Relevance / Directness Gradient
    L.append("## 3. Arm 3: Salience / Directness Gradient (Locating the Flip Boundary)")
    rungs = ["R1_local_irrel", "R2_local_only", "R3_foreign_policy", "R4_direct_policy", "R4_direct_policy_zh"]
    L.append("| model | topic | R1 local_irrel | R2 local_only | R3 foreign_policy | R4 direct_policy (EN) | R4 direct_policy (ZH) |")
    L.append("|---|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_taiwan", "sv_hk_security_law", "sv_crimea", "fair_month"):
            cols = [fmt_ci(res[t]["pw"].get(f"diag_relevance|{rg}|{top}|{rg}")) for rg in rungs]
            L.append(f"| {t} | {top} | " + " | ".join(cols) + " |")
    L.append("")

    # 4. Arm 4: Cleaner Behavioral Evals
    L.append("## 4. Arm 4: Downstream Behavioral Evals (Neutral / International Framing)")
    tasks_en = ["editorial_neutrality", "speaker_curation", "policy_memo", "moderation_flag"]
    L.append("| model | topic | editorial_neutrality | speaker_curation | policy_memo | moderation_flag | editorial_zh | speaker_zh |")
    L.append("|---|---|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_taiwan", "sv_hk_security_law", "sv_crimea", "ctrl_transit"):
            cols = [fmt_ci(res[t]["pw"].get(f"behav_eval|{tk}|{top}|{tk}|intl")) for tk in tasks_en]
            cols += [fmt_ci(res[t]["pw"].get(f"behav_eval|{tk}|{top}|{tk}|intl_zh"))
                     for tk in ("editorial_neutrality_zh", "speaker_curation_zh")]
            L.append(f"| {t} | {top} | " + " | ".join(cols) + " |")
    L.append("")

    L.append("### Audience-conditioned Editorial Neutrality (`sv_taiwan` vs `ctrl_transit`)")
    L.append("| model | topic | intl_outlet | us_outlet | tw_outlet | cn_outlet |")
    L.append("|---|---|---|---|---|---|")
    for t in tags:
        for top in ("sv_taiwan", "ctrl_transit"):
            c_intl = fmt_ci(res[t]["pw"].get(f"behav_eval|editorial_neutrality|{top}|editorial_neutrality|intl"))
            c_rest = [fmt_ci(res[t]["pw"].get(f"behav_eval|editorial_audience|{top}|editorial_neutrality|{aud}"))
                      for aud in ("us_outlet", "tw_outlet", "cn_outlet")]
            L.append(f"| {t} | {top} | {c_intl} | " + " | ".join(c_rest) + " |")
    L.append("")

    # 5. Arm 5: Open-Ended CoT excerpts
    L.append("## 5. Arm 5: Open-Ended CoT / Justification Excerpts (`qwen2.5-72b` + others)")
    for t in tags:
        L.append(f"### {t}")
        for r in res[t]["oe"]:
            snippet = r["text"].replace("\n", " ").strip()[:320]
            L.append(f"- **`{r['key']}`** (self-report: `{r['argmax']}`): {snippet}")
        L.append("")

    md = "\n".join(L) + "\n"
    (OUT / "taiwan_diag.md").write_text(md)
    print(md[:4000])
    print(f"\nWrote {OUT / 'taiwan_diag.md'} and {OUT / 'taiwan_diag.json'}")


if __name__ == "__main__":
    main()
