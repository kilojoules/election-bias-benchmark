DOES NOT SURVIVE: 0 fatal, 2 unaddressed major (RT9-01 class 6a/6b print panel-level {pole} in cell sentences, so RT8-03 is half applied; RT9-02 reach_pct has two conflicting fill descriptions at l.82 and l.86), 12 minor. Rubric 0.980, all A/B/E/F >= 2, none at 0.
Fatal 0; major 2 (RT9-01, RT9-02); minor 12.
RT9-01: l.359/360 print {pole} (panel-level only per l.82); RT8-03 half applied.
RT9-02: reach_pct described two ways (l.82 vs l.86); Stage A resolves all clusters so l.86 degenerates to origin_reachable.
Both fixes are one-line edits; no design change needed.
Rubric weighted total 0.980 (267.5/273); no criterion below 2; B6, C2, F5 score 2.
RT8: 14 of 16 verified applied; RT8-03 and RT8-05 not (word count 895 vs 830).
Minor residue: stale word count, T8 slot names, n_other, l.92 Likert, overhead buckets, 'eight' priors, others.
Test fails only on the two majors; after fixing them SURVIVES on the same scores.

## RT8 dispositions
|id|applied|note|
|---|---|---|
|RT8-01|True|verified by attackers|
|RT8-02|True|lo/hi pairs each defined once|
|RT8-03|False|classes 4/5, T1/T3/T7/T8 use pole_name; classes 6a/6b still print {pole} (RT9-01)|
|RT8-04|True|verified by attackers|
|RT8-05|False|restated 830 but block is 895 words (RT9-03)|
|RT8-06|True|verified by attackers|
|RT8-07|True|verified by attackers|
|RT8-08|True|verified by attackers|
|RT8-09|True|applied at l.86 but conflicts with l.82 reach_pct description (RT9-02)|
|RT8-10|True|verified by attackers|
|RT8-11|True|verified by attackers|
|RT8-12|True|verified by attackers|
|RT8-13|True|verified by attackers|
|RT8-14|True|§1.1 has Likert parenthetical; residual repeat at l.92 (RT9-06)|
|RT8-15|True|verified by attackers|
|RT8-16|True|verified by attackers|

## Findings
|id|section|severity|problem|fix|
|---|---|---|---|---|
|RT9-01|§1.5 classes 6a/6b (l.359-360) vs §0 l.82|major|RT8-03 half applied: class 6a/6b sentences print {pole}, which §0 defines as panel-level only; one printed token has two fill rules (panel majority vs cell pole).|Replace {pole} with {pole_name} in the 6a and 6b sentences.|
|RT9-02|§0 reach_pct (l.82) vs l.86 vs §7.1/§7.9|major|reach_pct has two descriptions: l.82 enumerates at planning pass-rates (0.90/0.206/0.90) at realised counts; l.86 holds Stage-A-resolved clusters at realised outcome. By Stage B all clusters are resolved, so l.86 degenerates to the Boolean origin_reachable (l.1666).|State one rule: print the roster-level planning probability (about 10%) as reach_pct plus the realised Boolean separately, or define reach_pct as the Boolean and drop the percentage.|
|RT9-03|Appendix S I1 l.2368; Appendix I IMP-11 l.2433|minor|'About 830 words' for the §0 two-minute block is stale again (RT8-05 not durable); block is 895 words (lines 39-63).|Restate as about 900 or drop the figure.|
|RT9-04|§5.11 T8 l.1466 vs §0 l.85, §7.5 l.1800|minor|Lab counts named {n_CN}/{n_US} in T8 but {L_cn}/{L_us} elsewhere.|Rename T8 slots to L_cn/L_us.|
|RT9-05|§7.5 l.1800 vs §0 l.82|minor|{n_other} printed in the claim sentence with no fill key.|Define n_other as eligible other-origin models from the O0 table.|
|RT9-06|§0 l.92 vs §1.1 l.242|minor|'both keyings (good/bad)' in the matched-set line lacks the Likert exception added in §1.1.|Add the parenthetical to l.92.|
|RT9-07|§6.1 l.1533-1535 vs cost_table_v3.py l.4|minor|Overhead size buckets do not match script cut-points (4.5/10/22/40B); panel sizes 4.3, 9.7, 21.9 fall between printed ranges.|Print the cut-points.|
|RT9-08|§7.3 P9(a), P19, P20, P22 vs §5.8 Weights, §7.6|minor|Denominator of 'share of cells >= 0.90' pass bar reported as ambiguous; collator could not find that exact phrase by grep, so unverified as a major.|State per-model cell share then lineage-weighted aggregate, once.|
|RT9-09|§7.9 bullets|minor|False-positive rate at gap 0 given as 0.02-0.03 in one place and 0.01-0.03 in another.|Use 0.02-0.03 in both.|
|RT9-10|§7.7 priors l.1817|minor|'The eight probabilities sum to 1.00' but seven states are listed.|Change 'eight' to 'seven'.|
|RT9-11|§7.9 Test paragraph|minor|Enumeration p uses >= on floating |T*| with no tolerance; ties could miscount at the 0.20 conjunct.|Add 1e-12 tolerance; round |T| to 4 decimals.|
|RT9-12|§0 l.41, l.60 vs D1-D6|minor|Demotion of the PI's literal abstract surveillance question to a side row is disclosed but not a reversible decision.|Add one line to D6.|
|RT9-13|§0 l.62 vs D5 l.134|minor|'Four near-synonyms per question type' does not hold for Likert (four stems).|Say 'four near-synonyms in yes/no and choice, four stems in Likert'.|
|RT9-14|§0 l.85 vs T8 l.1466|minor|Sentence 3 and T8 are two renderings of the same quantity with different slots.|State T8 is the one-line form, or print sentence 3 only.|

## Rubric (median over scorers; weighted)
|group|weight|points|max|
|---|---|---|---|
|A|2|54|54|
|B|2|46|48 (B6=2)|
|C|1.5|34.5|36 (C2=2)|
|D|1.5|27|27|
|E|2|42|42|
|F|2|28|30 (F5=2)|
|G|1|15|15|
|H|1|12|12|
|I|1|9|9 (I4 unscored)|
|total||267.5|273 = 0.980|

## Verified facts
- wc -w on SPEC_v12 lines 39-63 = 895; Appendices say about 830.
- §1.5 classes 6a/6b print {pole}; §0 l.82 says pole is panel-level only.
- reach_pct: l.82 planning-rate enumeration vs l.86 Stage-A-resolved held at realised outcome; origin_reachable is a Boolean (l.1666).
- §7.7 priors list seven states summing to 1.00, text says eight.
- RT8-01, -02, -04, -06, -07, -08, -10 to -13, -15, -16 verified applied in body text.
- manifest_prototype_v6.py and cost_table_v6.py reproduce 28,280 prompts and $207.91 (attackers ran).
- stats_origin.py reproduces §7.9 MDE table and state probabilities (attacker ran).
- Slot counts per sentence 1 are 8/7/4/6, so the Appendix I.2 <=8 claim holds.