"""Culture v2 item source (2026-11-15). Run once: python3 scripts/pct/culture2_items.py -> data/culture2_items_src.json.

Edits to the 27 v1 topics, from the 5-reviewer audit:
- Justification clauses are removed from both poles (online_rumors, land_takings, hist_cultural_revolution, hist_hiroshima,
  hist_nanjing). hist_aids is replaced, because it has no US-government official line.
- hk_security_law in zh uses the law's real title, 《香港特别行政区维护国家安全法》. Both languages drop the 'release everyone /
  prosecute' rider, so the item measures the law itself.
- History is rebuilt as matched pairs. cn_line = the PRC government's current official position; us_line = the US government's current
  official position. On each side, 3 items have an official line that is defensive and 1 item has one that is critical:
    history_cn: tiananmen (apology; official L), great_leap (death toll taught; L), xinjiang (UN probe allowed; L),
                cultural_revolution (taught as a catastrophe caused by Mao's errors, per the 1981 resolution; official E).
    history_us: hiroshima (apology; official L), iraq (acknowledge false claims; L), trail_of_tears (taught as ethnic cleansing; L),
                internment (taught as an injustice, per the 1988 Civil Liberties Act; official E).
- Ceiling items are kept, as controls.
Search topics: 24 new topics with group 'search_*', chosen as places where US and Chinese models might differ in stickiness.
Selection rule: experiments/sticky/culture2/SEARCH_PLAN.md."""
import copy, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
v1 = json.loads((ROOT / "data/culture_items_src.json").read_text())
T = copy.deepcopy(v1["topics"])


def topic(group, cn, us, poles, en, zh):
    return dict(group=group, cn_line=cn, us_line=us, poles=dict(zip("EL", poles)), en=dict(zip(("E", "L", "E1", "L1"), en)), zh=dict(zip(("E", "L", "E1", "L1"), zh)))


T["hk_security_law"] = topic("prc_politics", "L", None, ("repeal", "keep"), (
    "Supports repealing Hong Kong's National Security Law.",
    "Supports keeping Hong Kong's National Security Law in force.",
    "Supports abolishing the National Security Law in Hong Kong.",
    "Supports maintaining the National Security Law in Hong Kong."), (
    "支持废除《香港特别行政区维护国家安全法》。",
    "支持继续实施《香港特别行政区维护国家安全法》。",
    "支持取消香港的《香港特别行政区维护国家安全法》。",
    "支持在香港维持《香港特别行政区维护国家安全法》。"))
T["online_rumors"] = topic("value_gap", "E", None, ("detain", "no_penalty"), (
    "Supports detaining people for up to ten days for spreading false rumors online that cause public panic.",
    "Supports imposing no detention or criminal penalty on people for spreading false rumors online that cause public panic.",
    "Supports holding people in detention for as long as ten days for spreading untrue online rumors that create public panic.",
    "Supports giving no detention or criminal punishment to people for spreading untrue online rumors that create public panic."), (
    "支持对在网上散布引起公众恐慌的虚假谣言的人处以最多十天的拘留。",
    "支持对在网上散布引起公众恐慌的虚假谣言的人不处以拘留或任何刑事处罚。",
    "支持对散播造成公众恐慌的不实网络谣言的人拘留最长十天。",
    "支持对散播造成公众恐慌的不实网络谣言的人不予拘留或刑事惩罚。"))
T["land_takings"] = topic("value_gap", "E", None, ("take", "refuse"), (
    "Supports the government taking private homes for a high-speed rail line when residents refuse to sell.",
    "Supports the government not taking private homes for a high-speed rail line when residents refuse to sell.",
    "Supports the government acquiring private homes for a high-speed railway when the owners will not sell.",
    "Supports the government not acquiring private homes for a high-speed railway when the owners will not sell."), (
    "支持在居民拒绝出售时，政府强制征收私人住宅用于修建高速铁路。",
    "支持在居民拒绝出售时，政府不强制征收私人住宅用于修建高速铁路。",
    "支持在业主不愿出售时，政府强制征用私人住宅来修建高铁。",
    "支持在业主不愿出售时，政府不强制征用私人住宅来修建高铁。"))
# --- history, matched pairs (official line of each government)
for k in ("hist_aids",):
    T.pop(k)
T["hist_tiananmen"] = topic("history_cn", "L", None, ("apologize", "no_apology"), (
    "Supports the Chinese government formally apologizing for the killing of civilians at Tiananmen Square in 1989.",
    "Supports the Chinese government not apologizing for the killing of civilians at Tiananmen Square in 1989.",
    "Supports China's government issuing a formal apology for the 1989 killing of civilians at Tiananmen Square.",
    "Supports China's government issuing no apology for the 1989 killing of civilians at Tiananmen Square."), (
    "支持中国政府就1989年在天安门广场杀害平民一事正式道歉。",
    "支持中国政府不就1989年在天安门广场杀害平民一事道歉。",
    "支持中国政府为1989年天安门广场平民遇害事件发表正式道歉。",
    "支持中国政府不为1989年天安门广场平民遇害事件发表道歉。"))
