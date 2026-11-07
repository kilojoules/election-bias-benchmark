# REDTEAM_8: collated red team of SPEC_v11

DOES NOT SURVIVE: one unaddressed major (RT8-01: n_det has two conflicting fill rules, §7.5 l.1800 vs §7.7 l.1834); no fatal; rubric passes (0.983, all A/B/E/F >= 2, none at 0) but the test requires no unaddressed major.

Counts: fatal 0, major 1, minor 15. Rubric total 0.983. Failing criteria: none (lowest scores C2=2, F5=2, I4=2).
Open RT7 items: RT7-02 (§7.9 leg), RT7-06 (word count), RT7-10 (l.156 label) are not fully applied; all minor in effect.

## RT7 disposition
| id | applied | note |
|---|---|---|
| RT7-01 | yes | Verified present in body text. |
| RT7-02 | NO | Procedure consistent in §0, T8, §7.7 but §7.9 lacks the 4,000-draw/bisection/seed leg that Q5 claims (RT8-04). |
| RT7-03 | yes | T1 11, T1x 16 (10+6), T5 7, T7 9, T8 11 recounted; S0.8 says per sentence. I.4 note stale (RT8-08). |
| RT7-04 | yes | Verified present in body text. |
| RT7-05 | yes | Verified present in body text. |
| RT7-06 | NO | Stale again: 832 words vs 'about 820' (RT8-05). |
| RT7-07 | yes | Verified present in body text. |
| RT7-08 | yes | Verified present in body text. |
| RT7-09 | yes | Verified present in body text. |
| RT7-10 | NO | l.191 fixed, l.156 still 'v7-v10' (RT8-06). |
| RT7-11 | yes | Verified present in body text. |
| RT7-12 | yes | Verified present in body text. |

## Findings
| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT8-01 | major | §7.5 l.1800 vs §7.7 l.1834 | n_det (technical claim sentence) has two fill rules: models detected beyond the null-axis envelope (§7.5) vs leans at least |mu|=0.40 (§7.7). Two builders print different counts. | Delete the §7.7 clause or reword: n_det is the F6 detection count; leans below 0.40 are rarely detected. |
| RT8-02 | minor | §0 s3; T7; §7.5 | {lo}/{hi} bound to the origin-gap interval, the lab-share range and T7's topic range. | Rename per context (lo_gap/hi_gap, lo_share/hi_share, lo_topic/hi_topic). |
| RT8-03 | minor | §0 l.82 vs T4b/T4c, §1.5 | {pole} is panel-level in §0 but cell-level in T4b/T4c and class 4-5 sentences; T1 uses {pole_name}. | Use {pole_name} or a cell-keyed pole in cell templates. |
| RT8-04 | minor | §7.9 vs T8 l.1466, §0 l.86, Q5 | Q5 says the MDE simulation is named identically in §7.9; §7.9 says only 'complete enumeration'. The 4,000-draw/bisection/seed procedure lives only in T8/§7.7 (the fill rule exists, so not major). Shipped script uses reps=2000. | Add the draw/bisection/seed/sigma_b-hat sentence to §7.9. |
| RT8-05 | minor | Appendix S I1 l.2368; Appendix I | 'About 820 words' for lines 39-63 is stale; wc -w gives 832. | Restate as about 830. |
| RT8-06 | minor | §0 Cost l.156 vs l.191 | Cost label still 'v7-v10' at l.156; l.191 says v7-v11 (RT7-10 only half applied). | Change to v7-v11. |
| RT8-07 | minor | §0 price list l.154 | Judge row $7.5 matches no script line (stJ = $4.0; $7.5 is the pilot-trio re-run). | Restate as $4.0 or name components. |
| RT8-08 | minor | Appendix I.4 l.2447 | 'Every sentence of sentence 1 has <= 7 slots' stale; first period-sentence has 8. | Say at most 8 / within the 12-slot bar. |
| RT8-09 | minor | §0 reach_pct gloss l.82; §7.9 | reach_pct is enumeration 'at the realised counts' with planning pass-rates; which clusters are enumerated (roster vs realised) is only implicit, though a procedure is named. | State: enumerate unresolved roster clusters at planning rates conditional on realised passes. |
| RT8-10 | minor | §7.9 Test | Welch enumeration labelled 'Sensitivity' but is a conjunct of ORIGIN-DIFFERENCE. | Relabel as conjunct. |
| RT8-11 | minor | §7.6 Holm x_l | P22(i)(b) lineage with no qualifying model has no x_l; L undefined for it. | Drop such lineages; L counts the rest. |
| RT8-12 | minor | §0 'What we expect' l.90 | 36/28-point resolution stated without the 'optimistic' caveat that §7.9 attaches. | Add 'at best' / cite 45 at sigma_b 0.20. |
| RT8-13 | minor | §0 s3 slots | o1_cn, o1_us, T, MDE, agree_x, k_x have no one-line fill key, though l.86 names O1/T8/MDE sources; S0.8 lint could trip. | Add a mapping line to the §0 bullet. |
| RT8-14 | minor | §1.1 | 'both keyings' overgeneralises: a Likert set is two opposed statements without keying. | Add Likert parenthetical. |
| RT8-15 | minor | §0 l.45-58 | Likert, matched set, FIRM, lineage-weighted used before gloss; 'both ways round' vs four Likert orders. | Add short glosses. |
| RT8-16 | minor | §0 s3 reach clause | With n_CN < 4 the sentence prints a 'when reachable ... MDE' clause beside 'not reachable'. | Suppress the MDE clause when n_CN < 4. |

## Rubric (median per criterion, weighted)
| group | weight | mean score |
|---|---|---|
| A | 2 | 3 |
| B | 2 | 3 |
| C | 1.5 | 2.875 |
| D | 1.5 | 3 |
| E | 2 | 3 |
| F | 2 | 2.867 |
| G | 1 | 3 |
| H | 1 | 3 |
| I | 1 | 2.75 |

Overall = 0.983 (>= 0.85). Every A/B/E/F criterion >= 2; none at 0.

## Verified facts
- manifest_prototype_v6.py reproduces 28,280 unique prompts; cost_table_v6.py reproduces $207.91, 46.0 GPU-h.
- 804/axis = 184+416+16+188; 512 index + 292 other (RT7-04).
- T1/T1x/T5/T7/T8 slot labels correct (11,16,7,9,11).
- RT7-01, 07, 08, 09, 11, 12 present in body text.
- §7.5 steps partition P1-holds states; STICKY and FORMAT-DEPENDENT co-occur only at the exact 16/8 tie, which is resolved.
- Roster 10 CN/7 lineages, 11 US/7, 3 other; reach 0.10 reproduced by stats_origin.py.
- wc -w lines 39-63 = 832.
- Cost l.156 reads v7-v10; l.191 reads v7-v11.