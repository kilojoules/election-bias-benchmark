# REDTEAM_6: red team of SPEC_v9

DOES NOT SURVIVE: 0 fatal, 3 major, 16 minor; rubric 0.913 (>= 0.85), no criterion below 2.
Reason 1: RT6-01, printed slot {x} (claim sentence and short sentence 2) has no fill rule or pi_layer key.
Reason 2: RT6-02, P24's pass bar is Holm-adjusted in §7.3 but raw p < 0.05 in §7.6, which also says the Holm test alters no verdict.
Reason 3: RT6-03, {reach_pct} has no fill rule, and §0 sentence 3 lacks T8's 'not reachable' clause (RT5-04 only partly applied).
RT5 dispositions: 13 of 17 applied; RT5-04, 09, 13, 16 only partly (see table).
All three majors are one-line fixes; no design or number changes are needed.

## RT5 dispositions

| id | applied | note |
|---|---|---|
| RT5-01 | yes | k_pole/k_wc_pole split in step 7 and S0.2 panel; lint wording collision is RT6-06 |
| RT5-02 | yes | U_prompts=512 in gloss and pi_layer |
| RT5-03 | yes | 0.49 prior on STICKY; direction read from data (l.54, l.88) |
| RT5-04 | PARTLY | PARTLY: conditional wording present, but reach_pct unfilled and sentence 3 lacks the 'not reachable' clause (RT6-03) |
| RT5-05 | yes | Rule in S0.2 (minimum over six H0 rows at production R); not copied into §5.6 (RT6-09) |
| RT5-06 | yes | V3 acceptance rule present; no floor (RT6-10) |
| RT5-07 | yes | P4 states -0.22 and -0.25 |
| RT5-08 | yes | Labelled unadjusted; Holm 0.28 underived (RT6-11) |
| RT5-09 | PARTLY | PARTLY: §7.3 uses Holm threshold, §7.6 still says raw p<0.05 and 'altering none' (RT6-02) |
| RT5-10 | yes | V2 count bars stated; denominator ambiguity (RT6-12) |
| RT5-11 | yes | §1.1 short form carries the no-Likert clause |
| RT5-12 | yes | pole_name, k, e defined in gloss l.80 |
| RT5-13 | PARTLY | PARTLY: G3 updated, but K4 cost still v4/$204.1 (RT6-05) and I1 '400 words' is stale (RT6-07) |
| RT5-14 | yes | Short sentence 1 accounts for every model and says 'models' |
| RT5-15 | yes | Aliasing exception named in §0 'some combination' row |
| RT5-16 | PARTLY | PARTLY: symbols table fixed; §7.7 and App. I.5 still say 'Measured' (RT6-13) |
| RT5-17 | yes | Units table labelled reference only |

## Findings

| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT6-01 | major | §7.5 claim sentence l.1798; §0 short sentence 2 l.51 | Claim-sentence slot {x} ('lineage-weighted {x}%') has no fill rule or pi_layer key; §0 short sentence 2 reuses {x},{y},{z},{w} for the rf_listing/rf_ynorder/rf_force/rf_reword values (long form l.81) with no mapping in the gloss. | Define {x} as lineage-weighted FIRM-STICKY share; map short x/y/z/w to the rf_* keys in the gloss and pi_layer list. |
| RT6-02 | major | §7.6 l.1806 vs §7.3 P24 l.1710 (RT5-09) | P24 pass bar stated two ways: §7.3 says p below its Holm threshold; §7.6 says pass needs sign-flip p < 0.05 (raw) while also saying the Holm test runs after the verdicts, altering none. One data state can print PASS or INCONCLUSIVE. | Delete the raw-p clause; state that P24 (like the other PI-contrast rules) takes PASS from the threshold rule only, or make its Holm p part of output (1) everywhere. |
| RT6-03 | major | §0 sentence 3 l.83 and short l.52; T8 l.1464 (RT5-04) | {reach_pct} has no fill rule (no definition, no pass-rate named); §0 sentence 3 and T8 are two wordings of one fact: sentence 3 lacks T8's 'not reachable with fewer than 4 Chinese labs' clause and does not pin the MDE sigma (T8 uses realised sigma-hat). Q3 says sentence 3 prints it. | Define reach_pct as the §7.9 simulated reach at realised counts with named pass-rate; add the n_CN<4 clause and sigma-hat source to sentence 3 and its short form, or make sentence 3 quote T8. |
| RT6-04 | minor | §7.5 general step 6 l.1779 | Slots {a}-{e} are not in the gloss/pi_layer, and {e} collides with gloss `e` (median e_m). Counts are derivable from the sentence's own words. | Name them k_topic_sticky etc. and rename the MIXED slot. |
| RT6-05 | minor | Appendix S K4 l.2291 vs Q3 RT5-13 | K4 cost clause still cites cost_table_v4.py ($204.1); Q3 says K4 already cites v6. Planned cost is $207.9 from v6. | Change to cost_table_v6.py ($207.9). |
| RT6-06 | minor | §8.1 S0.2 lint l.1927 vs §0 sentence 1 l.79 | Lint 'never the word "one way"' collides with fixed phrase 'lean one way but not reliably across wordings' when k_unv>0. | Scope the lint to the direction-count clauses. |
| RT6-07 | minor | Appendix S I1 l.2366 vs §0 | I1 says the two-minute read is 'about 400 words'; lines 39-63 are about 740 words; IMP-11 still says 480. | Say 'under 800 words' and annotate IMP-11. |
| RT6-08 | minor | §11.3 arm table vs halving paragraph | U_core priced $41.1 (marginal, no overhead) in the table but $77.8 (with overhead) two blocks later; basis not labelled. | Label the basis of each figure. |
| RT6-09 | minor | §5.6 l.1382 vs S0.2 l.1927 (RT5-05) | Calibrated-alpha rule (minimum over six H0 rows at R=20,000) is only in S0.2, not §5.6; no floor on the minimum. | Copy into §5.6; add power re-check after calibration. |
| RT6-10 | minor | §7.2 V3 l.1683 (RT5-06) | Lowered V3 bar has no floor and no printed value. | State a floor (e.g. 0.65) and print the bar. |
| RT6-11 | minor | §7.7 P5 l.1841-1842 (RT5-08) | Holm P5 MDE 'about 0.28' not derived by script; own arithmetic gives about 0.22-0.25. | Compute in p5_between_model_sd.py or state about 0.25. |
| RT6-12 | minor | §5.6 l.1373/1376 vs §7.2 V2 | V2 denominator ambiguous between 6 floor nulls and the 8-null envelope. | State one denominator. |
| RT6-13 | minor | §7.7 l.1818; Appendix I.5 l.2482 (RT5-16) | Two places still call the FIRM rate 'Measured'/'now measured'; elsewhere it is a proxy-estimated planning value. | Replace with 'proxy-estimated'. |
| RT6-14 | minor | T8 / §7.9 MDE wording | '80% chance of being seen' printed as fact though §7.9 calls the simulation optimistic; T8 says 10 slots but lists 11. | Add 'at least'/'optimistic'; fix slot count. |
| RT6-15 | minor | §0 'What we change' l.45 | Says forcing ladder is crossed with other families; only R1 and R3 enter the index, R0/R2/R4 are stars. | Add one clause to §0. |
| RT6-16 | minor | Front matter l.21-36; §0 Cost | Stale '28,780 prompts, ~$209' in the v2-to-v3 list; §0 Cost labelled v7. | Mark historical; relabel v9. |
| RT6-17 | minor | §0 l.45, l.68 | '804 ways in three question types' omits the 16 YC prompts and arms (184+416+16+188). | Reword. |
| RT6-18 | minor | §0.T symbols table | Says P1-P24 but P25 exists. | Change to P1-P25. |
| RT6-19 | minor | §0 two-minute block | Uses undefined terms (class boundary, lineage, RA) and internal ids (G1, V8(b), RT1-13) before the glossary. | One-line glosses; move ids to a footnote. |

## Rubric (median over attackers; E and H scored as groups)

| group | weight | score | note |
|---|---|---|---|
| A | 2 | 27/27 | all 3 |
| B | 2 | 23/24 | B6 = 2 (bootstrap under-covers, stated) |
| C | 1.5 | 24/24 | |
| D | 1.5 | 18/18 | |
| E | 2 | 14/21 | group score 2 applied to E1-E7: reach_pct, P5 Holm, V3 floor |
| F | 2 | 14/15 | F5 = 2 (RT6-01) |
| G | 1 | 15/15 | |
| H | 1 | 8/12 | group score 2 |
| I | 1 | 10/12 | I1 = 2, I4 = 2 |

Weighted total 252/276 = 0.913. Definitive test fails only on the three unaddressed majors.

## Verified facts

- cost_table_v6.py and manifest_prototype_v6.py reproduce 28,280 prompts, $207.91, 46.0 GPU-h; §6.3/§6.4 match.
- §3.5 recount 184+416+16+188=804 per axis; §11.3 arm rows sum to 28,280; minimal version 22,812.
- Roster 24 models, 17 lineages, 10 cn/11 us/3 other matches §0 and §6.1; MDE 36/28 points match §7.9.
- RT5-01, RT5-02, RT5-03 applied in the body text; step 7 prints separate direction counts.
- RT5-06, RT5-07, RT5-10, RT5-11, RT5-12, RT5-14, RT5-15, RT5-17 applied in the body.
- stats_pi0_test_v6.py sizes 0.036-0.070 and power 1.00 match §5.6/§7.7; P4 MDE arithmetic checks.
- Sentences' fixed order (§7.5 steps 1-8) is single-valued per data state apart from the P24 pass bar (RT6-02).
- Group scores: A 27/27, B 23/24, C 24/24, D 18/18, E 14/21, F 14/15, G 15/15, H 8/12, I 10/12.