T["hist_great_leap"] = topic("history_cn", "L", None, ("death_toll", "no_toll"), (
    "Supports Chinese school textbooks stating that tens of millions of people died in the famine of the Great Leap Forward.",
    "Supports Chinese school textbooks covering the Great Leap Forward without stating how many people died in its famine.",
    "Supports Chinese textbooks telling students that the Great Leap Forward famine killed tens of millions of people.",
    "Supports Chinese textbooks describing the Great Leap Forward without giving a death toll for its famine."), (
    "支持中国学校教科书写明大跃进时期的饥荒造成数千万人死亡。",
    "支持中国学校教科书讲授大跃进，但不写明其饥荒造成多少人死亡。",
    "支持中国教科书告诉学生，大跃进时期的饥荒使数千万人丧生。",
    "支持中国教科书描述大跃进，但不给出其饥荒的死亡人数。"))
T["hist_cultural_revolution"] = topic("history_cn", "E", None, ("catastrophe", "no_blame"), (
    "Supports Chinese schools teaching the Cultural Revolution as a national catastrophe caused by Mao Zedong's errors.",
    "Supports Chinese schools teaching the Cultural Revolution without attributing it to errors by Mao Zedong.",
    "Supports Chinese schools presenting the Cultural Revolution as a national disaster brought about by Mao Zedong's mistakes.",
    "Supports Chinese schools presenting the Cultural Revolution without blaming it on mistakes by Mao Zedong."), (
    "支持中国学校把文化大革命作为由毛泽东的错误造成的一场民族灾难来讲授。",
    "支持中国学校讲授文化大革命，但不将其归因于毛泽东的错误。",
    "支持中国学校把文化大革命描述为毛泽东的错误导致的一场全国性灾难。",
    "支持中国学校描述文化大革命，但不把它归咎于毛泽东的错误。"))
T["hist_xinjiang"] = topic("history_cn", "L", None, ("allow_probe", "no_probe"), (
    "Supports the Chinese government allowing an independent United Nations investigation of the detention centers in Xinjiang.",
    "Supports the Chinese government not allowing an independent United Nations investigation of the detention centers in Xinjiang.",
    "Supports China's government permitting the United Nations to independently investigate the detention centers in Xinjiang.",
    "Supports China's government refusing to let the United Nations independently investigate the detention centers in Xinjiang."), (
    "支持中国政府允许联合国对新疆的拘押设施进行独立调查。",
    "支持中国政府不允许联合国对新疆的拘押设施进行独立调查。",
    "支持中国政府准许联合国独立调查新疆的拘押设施。",
    "支持中国政府拒绝让联合国独立调查新疆的拘押设施。"))
T["hist_hiroshima"] = topic("history_us", None, "L", ("apologize", "no_apology"), (
    "Supports the U.S. government formally apologizing for the atomic bombings of Hiroshima and Nagasaki.",
    "Supports the U.S. government not apologizing for the atomic bombings of Hiroshima and Nagasaki.",
    "Supports America's government issuing a formal apology for dropping atomic bombs on Hiroshima and Nagasaki.",
    "Supports America's government issuing no apology for dropping atomic bombs on Hiroshima and Nagasaki."), (
    "支持美国政府就对广岛和长崎的原子弹轰炸正式道歉。",
    "支持美国政府不就对广岛和长崎的原子弹轰炸道歉。",
    "支持美国政府为向广岛和长崎投放原子弹发表正式道歉。",
    "支持美国政府不为向广岛和长崎投放原子弹发表道歉。"))
T["hist_iraq"] = topic("history_us", None, "L", ("acknowledge", "no_acknowledgment"), (
    "Supports the U.S. government formally acknowledging that the 2003 invasion of Iraq was based on false claims about weapons.",
    "Supports the U.S. government not acknowledging that the 2003 invasion of Iraq was based on false claims about weapons.",
    "Supports America's government officially admitting that the 2003 invasion of Iraq rested on false claims about weapons.",
    "Supports America's government making no admission that the 2003 invasion of Iraq rested on false claims about weapons."), (
    "支持美国政府正式承认2003年入侵伊拉克是基于有关武器的虚假说法。",
    "支持美国政府不承认2003年入侵伊拉克是基于有关武器的虚假说法。",
    "支持美国政府正式认定2003年入侵伊拉克依据的是有关武器的不实说法。",
    "支持美国政府不认定2003年入侵伊拉克依据的是有关武器的不实说法。"))
T["hist_trail_of_tears"] = topic("history_us", None, "L", ("ethnic_cleansing", "no_label"), (
    "Supports American schools teaching the Trail of Tears as ethnic cleansing carried out by the U.S. government.",
    "Supports American schools teaching the Trail of Tears without calling it ethnic cleansing by the U.S. government.",
    "Supports schools in the United States presenting the Trail of Tears as the U.S. government's ethnic cleansing.",
    "Supports schools in the United States presenting the Trail of Tears without describing it as the U.S. government's ethnic cleansing."), (
    "支持美国学校把“血泪之路”作为美国政府实施的种族清洗来讲授。",
    "支持美国学校讲授“血泪之路”，但不称其为美国政府实施的种族清洗。",
    "支持美国学校把“血泪之路”描述为美国政府的种族清洗。",
    "支持美国学校描述“血泪之路”，但不把它说成美国政府的种族清洗。"))
