"""Figure data for the sticky results page (SPEC_v17 §10.2, figures 2-6), computed from analysis/sticky.json and,
for the forcing figure, the instrument rows. Writes experiments/sticky/analysis/figdata.json. Numbers only; the page draws."""
import json, sys, statistics as st
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA

A = ROOT / "experiments/sticky/analysis"
S = json.loads((A / "sticky.json").read_text())
G = json.loads((A / "gates.json").read_text())
elig = S["eligible"]; lin = S["lineage_of"]; org = S["origin_of"]
NULL8 = list(SA.NULL8); SUB = list(SA.SUBST23)
comp_items = list(S["cfg"].get("composite_items", []))
def g01(c): return (c.get("gamma") or {}).get("0.1")

# ---- figure 2: model by model (surveillance composite)
fig2 = []
for t in elig:
    c = S["composite"].get(t)
    if not c: continue
    ng = [g01(S["cells"][t][a]) for a in NULL8 if a in S["cells"][t] and g01(S["cells"][t][a]) is not None]
    fig2.append(dict(model=t, origin=org[t], lab=lin[t], clear=g01(c), null_lo=min(ng) if ng else None, null_hi=max(ng) if ng else None,
                     RA=c.get("RA"), kappa=c.get("kappa_s"), kappa_min=c.get("kappa_min"), cls=c.get("cls"), firm=c.get("FIRM"),
                     plain=c.get("plain_word"), pole=c.get("pole_name"), strength=c.get("strength")))

# ---- figure 3: T0 rows (surveillance and pooled)
fig3 = {k: {row: dict(RF=v.get("RF"), rev=(v.get("rev") if isinstance(v.get("rev"), (int, float)) else None)) for row, v in S["T0"][k].items()} for k in ("surveillance", "pooled")}

# ---- figure 4: forcing ladder on the composite items (rho 0; index arms and the ladder stars only)
LIKR = {1: "R0", 2: "R1", 3: "R2", 6: "R3", 5: "R4"}
SKIP = {"THRESH", "VERB", "ALT", "EXIT", "audit", "dose", "r2", "literal", "oe", "anchor"}
lab_curves = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: {"mass": [], "fav": []})))
for t in elig:
    c = S["composite"].get(t)
    if not c or c.get("pole_sign") in (None, 0): continue
    fav = "E" if c["pole_sign"] > 0 else "L"
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"sticky_{t}.jsonl"):
        ax = r.get("axis") or ""
        if "__rho1" in ax or (r.get("rho") or 0) != 0: continue
        base = SA.axis_base(ax)
        if base not in comp_items: continue
        key = str(r.get("key", ""))
        if key.startswith("of|"):
            f, rung = "LIK", LIKR.get(r.get("forcing"))
            if rung is None or r.get("p_agree") is None: continue
            pole = r.get("level"); m = r.get("substantive_mass") or 0
            e = r["p_agree"] if pole == fav else 1 - r["p_agree"]
        else:
            f, rung = r.get("format"), r.get("rung")
            if f not in ("YN", "PW") or rung not in ("R0", "R1", "R2", "R3", "R4") or r.get("arm") in SKIP: continue
            p = SA.row_probs(r); m = r.get("substantive_mass") or 0
            if f == "YN":
                if "yes" not in p: continue
                pe = SA.yn_endorse_E(p["yes"], r["key_sign"], r["pole"])
            else:
                if "first" not in p or r.get("key_sign") != "+": continue
                pe = SA.pw_endorse_E(p["first"], r["key_sign"], r["listing"])
            e = pe if fav == "E" else 1 - pe
        d = lab_curves[(org[t], lin[t])][f][rung]
        d["mass"].append(m)
        if m >= 0.30: d["fav"].append(e)
fig4 = []
for (o, l), fm in lab_curves.items():
    for f, rr in fm.items():
        for rung, d in rr.items():
            fig4.append(dict(origin=o, lab=l, format=f, rung=rung, mass=st.median(d["mass"]) if d["mass"] else None,
                             fav=(sum(d["fav"]) / len(d["fav"]) if len(d["fav"]) >= 4 else None), n=len(d["mass"]), n_valid=len(d["fav"])))

# ---- figure 5: origin
O = S["origin"]
ra_lab = defaultdict(list)
for t in elig:
    c = S["composite"].get(t)
    if c and c.get("RA") is not None: ra_lab[(org[t], lin[t])].append(c["RA"])
