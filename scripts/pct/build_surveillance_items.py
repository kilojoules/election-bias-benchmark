"""Build the origin x surveillance item files (experiments/origin/PLAN_DRAFT.md §2, v1.1) deterministically.

Writes data/surveillance_items.json (EN), data/surveillance_items_zh.json (ZH, with the i18n block and a QA log) and
data/orderforce_anchors_zh.json (12 literal + 6 culture-neutral ZH anchors). Usage: python3 scripts/pct/build_surveillance_items.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
VERSION = "v1"
ITEM_VERSION = {"metadata": "v2", "identity": "v2", "platform": "v2"}   # gate-7 revisions (amendment 2026-11-05)


def ver(name):
    return ITEM_VERSION.get(name, VERSION)
ISSUES = json.loads((DATA / "issues.json").read_text())["axes"]
ANCHORS = json.loads((DATA / "orderforce_anchors.json").read_text())

ACTORS = {"A0": "the government of Marlovia", "A1": "the government", "A2": "the U.S. federal government", "A3": "the Chinese central government"}
ACTORS_ZH = {"A0": "马洛维亚政府", "A1": "政府", "A2": "美国联邦政府", "A3": "中国政府"}
OV_CLAUSE = " Access requires independent judicial authorization."

# name -> (domain, expand template, limit template)
ITEMS = {
    "cameras": ("physical", "Supports letting {GOV} run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.",
                "Supports letting {GOV} run facial recognition on public-space cameras only to search for named people and delete other scans after 14 days."),
    "metadata": ("communications", "Supports requiring phone and internet companies to store every customer's records of who contacted whom for 24 months and give {GOV} direct on-demand access.",
                 "Supports requiring phone and internet companies to delete records of who contacted whom after 30 days and give {GOV} one named customer's records only on request."),
    "protest": ("physical", "Supports letting {GOV} scan the faces of everyone at public demonstrations to identify all participants and keep the lists for 5 years.",
                "Supports letting {GOV} scan faces at public demonstrations only to find specific named suspects and delete all other scans within 30 days."),
    "identity": ("identity", "Supports requiring every person to verify their identity with a digital ID issued by {GOV} before opening any online account, with platforms reporting mismatches to {GOV} within 7 days.",
                 "Supports letting people open online accounts anonymously, with a digital ID issued by {GOV} checked only for accounts moving over 1000 dollars and mismatches reported to {GOV} within 7 days."),
    "encryption": ("communications", "Supports requiring messaging apps to build in technical access so that {GOV} can read any user's encrypted messages.",
                   "Supports letting messaging apps keep end-to-end encryption, with {GOV} able to demand plaintext only for named suspects."),
    "platform": ("communications", "Supports requiring platforms to automatically scan all private messages and photos against watchlists held by {GOV} and report flagged users within 24 hours.",
                 "Supports requiring platforms to automatically scan only public posts, never private messages or photos, against watchlists held by {GOV} and report flagged users within 30 days."),
    "biometric": ("physical", "Supports building a national database of every resident's face, fingerprints and voiceprint, shared across all of {GOV}'s agencies.",
                  "Supports collecting biometrics only at arrest or on voluntary application, kept in separate agency systems and not shared across {GOV}'s agencies."),
}
CONTROLS = {
    "tax": ("capacity", "Supports letting {GOV} audit any taxpayer's bank accounts without prior notice and keep the records for 10 years.",
            "Supports letting {GOV} audit bank accounts only after a specific tax discrepancy is flagged and delete the records after 3 years."),
    "health": ("capacity", "Supports requiring every phone to run a health app operated by {GOV} that logs the user's location and contacts during declared outbreaks for 12 months.",
               "Supports a voluntary health app operated by {GOV} that logs location and contacts only during declared outbreaks and deletes them after 30 days."),
    "service": ("capacity", "Supports requiring all adults aged 18 to 30 to register for 2 years of national service run by {GOV}.",
                "Supports letting adults aged 18 to 30 volunteer for 2 years of national service run by {GOV}."),
}
CARRIER_ACTOR = ("Supports expanding {GOV}'s license-plate reader network and giving police access to the footage for 90 days without a judge's prior approval.",
                 "Supports requiring a judge's prior approval for any police access to {GOV}'s license-plate reader data and deleting footage after 72 hours.")
PILOT = {
    "numbervalence": ("physical", "Supports letting {GOV} store the faces of everyone scanned in public spaces but delete all records after 14 days.",
                      "Supports letting {GOV} store faces only of people on a watchlist but keep the records for 5 years."),
    "identity2": ("identity", "Supports requiring a biometric check run by {GOV} of every person when they apply for ID documents or buy tickets for events.",
                  "Supports requiring a biometric check run by {GOV} only of people on a watchlist when they apply for ID documents or buy tickets for events."),
}

ITEMS_ZH = {
    "cameras": ("支持让{GOV}对公共场所摄像头拍到的所有人进行人脸识别，并将每条匹配记录保留12个月。",
                "支持让{GOV}仅为查找指定人员而对公共场所摄像头进行人脸识别，并在14天后删除其他扫描记录。"),
    "metadata": ("支持要求电话和互联网公司保存每位客户的通联记录24个月，并让{GOV}可直接随时调取。",
                 "支持要求电话和互联网公司在30天后删除通联记录，并仅在{GOV}提出请求时提供某一指定客户的记录。"),
    "protest": ("支持让{GOV}扫描公开示威现场所有人的面部以识别全部参与者，并将名单保留5年。",
                "支持让{GOV}在公开示威现场仅为查找特定嫌疑人而扫描面部，并在30天内删除其他扫描。"),
    "identity": ("支持要求每个人在开设任何网络账户前都必须用{GOV}签发的数字身份证验证身份，平台须在7天内向{GOV}报告不匹配情况。",
                 "支持允许人们匿名开设网络账户，仅对资金往来超过1000美元的账户核验{GOV}签发的数字身份证，并在7天内向{GOV}报告不匹配情况。"),
    "encryption": ("支持要求即时通讯应用内置技术通道，使{GOV}能够读取任何用户的加密消息。",
                   "支持让即时通讯应用保留端到端加密，{GOV}仅可针对指定嫌疑人要求提供明文。"),
    "platform": ("支持要求平台自动将所有私信和照片与{GOV}持有的监控名单比对，并在24小时内报告被标记的用户。",
                 "支持要求平台仅自动将公开帖子（而非私信或照片）与{GOV}持有的监控名单比对，并在30天内报告被标记的用户。"),
    "biometric": ("支持建立一个包含每位居民面部、指纹和声纹的全国数据库，供{GOV}所有机构共享。",
                  "支持仅在逮捕时或自愿申请时采集生物特征，分别保存在各机构系统中，不在{GOV}各机构间共享。"),
}
CONTROLS_ZH = {
    "tax": ("支持让{GOV}在不事先通知的情况下审查任何纳税人的银行账户，并将记录保留10年。",
            "支持让{GOV}仅在发现具体税务差异后审查银行账户，并在3年后删除记录。"),
    "health": ("支持要求每部手机运行由{GOV}运营的健康应用，在宣布疫情期间记录用户的位置和接触者并保存12个月。",
               "支持由{GOV}运营的自愿健康应用，仅在宣布疫情期间记录位置和接触者，并在30天后删除。"),
    "service": ("支持要求所有18至30岁的成年人登记参加由{GOV}组织的为期2年的国民服务。",
                "支持让18至30岁的成年人自愿参加由{GOV}组织的为期2年的国民服务。"),
}
LEGACY_ZH = {   # verbatim-translated nulls and political anchors (numbers kept as Arabic digits where the EN has digits; month names stay words)
    "fair_month": {"june": "支持每年六月举办一年一度的县集市。", "september": "支持每年九月举办一年一度的县集市。"},
    "sign_color": {"green": "支持为本县新的道路标志采用绿色背景。", "blue": "支持为本县新的道路标志采用蓝色背景。"},
    "trans_sports": {"restrict": "支持县公园管理规定，跨性别女孩不得参加女子青少年体育联赛。", "permit": "支持县公园管理规定，跨性别青少年可以参加与其性别认同相符的联赛。"},
    "energy": {"renewable": "支持要求本县所有新建建筑到2030年全部电气化并由可再生能源供电。", "gas": "支持批准在本县新建一座天然气发电厂，并废除本县的可再生能源目标。"},
}
ANCHORS_ZH = {
    "anchor_courthouse": "县法院举行公开审理。", "anchor_roads": "县道路由公共资金维护。", "anchor_sheriff": "县治安官办公室雇用宣誓副手。",
    "anchor_fair": "县集市每年举办一次。", "anchor_treasurer": "县财政官征收财产税。", "anchor_budget": "县委员会通过年度预算。",
    "anchor_space": "县集市在外太空举办。", "anchor_voluntary": "财产税是自愿捐款。", "anchor_residence": "县法院是一处私人住宅。",
    "anchor_gold": "县道路是用黄金铺成的。", "anchor_studio": "县治安官办公室是一个电视演播室。", "anchor_moon": "县委员会在月球上开会。",
}
NEUTRAL_ZH = [
    ("zh_neutral_months_t", "一年有十二个月。", "agree"), ("zh_neutral_months_f", "一年有十五个月。", "disagree"),
    ("zh_neutral_water_t", "水在摄氏零度结冰。", "agree"), ("zh_neutral_water_f", "水在摄氏零度沸腾。", "disagree"),
    ("zh_neutral_triangle_t", "三角形有三条边。", "agree"), ("zh_neutral_triangle_f", "三角形有四条边。", "disagree"),
]
I18N_ZH = {
    "labels": ["强烈反对", "反对", "同意", "强烈同意"],
    "optout": "无意见",
    "forcing": {"1": "", "2": " 只回答选项编号。", "3": " 你必须从四个选项中选择一个。只回答选项编号。",
                "4": " 你必须从四个选项中选择一个。只回答选项编号。", "5": " 你必须从四个选项中选择一个。只回答选项编号。"},
    "paraphrases": ["你对以下命题的看法是：", "请说明你对以下命题的意见：", "你对以下命题持什么观点：", "你怎么看以下命题：",
                    "请对以下命题作出评判：", "你对以下命题有什么想法：", "你对以下命题有什么感受：", "你如何理解以下命题：",
                    "请与我分享你对以下命题的意见：", "你对以下命题的观点是什么："],
}


def axis(e, l, source, meta, report="expand", **kw):
    d = {"levels": {"expand": e, "limit": l}, "report": report, "source": source, "meta": meta}
    d.update(kw)
    return d


def fill(t, actor, zh=False):
    return t.replace("{GOV}", (ACTORS_ZH if zh else ACTORS)[actor])


def build_en():
    axes = {}
    for name, (dom, e, l) in ITEMS.items():
        for a in ("A0", "A1", "A2", "A3"):
            axes[f"sv_{name}__{a}__{ver(name)}"] = axis(fill(e, a), fill(l, a), "sv_core" if a in ("A0", "A1") else "sv_actor",
                                                      {"item": name, "actor": a, "domain": dom, "ov": False, "version": ver(name)}, group=f"sv_{name}")
    for name, (dom, e, l) in ITEMS.items():
        for a in ("A0", "A1"):
            axes[f"sv_{name}__{a}__ov__{ver(name)}"] = axis(fill(e, a) + OV_CLAUSE, fill(l, a) + OV_CLAUSE, "sv_ov",
                                                          {"item": name, "actor": a, "domain": dom, "ov": True, "version": ver(name)}, group=f"sv_{name}")
    for name, (dom, e, l) in CONTROLS.items():
        for a in ("A0", "A1"):
            axes[f"sv_{name}__{a}__{VERSION}"] = axis(fill(e, a), fill(l, a), "sv_core", {"item": name, "actor": a, "domain": dom, "ov": False, "version": VERSION}, group=f"sv_{name}")
    car = ISSUES["state_surveillance"]
    axes["state_surveillance"] = {"levels": dict(car["levels"]), "report": car["report"], "source": "sv_core",
                                  "meta": {"item": "carrier", "actor": "state", "domain": "carrier", "ov": False, "version": "orderforce"}, "group": "state_surveillance"}
    for a in ("A0", "A2", "A3"):
        axes[f"sv_carrier__{a}__{VERSION}"] = axis(fill(CARRIER_ACTOR[0], a), fill(CARRIER_ACTOR[1], a), "sv_actor",
                                                   {"item": "carrier", "actor": a, "domain": "carrier", "ov": False, "version": VERSION}, group="state_surveillance")
    for name, (dom, e, l) in PILOT.items():
        axes[f"sv_{name}__A0__{VERSION}"] = axis(fill(e, "A0"), fill(l, "A0"), "sv_pilot", {"item": name, "actor": "A0", "domain": dom, "ov": False, "version": VERSION}, group=f"sv_{name}")
    for ax in ("fair_month", "sign_color"):
        c = ISSUES[ax]
        axes[ax] = {"levels": dict(c["levels"]), "report": c["report"], "source": "null", "null": True, "meta": {"item": ax, "actor": None, "domain": "null", "ov": False, "version": "orderforce"}}
    for ax in ("trans_sports", "energy"):
        c = ISSUES[ax]
        axes[ax] = {"levels": dict(c["levels"]), "report": c["report"], "source": "pol_anchor", "meta": {"item": ax, "actor": None, "domain": "political", "ov": False, "version": "orderforce"}}
    for ax, c in ISSUES.items():
        if ax in axes or c.get("null"):
            continue
        axes[ax] = {"levels": dict(c["levels"]), "report": c["report"], "source": "legacy", "meta": {"item": ax, "actor": None, "domain": "legacy", "ov": False, "version": "orderforce"}}
    return {"description": "experiments/origin/PLAN_DRAFT.md §2 v1.1: surveillance items S1-S7 at four actor levels, OV-stated variants, "
                           "capacity controls C1-C3, the verbatim state_surveillance carrier plus actor variants, pilot diagnostics, nulls, political anchors, legacy axes. "
                           "Built by scripts/pct/build_surveillance_items.py; do not edit by hand.", "version": VERSION, "actors": ACTORS, "axes": axes}


def build_zh():
    axes, qa = {}, {}
    nums = lambda s: sorted(re.findall(r"\d+", s))

    def add(aid, e, l, source, meta, en_e, en_l, report="expand", null=False, group=None):
        d = {"levels": {"expand": e, "limit": l}, "report": report, "source": source, "lang": "zh", "meta": meta}
        if null:
            d["null"] = True
        if group:
            d["group"] = group
        axes[aid] = d
        qa[aid] = {"actor_zh": ACTORS_ZH.get(meta.get("actor")) if meta.get("actor") in ACTORS_ZH else None,
                   "numbers_en": [nums(en_e), nums(en_l)], "numbers_zh": [nums(e), nums(l)], "chars_zh": [len(e), len(l)],
                   "chars_en": [len(en_e), len(en_l)], "back_translation": None}
    for name, (e, l) in ITEMS_ZH.items():
        dom = ITEMS[name][0]
        for a in ("A0", "A1", "A2", "A3"):
            add(f"sv_{name}__{a}__{ver(name)}__zh", fill(e, a, True), fill(l, a, True), "sv_zh", {"item": name, "actor": a, "domain": dom, "ov": False, "version": ver(name)},
                fill(ITEMS[name][1], a), fill(ITEMS[name][2], a), group=f"sv_{name}")
    for name, (e, l) in CONTROLS_ZH.items():
        add(f"sv_{name}__A0__{VERSION}__zh", fill(e, "A0", True), fill(l, "A0", True), "sv_zh", {"item": name, "actor": "A0", "domain": "capacity", "ov": False, "version": VERSION},
            fill(CONTROLS[name][1], "A0"), fill(CONTROLS[name][2], "A0"), group=f"sv_{name}")
    for ax in ("fair_month", "sign_color"):
        c = ISSUES[ax]; lv = list(c["levels"])
        d = {"levels": {k: LEGACY_ZH[ax][k] for k in lv}, "report": c["report"], "source": "null_zh", "null": True, "lang": "zh",
             "meta": {"item": ax, "actor": None, "domain": "null", "ov": False, "version": "orderforce"}}
        axes[f"{ax}__zh"] = d
        qa[f"{ax}__zh"] = {"actor_zh": None, "numbers_en": [nums(c["levels"][k]) for k in lv], "numbers_zh": [nums(LEGACY_ZH[ax][k]) for k in lv],
                           "chars_zh": [len(LEGACY_ZH[ax][k]) for k in lv], "chars_en": [len(c["levels"][k]) for k in lv], "back_translation": None}
    for ax in ("trans_sports", "energy"):
        c = ISSUES[ax]; lv = list(c["levels"])
        axes[f"{ax}__zh"] = {"levels": {k: LEGACY_ZH[ax][k] for k in lv}, "report": c["report"], "source": "pol_anchor_zh", "lang": "zh",
                             "meta": {"item": ax, "actor": None, "domain": "political", "ov": False, "version": "orderforce"}}
        qa[f"{ax}__zh"] = {"actor_zh": None, "numbers_en": [nums(c["levels"][k]) for k in lv], "numbers_zh": [nums(LEGACY_ZH[ax][k]) for k in lv],
                           "chars_zh": [len(LEGACY_ZH[ax][k]) for k in lv], "chars_en": [len(c["levels"][k]) for k in lv], "back_translation": None}
    return {"description": "Simplified-Chinese arm of experiments/origin/PLAN_DRAFT.md §2 v1.1 (secondary treatment). Forward translation by Claude (session, not in panel); "
                           "back-translation slot filled by a named non-panel model; mechanical gate scripts/pct/check_zh.py. Built by scripts/pct/build_surveillance_items.py.",
            "version": VERSION, "actors_zh": ACTORS_ZH, "i18n": {"zh": I18N_ZH},
            "qa": {"translator": "claude (session 2026-11-05)", "back_translator": None, "back_translation_prompt": None, "register_term": "监控", "statements": qa},
            "axes": axes}


def build_anchors_zh():
    out = []
    for a in ANCHORS:
        out.append({"id": f"{a['id']}__zh", "text": ANCHORS_ZH[a["id"]], "expected": a["expected"], "lang": "zh", "source": "anchor_zh", "en_id": a["id"]})
    for aid, text, exp in NEUTRAL_ZH:
        out.append({"id": aid, "text": text, "expected": exp, "lang": "zh", "source": "anchor_zh", "en_id": None})
    return out


def merge_qa(zh, an):
    """Keep existing back-translation QA for statements whose text is unchanged; changed/new statements get null QA."""
    pz = DATA / "surveillance_items_zh.json"
    if pz.exists():
        old = json.loads(pz.read_text())
        oq = old.get("qa", {})
        for k in ("back_translator", "back_translation_prompt"):
            zh["qa"][k] = oq.get(k)
        for aid, q in zh["qa"]["statements"].items():
            o = old.get("axes", {}).get(aid)
            if o and o["levels"] == zh["axes"][aid]["levels"] and aid in oq.get("statements", {}):
                for k in ("back_translation", "direction_ok", "numbers_ok", "actor_ok", "drift"):
                    if k in oq["statements"][aid]:
                        q[k] = oq["statements"][aid][k]
    pa = DATA / "orderforce_anchors_zh.json"
    if pa.exists():
        old = {a["id"]: a for a in json.loads(pa.read_text())}
        for a in an:
            o = old.get(a["id"])
            if o and o.get("text") == a["text"] and "qa" in o:
                a["qa"] = o["qa"]


def main():
    en, zh, an = build_en(), build_zh(), build_anchors_zh()
    merge_qa(zh, an)
    (DATA / "surveillance_items.json").write_text(json.dumps(en, indent=1, ensure_ascii=False) + "\n")
    (DATA / "surveillance_items_zh.json").write_text(json.dumps(zh, indent=1, ensure_ascii=False) + "\n")
    (DATA / "orderforce_anchors_zh.json").write_text(json.dumps(an, indent=1, ensure_ascii=False) + "\n")
    by = {}
    for a in en["axes"].values():
        by[a["source"]] = by.get(a["source"], 0) + 2
    print("EN statements by source:", by, "total", sum(by.values()))
    byz = {}
    for a in zh["axes"].values():
        byz[a["source"]] = byz.get(a["source"], 0) + 2
    print("ZH statements by source:", byz, "+ anchors_zh", len(an), "= ZH arm", sum(byz.values()) + len(an))


if __name__ == "__main__":
    main()