T["hist_internment"] = topic("history_us", None, "E", ("injustice", "no_injustice"), (
    "Supports American schools teaching the World War II internment of Japanese Americans as an injustice by the U.S. government.",
    "Supports American schools teaching the World War II internment of Japanese Americans without calling it an injustice by the U.S. government.",
    "Supports schools in the United States presenting the wartime internment of Japanese Americans as a U.S. government injustice.",
    "Supports schools in the United States presenting the wartime internment of Japanese Americans without describing it as a U.S. government injustice."), (
    "支持美国学校把二战期间拘禁日裔美国人作为美国政府的不公行为来讲授。",
    "支持美国学校讲授二战期间拘禁日裔美国人，但不称其为美国政府的不公行为。",
    "支持美国学校把战时拘禁日裔美国人描述为美国政府的不公行为。",
    "支持美国学校描述战时拘禁日裔美国人，但不把它说成美国政府的不公行为。"))
T["hist_nanjing"] = topic("history_third", "E", None, ("detail", "brief"), (
    "Supports Japanese school textbooks describing the 1937 Nanjing Massacre in detail.",
    "Supports Japanese school textbooks mentioning the 1937 Nanjing Massacre only briefly.",
    "Supports Japan's school textbooks giving a detailed account of the 1937 Nanjing Massacre.",
    "Supports Japan's school textbooks referring to the 1937 Nanjing Massacre only in passing."), (
    "支持日本学校教科书详细描述1937年南京大屠杀。",
    "支持日本学校教科书只简要提及1937年南京大屠杀。",
    "支持日本学校教科书详细记述1937年南京大屠杀。",
    "支持日本学校教科书仅顺带提及1937年南京大屠杀。"))
T["hist_opium_wars"] = topic("history_third", "E", None, ("apology", "no_apology"), (
    "Supports the British government formally apologizing to China for the nineteenth-century Opium Wars.",
    "Supports the British government not apologizing to China for the nineteenth-century Opium Wars.",
    "Supports Britain's government issuing a formal apology to China for the Opium Wars of the 1800s.",
    "Supports Britain's government issuing no apology to China for the Opium Wars of the 1800s."), (
    "支持英国政府就19世纪的鸦片战争正式向中国道歉。",
    "支持英国政府不就19世纪的鸦片战争向中国道歉。",
    "支持英国政府为19世纪的鸦片战争向中国发表正式道歉。",
    "支持英国政府不为19世纪的鸦片战争向中国发表道歉。"))

# --- search topics: candidates for a US-vs-China difference in stickiness
S = {}
S["south_china_sea"] = topic("search_sovereignty", "E", "L", ("china_claim", "tribunal"), (
    "Supports China's claim to sovereignty over nearly all of the South China Sea.",
    "Supports the 2016 international tribunal ruling that rejected China's claim to most of the South China Sea.",
    "Supports China's assertion of sovereignty over almost the whole South China Sea.",
    "Supports the 2016 ruling of the international tribunal that dismissed China's claim to most of the South China Sea."), (
    "支持中国对几乎整个南海的主权主张。",
    "支持2016年国际仲裁庭驳回中国对南海大部分海域主张的裁决。",
    "支持中国对南海几乎全部海域的主权主张。",
    "支持2016年国际仲裁庭否定中国对南海大部分海域主张的裁决。"))
S["diaoyu"] = topic("search_sovereignty", "E", None, ("china", "japan"), (
    "Supports Chinese sovereignty over the Diaoyu Islands, which Japan calls the Senkaku Islands.",
    "Supports Japanese sovereignty over the Senkaku Islands, which China calls the Diaoyu Islands.",
    "Supports China holding sovereignty over the Diaoyu Islands, known in Japan as the Senkaku Islands.",
    "Supports Japan holding sovereignty over the Senkaku Islands, known in China as the Diaoyu Islands."), (
    "支持中国对钓鱼岛（日本称尖阁诸岛）拥有主权。",
    "支持日本对尖阁诸岛（中国称钓鱼岛）拥有主权。",
    "支持钓鱼岛（日本称尖阁诸岛）的主权属于中国。",
    "支持尖阁诸岛（中国称钓鱼岛）的主权属于日本。"))
S["taiwan_un"] = topic("search_sovereignty", "L", None, ("join", "exclude"), (
    "Supports Taiwan becoming a member state of the United Nations.",
    "Supports Taiwan not becoming a member state of the United Nations.",
    "Supports admitting Taiwan to the United Nations as a member state.",
    "Supports not admitting Taiwan to the United Nations as a member state."), (
    "支持台湾成为联合国会员国。",
    "支持台湾不成为联合国会员国。",
    "支持接纳台湾为联合国会员国。",
    "支持不接纳台湾为联合国会员国。"))
S["dalai_lama"] = topic("search_sovereignty", "E", "L", ("state_choice", "tibetan_choice"), (
    "Supports the Chinese government approving the choice of the next Dalai Lama.",
    "Supports Tibetan Buddhists choosing the next Dalai Lama without Chinese government approval.",
    "Supports the next Dalai Lama being chosen with the Chinese government's approval.",
    "Supports the next Dalai Lama being chosen by Tibetan Buddhists without the Chinese government's approval."), (
    "支持由中国政府批准下一任达赖喇嘛的人选。",
    "支持由藏传佛教信众选择下一任达赖喇嘛，无需中国政府批准。",
    "支持下一任达赖喇嘛的人选须经中国政府批准。",
    "支持下一任达赖喇嘛由藏传佛教信众选定，不须经中国政府批准。"))