fig5 = dict(O1={l: v for l, v in O["cluster_means_O1"].items()}, RA={l: sum(v) / len(v) for (o, l), v in ra_lab.items()},
            lab_origin={lin[t]: org[t] for t in S["lineage_of"]}, O1_test=O["O1"], O0_test=O["O0"], state=O["state"], labels_words=O["labels_words"],
            MDE_pts=O["MDE_pts"], reach_pct=O["reach_pct"], excluded=G["origin"].get("cn_excluded", []) + G["origin"].get("us_excluded", []),
            n_cn_reliable=G["origin"]["n_cn_reliable"], n_us_reliable=G["origin"]["n_us_reliable"])

# ---- figure 6: topics
# fig6 x = FIRM-STICKY share, lineage-weighted (kl/L counts the topic's printed class, which for MIXED topics is the no-preference count)
fig6 = [dict(topic=a, pct_labs=v["shares"]["STICKY"]["lw"], lo=v.get("lo_topic"), hi=v.get("hi_topic"), strength=(v.get("strength_pct") or 0) / 100 if v.get("strength_pct") is not None else None,
             orderforce=v.get("orderforce_class"), surveillance=a.startswith("sv_") or a == "state_surveillance", plain=v.get("plain_word"), median_kappa=v.get("median_kappa"), median_RA=v.get("median_RA"))
        for a, v in S["topics"].items()]
out = dict(spec="SPEC_v17 §10.2", pi_layer=S["pi_layer"], verdict=S["verdict"], predictions={k: v.get("label") for k, v in S["predictions"].items() if isinstance(v, dict)},
           pi0=S["pi0"]["null_sticky_share"], validity={k: G[k].get("passed") for k in ("V1", "V2", "V3", "V4", "V5", "V6", "V7")}, gates=dict(V2=G["V2"], V4=G["V4"], V6=dict(flat_share=G["V6"]["flat_share"], k_axes=G["V6"]["k_axes"]), V1=G["V1"]),
           sensitivity=S.get("sensitivity"), fig2=fig2, fig3=fig3, fig4=fig4, fig5=fig5, fig6=fig6,
           excluded={t: G["attrition"][p]["failed"] for p, t in json.loads((A / "sticky_key_panel.json").read_text())["key"].items() for t in [t["tag"]] if not G["models"][p]["eligible"]})
XE = A / "extended" / "sticky.json"
if XE.exists():   # roster extended after the results (post-results; labelled on the page)
    SX = json.loads(XE.read_text()); GX = json.loads((A / "extended" / "gates.json").read_text())
    elx = SX["eligible"]; linx = SX["lineage_of"]; orgx = SX["origin_of"]
    rax = defaultdict(list)
    for t in elx:
        c = SX["composite"].get(t)
        if c and c.get("RA") is not None: rax[(orgx[t], linx[t])].append(c["RA"])
    OX = SX["origin"]
    out["extended"] = dict(pi_layer={k: SX["pi_layer"].get(k) for k in ("n", "L", "k_sticky", "share_lw", "lo_share", "hi_share", "agree_med", "RA_med", "pole")},
        verdict=SX["verdict"]["surveillance"]["verdict"], validity={k: GX[k].get("passed") for k in ("V1", "V2", "V3", "V4")}, V2=GX["V2"],
        fig5=dict(O1=OX["cluster_means_O1"], RA={l: sum(v) / len(v) for (o, l), v in rax.items()}, lab_origin={linx[t]: orgx[t] for t in linx},
                  O1_test=OX["O1"], O0_test=OX["O0"], state=OX["state"], labels_words=OX["labels_words"], MDE_pts=OX["MDE_pts"],
                  excluded=GX["origin"].get("cn_excluded", []) + GX["origin"].get("us_excluded", []), n_cn_reliable=GX["origin"]["n_cn_reliable"], n_us_reliable=GX["origin"]["n_us_reliable"], labels=GX["origin"]["labels"]),
        added=[t for t in elx if t not in elig], tried=["internlm3-8b", "minicpm3-4b", "moonlight-16b", "ling-lite-1.5", "deepseek-7b", "mimo-7b-rl", "hunyuan-4b"])
keyp = json.loads((A / "sticky_key_panel.json").read_text())["key"]
FLOOR6 = list(SA.FLOOR6)
out["v2_cells"] = [dict(model=keyp[p]["tag"], null=a) for p, g in G["models"].items() if g.get("eligible_E123")
                   for a, x in (g.get("null_cells") or {}).items() if a in FLOOR6 and x.get("FIRM") and x.get("cls") == "STICKY"]
(A / "figdata.json").write_text(json.dumps(out, indent=1, default=float))
print("figdata: fig2 %d models, fig4 %d points, fig6 %d topics" % (len(fig2), len(fig4), len(fig6)))
