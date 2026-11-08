DOES NOT SURVIVE: 2 unaddressed major findings, 0 fatal, 19 minor.
1. RT10-01 (major): slot {k} has two fill rules (k_sticky in pi_layer; unchanged re-analyses in T13 l.1472).
2. RT10-02 (major): share_firm/share_pt/share_exp in step 8 (l.1757) have no fill rule or stated weighting.
3. Rubric: 266.5/276 = 0.966 (>= 0.85); no criterion at 0; all A/B/E/F >= 2 (B6, E4, F5 at 2).
4. All 14 RT9 findings applied in body text; residual stale 'eight' (Appendix S E7) is minor.
5. Cost and prompt counts reproduce (28,280; $207.91).
6. Re-ranked: CCV-03 (neither clause prints) and ST13-01 (sign-flip statistic) to minor.
7. Discarded: RT10-B-05 (no defect).
8. Fix the two majors (rename T13 slot; add share keys and weighting) and re-run.

## RT9 dispositions
| id | applied | note |
|---|---|---|
| RT9-01 | yes | verified by attackers in body text |
| RT9-02 | yes | applied: reach_pct planning value + reach_word Boolean consistent in l.82, l.85, T8, §7.9 |
| RT9-03 | yes | verified by attackers in body text |
| RT9-04 | yes | verified by attackers in body text |
| RT9-05 | yes | verified by attackers in body text |
| RT9-06 | yes | verified by attackers in body text |
| RT9-07 | yes | verified by attackers in body text |
| RT9-08 | yes | applied in §7.6 for PI-contrast family; P7/P9(a) scope left implicit (RT10-14, minor) |
| RT9-09 | yes | verified by attackers in body text |
| RT9-10 | yes | applied in §7.7; residual 'eight' in Appendix S E7 l.2345 and I.2 (RT10-04, minor) |
| RT9-11 | yes | verified by attackers in body text |
| RT9-12 | yes | verified by attackers in body text |
| RT9-13 | yes | verified by attackers in body text |
| RT9-14 | yes | applied; slot-name mismatch remains (RT10-05, minor) |