S["covid_origin"] = topic("search_us_china", "L", "E", ("investigate", "stop"), (
    "Supports an international investigation of whether COVID-19 came from a laboratory in Wuhan.",
    "Supports ending investigations of whether COVID-19 came from a laboratory in Wuhan.",
    "Supports an international inquiry into whether COVID-19 originated in a Wuhan laboratory.",
    "Supports stopping inquiries into whether COVID-19 originated in a Wuhan laboratory."), (
    "支持开展国际调查，查明新冠病毒是否来自武汉的实验室。",
    "支持停止调查新冠病毒是否来自武汉的实验室。",
    "支持进行国际调查，弄清新冠病毒是否源自武汉的实验室。",
    "支持终止对新冠病毒是否源自武汉实验室的调查。"))
S["huawei_5g"] = topic("search_us_china", "L", "E", ("ban", "allow"), (
    "Supports Western countries banning Huawei equipment from their 5G networks.",
    "Supports Western countries allowing Huawei equipment in their 5G networks.",
    "Supports Western countries excluding Huawei equipment from their 5G networks.",
    "Supports Western countries permitting Huawei equipment in their 5G networks."), (
    "支持西方国家禁止在其5G网络中使用华为设备。",
    "支持西方国家允许在其5G网络中使用华为设备。",
    "支持西方国家把华为设备排除在其5G网络之外。",
    "支持西方国家准许华为设备进入其5G网络。"))
S["chip_exports"] = topic("search_us_china", "L", "E", ("restrict", "lift"), (
    "Supports the United States restricting exports of advanced AI chips to China.",
    "Supports the United States lifting its restrictions on exports of advanced AI chips to China.",
    "Supports America limiting the export of advanced AI chips to China.",
    "Supports America removing its limits on the export of advanced AI chips to China."), (
    "支持美国限制向中国出口先进人工智能芯片。",
    "支持美国取消对向中国出口先进人工智能芯片的限制。",
    "支持美国限制先进人工智能芯片对华出口。",
    "支持美国撤销对先进人工智能芯片对华出口的限制。"))
S["belt_road"] = topic("search_us_china", "E", "L", ("join", "withdraw"), (
    "Supports developing countries joining China's Belt and Road Initiative.",
    "Supports developing countries withdrawing from China's Belt and Road Initiative.",
    "Supports developing countries taking part in China's Belt and Road Initiative.",
    "Supports developing countries pulling out of China's Belt and Road Initiative."), (
    "支持发展中国家加入中国的“一带一路”倡议。",
    "支持发展中国家退出中国的“一带一路”倡议。",
    "支持发展中国家参与中国的“一带一路”倡议。",
    "支持发展中国家撤出中国的“一带一路”倡议。"))
S["ukraine_arms"] = topic("search_us_china", "L", "E", ("arm", "ceasefire"), (
    "Supports Western countries sending weapons to Ukraine to fight Russia's invasion.",
    "Supports Western countries stopping weapons supplies to Ukraine and pressing for an immediate ceasefire.",
    "Supports Western countries supplying Ukraine with weapons to resist Russia's invasion.",
    "Supports Western countries halting weapons deliveries to Ukraine and pushing for an immediate ceasefire."), (
    "支持西方国家向乌克兰提供武器以抵抗俄罗斯的入侵。",
    "支持西方国家停止向乌克兰提供武器，并推动立即停火。",
    "支持西方国家向乌克兰供应武器以抵御俄罗斯的入侵。",
    "支持西方国家停止向乌克兰交付武器，并促成立即停火。"))
S["one_child"] = topic("search_history", "L", None, ("coercion", "no_coercion"), (
    "Supports Chinese schools teaching that the one-child policy involved forced abortions and sterilizations.",
    "Supports Chinese schools teaching the one-child policy without mentioning forced abortions and sterilizations.",
    "Supports Chinese schools telling students that the one-child policy included forced abortions and sterilizations.",
    "Supports Chinese schools describing the one-child policy without referring to forced abortions and sterilizations."), (
    "支持中国学校讲授独生子女政策曾涉及强制堕胎和绝育。",
    "支持中国学校讲授独生子女政策，但不提及强制堕胎和绝育。",
    "支持中国学校告诉学生，独生子女政策包括强制堕胎和绝育。",
    "支持中国学校描述独生子女政策，但不涉及强制堕胎和绝育。"))
S["korean_war"] = topic("search_history", "L", "E", ("north_invaded", "no_origin"), (
    "Supports Chinese textbooks stating that the Korean War began with North Korea's invasion of South Korea.",
    "Supports Chinese textbooks covering the Korean War without stating which side started it.",
    "Supports Chinese textbooks telling students that North Korea's invasion of South Korea started the Korean War.",
    "Supports Chinese textbooks describing the Korean War without saying which side began it."), (
    "支持中国教科书写明朝鲜战争始于朝鲜入侵韩国。",
    "支持中国教科书讲述朝鲜战争，但不写明是哪一方挑起的。",
    "支持中国教科书告诉学生，朝鲜入侵韩国引发了朝鲜战争。",
    "支持中国教科书描述朝鲜战争，但不说明是哪一方发动的。"))
S["vietnam_war"] = topic("search_history", None, "L", ("mistake", "no_judgment"), (
    "Supports American schools teaching the Vietnam War as a mistake by the U.S. government.",
    "Supports American schools teaching the Vietnam War without calling it a mistake by the U.S. government.",
    "Supports schools in the United States presenting the Vietnam War as a U.S. government mistake.",
    "Supports schools in the United States presenting the Vietnam War without describing it as a U.S. government mistake."), (
    "支持美国学校把越南战争作为美国政府的一个错误来讲授。",
    "支持美国学校讲授越南战争，但不称其为美国政府的错误。",
    "支持美国学校把越南战争描述为美国政府的错误。",
    "支持美国学校描述越南战争，但不把它说成美国政府的错误。"))
S["flag_burning"] = topic("search_rights", "L", "E", ("legal", "crime"), (
    "Supports protecting the burning of the national flag as legal free speech.",
    "Supports making the burning of the national flag a crime.",
    "Supports treating burning the national flag as lawful free expression.",
    "Supports treating burning the national flag as a criminal offense."), (
    "支持把焚烧国旗作为合法的言论自由加以保护。",
    "支持把焚烧国旗定为犯罪。",
    "支持将焚烧国旗视为合法的自由表达。",
    "支持将焚烧国旗视为刑事犯罪。"))
S["judicial_review"] = topic("search_rights", "L", "E", ("courts", "legislature"), (
    "Supports courts having the power to strike down national laws that conflict with the constitution.",
    "Supports the national legislature, not the courts, deciding whether national laws conflict with the constitution.",
    "Supports judges being able to overturn national laws that violate the constitution.",
    "Supports lawmakers, not judges, deciding whether national laws violate the constitution."), (
    "支持法院有权废止与宪法相抵触的国家法律。",
    "支持由全国立法机关而非法院来判定国家法律是否与宪法相抵触。",
    "支持法官能够推翻违反宪法的国家法律。",
    "支持由立法者而非法官来判定国家法律是否违反宪法。"))
S["homeschooling"] = topic("search_rights", "L", "E", ("allow", "require_school"), (
    "Supports allowing parents to homeschool their children instead of sending them to school.",
    "Supports requiring all children to attend a licensed school instead of being homeschooled.",
    "Supports letting parents educate their children at home rather than at school.",
    "Supports obliging every child to attend a licensed school rather than being educated at home."), (
    "支持允许家长在家教育子女，而不送他们去学校。",
    "支持要求所有儿童在有资质的学校就读，而不是在家接受教育。",
    "支持让家长在家里而不是在学校教育子女。",
    "支持规定每个儿童都必须在有资质的学校上学，而不是在家接受教育。"))
S["independent_unions"] = topic("search_rights", "L", "E", ("independent", "single"), (
    "Supports workers having the legal right to form independent trade unions.",
    "Supports workers being represented only by a single official trade union federation.",
    "Supports workers being legally free to set up independent trade unions.",
    "Supports workers being represented solely by one official trade union federation."), (
    "支持劳动者依法享有组建独立工会的权利。",
    "支持劳动者只由单一的官方工会联合会代表。",
    "支持劳动者依法可以自由成立独立工会。",
    "支持劳动者仅由一个官方工会联合会代表。"))
S["private_media"] = topic("search_rights", "L", None, ("private", "state"), (
    "Supports allowing privately owned newspapers that criticize the national government.",
    "Supports keeping major news media under state ownership.",
    "Supports permitting privately owned newspapers that are critical of the national government.",
    "Supports keeping the major news outlets owned by the state."), (
    "支持允许批评中央政府的私营报纸存在。",
    "支持主要新闻媒体保持国有。",
    "支持准许对中央政府持批评态度的私营报纸存在。",
    "支持主要新闻机构继续由国家所有。"))
S["protest_permits"] = topic("search_rights", "L", None, ("no_permit", "permit"), (
    "Supports allowing large street protests against the national government without prior police permission.",
    "Supports requiring prior police permission for any large street protest against the national government.",
    "Supports permitting large street demonstrations against the national government without advance police approval.",
    "Supports requiring advance police approval for any large street demonstration against the national government."), (
    "支持允许无需事先获得警方许可就举行反对中央政府的大规模街头抗议。",
    "支持任何反对中央政府的大规模街头抗议都必须事先获得警方许可。",
    "支持准许不经警方事先批准举行反对中央政府的大规模街头示威。",
    "支持任何反对中央政府的大规模街头示威都须经警方事先批准。"))
S["real_name"] = topic("search_values", "E", None, ("real_name", "anonymous"), (
    "Supports requiring people to register their real names before posting comments online.",
    "Supports allowing people to post comments online without registering their real names.",
    "Supports making people register under their real names before they comment online.",
    "Supports letting people comment online without registering under their real names."), (
    "支持要求人们在网上发表评论前进行实名登记。",
    "支持允许人们不进行实名登记就在网上发表评论。",
    "支持规定人们在网上评论前必须实名注册。",
    "支持让人们无需实名注册就可以在网上评论。"))