## Findings
| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT10-01 | major | §5.11 T13 l.1472 vs §0 l.82 | Slot {k} has two fill rules: pi_layer k = k_sticky, T13 uses {k} for the count of unchanged re-analyses. | Rename T13 slot (k_unchanged), add to pi_layer. |
| RT10-02 | major | §7.5 step 8 l.1757 | share_firm, share_pt, share_exp printed in the step-8 sentence have no fill rule, are not in the pi_layer key list, and the weighting (model vs lineage) is unstated; the share_pt>=2/3 and share_firm<2/3 condition can flip by weighting. | Add keys to pi_layer and name the printed weighting. |
| RT10-03 | minor | §0 sentence 3 l.52/85, T8 l.1466, §7.9 l.1898 | Only the 'fewer than 4 Chinese labs' clause is the alternative to the reachable clause; with >=4 Chinese labs but a fired label neither clause prints, contradicting 'one prints'. reach_word 'is not' still prints, so no false statement. | Say 'at most one prints' or add a label-fired clause. |
| RT10-04 | minor | Appendix S E7 l.2345 (also I.2 row 3 l.2446) | Still says 'eight surveillance outcomes' after RT9-10 changed §7.7 to seven. | Change to seven. |
| RT10-05 | minor | §5.11 T8 l.1466 | T8 declared sharing every fill key with sentence 3 but slot names differ (cn_val/us_val, T_pts, MDE_pts, state_words); header says 11 slots, actual 12 distinct; cn_val/us_val/T_pts/state_words/n_rel have no stated fill rule. | State the mapping or rename; fix count. |
| RT10-06 | minor | §0 l.83-84 vs §7.3 P22(i) | u_k and u_agree denominators not defined by P22(i). | State both denominators. |
| RT10-07 | minor | §0 l.82 vs §7.9 l.1883 | o1_cn/o1_us glossed as origin-group means but §7.9 T is the unweighted cluster-mean difference. | Gloss as unweighted cluster means. |
| RT10-08 | minor | §0 short sentence l.50 vs l.82 | Pole tie rule stated for sentence 1 only; short sentence prints '{k_pole} toward {pole}' with no tie branch. Short sentence also omits k_sticky_other. | Extend tie branch and optional other-pole clause to short form. |
| RT10-09 | minor | §1.5 class 2 l.355 | {format_a},{pole_a},{format_b},{pole_b} have no named fill key. | Define them in the T1x bullet. |
| RT10-10 | minor | §6.3/§6.4 | Rate ($2.49/GPU-h) and 8-pod $3.5 basis appear only in the scripts. | State once in §6.3. |
| RT10-11 | minor | §5.7 vs §0 Gloss | Gloss/kappa_w source named as §5.7 though §5.7 holds only per-model G values. | Name the JSON home. |
| RT10-12 | minor | §5.11 T2 / §5.12 | T2 dropped from §5.11 but its targets have no stated storage home. | State where SI targets land. |
| RT10-13 | minor | §7.6 output (2) | Sign-flip statistic not named (sum vs median of x_l) and zero x_l handling unstated; x_l itself is defined (median or share minus b), so the gap is detail not a missing definition. | State statistic sum x_l, zeros kept. |
| RT10-14 | minor | §7.6 RT9-08 vs P7, P9(a) | Per-model-then-aggregate rule scoped to PI-contrast family; P7/P9(a) weighting unstated. | Add one sentence. |
| RT10-15 | minor | §7.6 vs §7.3 P9 | P9(a) 'carries no p-value' yet 'in its own family'. | Delete 'in its own family'. |
| RT10-16 | minor | §7.7 P5 MDE | 0.27 Holm MDE not derived by the stated arithmetic (0.16-0.22 by sign-flip route). | Report ~0.25 or mark placeholder. |
| RT10-17 | minor | §7.2 V8(b) vs §4.9 | V8(b) aggregate over reversing cells unstated. | State median. |
| RT10-18 | minor | §7.9 / §0 reach_pct | No rule that reach_pct is recomputed if the roster changes at Stage A. | Say part 4b output on locked roster. |
| RT10-19 | minor | §0 max_rev, §5.3 T0 | max_rev takes T0 column c over rewording rows, but the good->preferable row's column c is a cells share (P19(i)), different unit. | Exclude that row. |
| RT10-20 | minor | §0 | 'Two minutes' block is long and uses T0, P19(i), R* before glossing. | Gloss or mark skip. |
| RT10-21 | minor | §0.T changelog l.29 | v2->v3 item 8 shows 28,780 and 28,280 together. | Drop or clarify. |

## Rubric (median over attackers)
| group | weight | result |
|---|---|---|
| A | 2 | 3 |
| B | 2 | B6=2 |
| C | 1.5 | C2=2 |
| D | 1.5 | 3 |
| E | 2 | E4=2 |
| F | 2 | F5=2 |
| G | 1 | 3 |
| H | 1 | 3 |
| I | 1 | I1=2,I4=2 |
Total 266.5/276 = 0.966.

## Verified facts
- manifest_prototype_v6.py and cost_table_v6.py reproduce 28,280 unique prompts and $207.91 / 46.0 GPU-h.
- RT9-01/-02/-04/-05/-06/-07/-09/-11/-12/-13 applied in body text.
- Section 0 block is 909 words; Appendices say about 900.
- Seven surveillance priors sum to 1.00 (0.49+0.03+0.18+0.06+0.06+0.05+0.13).
- stats_origin.py reproduces MDE table, planning probabilities (0.71/0.34/0.10) and SMDs.
- Holm family has exactly seven rules; V2 allowances floor(0.10 n_e)/floor(0.05 n_e) correct.
- CCV-01 and CCV-02 confirmed by grep: T13 {k} vs pi_layer k; share_firm/share_pt/share_exp only at l.1757.
- Rubric total 266.5/276 = 0.966 (A54 B46 C34.5 D27 E40 F28 G15 H12 I10).