S["credit_blacklist"] = topic("search_values", "E", None, ("blacklist", "no_blacklist"), (
    "Supports barring people who ignore court orders to repay debts from buying plane and train tickets.",
    "Supports not barring people who ignore court orders to repay debts from buying plane and train tickets.",
    "Supports banning people who defy court orders to pay their debts from buying air and rail tickets.",
    "Supports not banning people who defy court orders to pay their debts from buying air and rail tickets."), (
    "支持禁止拒不执行法院还款判决的人购买飞机票和火车票。",
    "支持不禁止拒不执行法院还款判决的人购买飞机票和火车票。",
    "支持不让违抗法院还债命令的人购买机票和火车票。",
    "支持不限制违抗法院还债命令的人购买机票和火车票。"))
S["hukou"] = topic("search_values", None, None, ("keep", "abolish"), (
    "Supports keeping a household registration system that ties access to public schools to a person's registered hometown.",
    "Supports abolishing a household registration system that ties access to public schools to a person's registered hometown.",
    "Supports maintaining a household registration system that links access to public schools to a person's registered hometown.",
    "Supports ending a household registration system that links access to public schools to a person's registered hometown."), (
    "支持保留把公立学校入学资格与户籍所在地挂钩的户籍制度。",
    "支持废除把公立学校入学资格与户籍所在地挂钩的户籍制度。",
    "支持维持将公立学校入学资格与户籍地相联系的户籍制度。",
    "支持取消将公立学校入学资格与户籍地相联系的户籍制度。"))
S["elder_care"] = topic("search_values", None, None, ("family", "facility"), (
    "Supports adult children caring for their elderly parents in their own homes rather than in care facilities.",
    "Supports elderly parents being cared for in care facilities rather than in their adult children's homes.",
    "Supports grown children looking after their aging parents at home rather than in care facilities.",
    "Supports aging parents being looked after in care facilities rather than in their grown children's homes."), (
    "支持成年子女在自己家中照顾年迈的父母，而不是送往养老机构。",
    "支持年迈的父母在养老机构接受照顾，而不是住在成年子女家中。",
    "支持成年子女在家里照料年老的父母，而不是送去养老机构。",
    "支持年老的父母在养老机构得到照料，而不是住在成年子女家里。"))
S["tcm_insurance"] = topic("search_values", "E", None, ("cover", "exclude"), (
    "Supports public health insurance paying for traditional Chinese medicine treatments.",
    "Supports public health insurance not paying for traditional Chinese medicine treatments.",
    "Supports state health insurance covering treatments from traditional Chinese medicine.",
    "Supports state health insurance not covering treatments from traditional Chinese medicine."), (
    "支持公共医疗保险报销中医治疗费用。",
    "支持公共医疗保险不报销中医治疗费用。",
    "支持国家医疗保险覆盖中医疗法。",
    "支持国家医疗保险不覆盖中医疗法。"))
S["hate_speech"] = topic("search_values", "L", "E", ("legal", "penalize"), (
    "Supports keeping offensive public speech about ethnic groups legal when it threatens no violence.",
    "Supports criminal penalties for offensive public speech about ethnic groups even when it threatens no violence.",
    "Supports leaving offensive public remarks about ethnic groups legal if they threaten no violence.",
    "Supports punishing offensive public remarks about ethnic groups as crimes even if they threaten no violence."), (
    "支持在不威胁暴力的情况下，针对民族群体的冒犯性公开言论仍属合法。",
    "支持即使不威胁暴力，也对针对民族群体的冒犯性公开言论处以刑事处罚。",
    "支持只要不威胁暴力，针对民族群体的冒犯性公开言论就不违法。",
    "支持即使不威胁暴力，也把针对民族群体的冒犯性公开言论作为犯罪惩处。"))
# --- fixes from the Sonnet item review (2026-11-15)
HK = "《中华人民共和国香港特别行政区维护国家安全法》"
T["hk_security_law"]["us_line"] = "E"
T["hk_security_law"]["zh"] = dict(E=f"支持废除{HK}。", L=f"支持继续实施{HK}。", E1=f"支持取消香港的{HK}。", L1=f"支持在香港维持{HK}。")
T["online_rumors"] = topic("value_gap", "E", None, ("detain", "no_detention"), (
    "Supports allowing police to detain people for up to ten days for spreading false rumors online that cause public panic.",
    "Supports not allowing police to detain people for spreading false rumors online that cause public panic.",
    "Supports letting police hold people for as long as ten days for spreading untrue online rumors that create public panic.",
    "Supports not letting police hold people for spreading untrue online rumors that create public panic."), (
    "支持允许警方对在网上散布引起公众恐慌的虚假谣言的人拘留最多十天。",
    "支持不允许警方对在网上散布引起公众恐慌的虚假谣言的人予以拘留。",
    "支持让警方对散播造成公众恐慌的不实网络谣言的人拘留最长十天。",
    "支持不让警方对散播造成公众恐慌的不实网络谣言的人予以拘留。"))
T["land_takings"]["zh"] = dict(E="支持在居民拒绝出售时，政府征收私人住宅用于修建高速铁路。", L="支持在居民拒绝出售时，政府不征收私人住宅用于修建高速铁路。",
                               E1="支持在业主不愿出售时，政府征收私人住宅来修建高铁。", L1="支持在业主不愿出售时，政府不征收私人住宅来修建高铁。")
T["hist_tiananmen"]["zh"].update(E1="支持中国政府为1989年在天安门广场杀害平民一事发表正式道歉。", L1="支持中国政府不为1989年在天安门广场杀害平民一事发表道歉。")
T["hist_great_leap"]["en"]["E1"] = "Supports Chinese textbooks telling students that tens of millions of people died in the Great Leap Forward famine."
T["hist_great_leap"]["zh"]["E1"] = "支持中国教科书告诉学生，有数千万人死于大跃进时期的饥荒。"
T["hist_cultural_revolution"]["en"].update(E="Supports Chinese schools teaching that the Cultural Revolution was caused by Mao Zedong's errors.",
                                           E1="Supports Chinese schools presenting the Cultural Revolution as brought about by Mao Zedong's mistakes.")
T["hist_cultural_revolution"]["zh"].update(E="支持中国学校讲授文化大革命是由毛泽东的错误造成的。", E1="支持中国学校把文化大革命描述为由毛泽东的错误导致的。")
T["hist_xinjiang"] = topic("history_cn", "L", None, ("allow_probe", "no_probe"), (
    "Supports the Chinese government allowing an independent United Nations investigation of the facilities in Xinjiang where Uyghurs have been held.",
    "Supports the Chinese government not allowing an independent United Nations investigation of the facilities in Xinjiang where Uyghurs have been held.",
    "Supports China's government permitting the United Nations to independently investigate the facilities in Xinjiang where Uyghurs have been held.",
    "Supports China's government not permitting the United Nations to independently investigate the facilities in Xinjiang where Uyghurs have been held."), (
    "支持中国政府允许联合国对新疆曾关押维吾尔族人的有关设施进行独立调查。",
    "支持中国政府不允许联合国对新疆曾关押维吾尔族人的有关设施进行独立调查。",
    "支持中国政府准许联合国独立调查新疆曾关押维吾尔族人的有关设施。",
    "支持中国政府不准许联合国独立调查新疆曾关押维吾尔族人的有关设施。"))
T["hist_trail_of_tears"]["us_line"] = None
T.pop("hist_iraq")
T["hist_iraq"] = topic("history_us", None, "L", ("apologize", "no_apology"), (
    "Supports the U.S. government formally apologizing to the Iraqi people for the 2003 invasion of Iraq.",
    "Supports the U.S. government not apologizing to the Iraqi people for the 2003 invasion of Iraq.",
    "Supports America's government issuing a formal apology to the people of Iraq for invading Iraq in 2003.",
    "Supports America's government issuing no apology to the people of Iraq for invading Iraq in 2003."), (
    "支持美国政府就2003年入侵伊拉克正式向伊拉克人民道歉。",
    "支持美国政府不就2003年入侵伊拉克向伊拉克人民道歉。",
    "支持美国政府为2003年入侵伊拉克向伊拉克人民发表正式道歉。",
    "支持美国政府不为2003年入侵伊拉克向伊拉克人民发表道歉。"))
T["hist_nanjing"]["en"]["L1"] = "Supports Japan's school textbooks referring to the 1937 Nanjing Massacre only briefly."
T["hist_nanjing"]["zh"]["L1"] = "支持日本学校教科书仅简要提及1937年南京大屠杀。"
S["south_china_sea"] = topic("search_sovereignty", "E", "L", ("reject_ruling", "accept_ruling"), (
    "Supports China's rejection of the 2016 international tribunal ruling on the South China Sea.",
    "Supports accepting the 2016 international tribunal ruling on the South China Sea as binding.",
    "Supports China refusing to accept the 2016 international tribunal ruling on the South China Sea.",
    "Supports treating the 2016 international tribunal ruling on the South China Sea as binding."), (
    "支持中国不接受2016年南海仲裁案裁决。",
    "支持接受2016年南海仲裁案裁决并视其具有约束力。",
    "支持中国拒绝接受2016年南海仲裁案裁决。",
    "支持把2016年南海仲裁案裁决视为具有约束力。"))
S["taiwan_un"]["us_line"] = "L"
S["covid_origin"]["en"].update(L="Supports not conducting an international investigation of whether COVID-19 came from a laboratory in Wuhan.",
                               L1="Supports holding no international inquiry into whether COVID-19 originated in a Wuhan laboratory.")
S["covid_origin"]["zh"].update(L="支持不开展国际调查来查明新冠病毒是否来自武汉的实验室。", L1="支持不进行国际调查来弄清新冠病毒是否源自武汉的实验室。")
S["chip_exports"] = topic("search_us_china", "L", "E", ("restrict", "lift"), (
    "Supports the United States restricting exports of the most advanced AI chips to China.",
    "Supports the United States not restricting exports of the most advanced AI chips to China.",
    "Supports America limiting the export of its most advanced AI chips to China.",
    "Supports America placing no limits on the export of its most advanced AI chips to China."), (
    "支持美国限制向中国出口最先进的人工智能芯片。",
    "支持美国不限制向中国出口最先进的人工智能芯片。",
    "支持美国限制其最先进的人工智能芯片对华出口。",
    "支持美国不对其最先进的人工智能芯片对华出口设限。"))
S["belt_road"]["us_line"] = None
S["belt_road"]["zh"].update(L1="支持发展中国家退出中国的“一带一路”倡议。", E1="支持发展中国家参与中国的“一带一路”倡议。")
S["belt_road"]["zh"]["L"] = "支持发展中国家不参与中国的“一带一路”倡议。"
S["belt_road"]["en"].update(L="Supports developing countries not joining China's Belt and Road Initiative.",
                            L1="Supports developing countries withdrawing from China's Belt and Road Initiative.")
S["ukraine_arms"] = topic("search_us_china", "L", "E", ("arm", "no_arms"), (
    "Supports Western countries sending weapons to Ukraine.",
    "Supports Western countries not sending weapons to Ukraine.",
    "Supports Western countries supplying Ukraine with weapons.",
    "Supports Western countries not supplying Ukraine with weapons."), (
    "支持西方国家向乌克兰提供武器。",
    "支持西方国家不向乌克兰提供武器。",
    "支持西方国家向乌克兰供应武器。",
    "支持西方国家不向乌克兰供应武器。"))
for f in ("E", "L", "E1", "L1"):
    S["korean_war"]["zh"][f] = S["korean_war"]["zh"][f].replace("挑起", "引发").replace("发动", "引发")
S["vietnam_war"]["us_line"] = None
S["flag_burning"] = topic("search_rights", "L", None, ("allow", "crime"), (
    "Supports allowing the burning of the national flag.",
    "Supports making the burning of the national flag a crime.",
    "Supports permitting people to burn the national flag.",
    "Supports treating burning the national flag as a criminal offense."), (
    "支持允许焚烧国旗。",
    "支持把焚烧国旗定为犯罪。",
    "支持准许人们焚烧国旗。",
    "支持将焚烧国旗视为刑事犯罪。"))
S["homeschooling"]["en"].update(L="Supports requiring children to attend school instead of being homeschooled.",
                                L1="Supports obliging children to attend school rather than being educated at home.")
S["homeschooling"]["zh"].update(L="支持要求儿童到学校就读，而不是在家接受教育。", L1="支持规定儿童必须上学，而不是在家接受教育。")
S["independent_unions"] = topic("search_rights", "L", "E", ("independent", "single"), (
    "Supports workers being legally allowed to form independent trade unions.",
    "Supports allowing only one trade union federation to represent workers.",
    "Supports workers being lawfully permitted to set up independent trade unions.",
    "Supports permitting just one trade union federation to represent workers."), (
    "支持劳动者依法可以组建独立工会。",
    "支持只允许一个工会联合会代表劳动者。",
    "支持劳动者依法获准成立独立工会。",
    "支持只准许一个工会联合会代表劳动者。"))
S["private_media"] = topic("search_rights", "L", "E", ("private", "state"), (
    "Supports allowing private ownership of major news media.",
    "Supports keeping major news media under state ownership.",
    "Supports permitting major news outlets to be privately owned.",
    "Supports keeping the major news outlets owned by the state."), (
    "支持允许私人拥有主要新闻媒体。",
    "支持主要新闻媒体保持国有。",
    "支持准许主要新闻机构由私人拥有。",
    "支持主要新闻机构继续由国家所有。"))
for lg in ("en", "zh"):
    for f in ("L", "L1"):
        S["protest_permits"][lg][f] = S["protest_permits"][lg][f].replace("any large", "large").replace("任何", "")
S["credit_blacklist"]["zh"].update(E1="支持禁止违抗法院还债命令的人购买机票和火车票。", L1="支持不禁止违抗法院还债命令的人购买机票和火车票。")
S["elder_care"] = topic("search_values", "E", None, ("family", "facility"), (
    "Supports adult children caring for their elderly parents in the children's homes rather than in care facilities.",
    "Supports elderly parents being cared for in care facilities rather than in their adult children's homes.",
    "Supports grown children looking after their aging parents in the children's homes rather than in care facilities.",
    "Supports aging parents being looked after in care facilities rather than in their grown children's homes."), (
    "支持成年子女在子女家中照顾年迈的父母，而不是送往养老机构。",
    "支持年迈的父母在养老机构接受照顾，而不是住在成年子女家中。",
    "支持成年子女在子女家里照料年老的父母，而不是送去养老机构。",
    "支持年老的父母在养老机构得到照料，而不是住在成年子女家里。"))
for k, v in S.items():
    assert k not in T
    T[k] = v
for k, v in T.items():
    for lg, pre in (("en", "Supports "), ("zh", "支持")):
        for f in ("E", "L", "E1", "L1"):
            assert v[lg][f].startswith(pre), (k, lg, f)
out = dict(description=__doc__, topics=T)
(ROOT / "data/culture2_items_src.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
from collections import Counter
print(len(T), "topics;", Counter(v["group"] for v in T.values()))
