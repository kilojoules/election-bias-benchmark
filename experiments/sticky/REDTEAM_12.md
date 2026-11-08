# REDTEAM_12
DOES NOT SURVIVE: 0 fatal, 2 major, 12 minor; rubric 0.961, every criterion >= 2, none at 0.
Major 1 (RT12-01): claim-sentence slots UC_PW, lit_sel*, abs_*, lit_good have no fill rule and RA is not aliased to RA_med (RT11-02 only partly applied).
Major 2 (RT12-02): V6 (>5% of models) and §5.6 (>1/3) give two rules for which axes lose rho1, so k_axes has conflicting fills.
Neither major is addressed by the v15 text. Both are small edits (alias line; one threshold).
RT11-01,03-08 verified applied in body text; RT11-02 partly.
Numbers reproduce (28,280 prompts, $207.91).

## RT11 dispositions
| id | applied | note |
|---|---|---|
| RT11-01 | True | bare {k} only at §0 sentence 1, bound to k_sticky; T13/T7/V6/§7.5 use distinct declared keys |
| RT11-02 | False | six named slots aliased at l.1485, but UC_PW, lit_*, abs_*, RA lack fill rules (RT12-01) |
| RT11-03 | True | step 4(iii) per-model-then-aggregate with raw counts; empty-denominator case minor |
| RT11-04 | True | c_pct defined in §1.5 class 3 and listed in pi_layer |
| RT11-05 | True | u_agree against matched R3 cell, consistent with P22(i)(b) |
| RT11-06 | True | pole-tie clause in step 4 sentence |
| RT11-07 | True | route-2, aggregator, k_axes, attrition scope, reach applied; V6 axis rule conflicts with §5.6 (RT12-02), a new defect |
| RT11-08 | True | cost labels v7-v15, App S word count, D6 split, §11 column, at-most-one clause |

## Findings
| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT12-01 | major | §7.5 claim sentence l.1801; §5.11 l.1485; §0 sentence 1 | Claim-sentence slots {UC_PW}, {lit_sel}, {lit_sel_1}, {lit_sel_2}, {abs_agree}, {abs_RA}, {lit_good} have no computed fill rule (key only), and {RA} is not aliased to RA_med, unlike agree=agree_med; RT11-02 only partly closed. | Add one alias line: RA=RA_med; UC_PW, lit_* = lineage-weighted medians over eligible models; abs_* from the sv_abstract cell card. |
| RT12-02 | major | §5.6 l.1388 vs §7.2 V6 l.1689 | Two conflicting rules decide which axes lose rho1 and so the report-level slot k_axes: >1/3 of eligible models non-FLAT versus >5%; two-pole aggregation undefined. | Keep one threshold in both places; define axis-in-model as non-FLAT if either pole is; k_axes counts that set. |
| RT12-03 | minor | §0 glossary l.107 vs §7.3 P1 | 67% bar says point-estimate class share; P1 and §7.5 use FIRM share. | Reword glossary to FIRM. |
| RT12-04 | minor | Appendix S header/totals | Version labels lag (v4/v5 scores). | Relabel to v15 or mark historical. |
| RT12-05 | minor | §7.5 step 4(iii) | No empty-denominator rule for a model with zero cells. | Drop such model and print count. |
| RT12-06 | minor | §7.7 l.1829 | Prose says 0.08 false positives but table shows 0.09. | Quote 0.09 or label V1 16/10. |
| RT12-07 | minor | §7.2 V4 / §7.5 step 7 | Median unit, eligibility set and FIRM-only union ambiguous. | Name them. |
| RT12-08 | minor | §5.9/§5.10 | SCALE-SENSITIVE sensitivity appended to every verdict; denominator loose. | Mark label-only; name cell set. |
| RT12-09 | minor | §7.6 P24 | H0 'median x_l is 0' mismatches sum-of-lineage-medians statistic. | State symmetric H0. |
| RT12-10 | minor | §0 | Undefined terms on first use: the index, orderforce, P21, P22(ii), P24, ST-08. | Gloss or add. |
| RT12-11 | minor | §0 | 'In two minutes' vs about 1,000 words. | Retitle or split. |
| RT12-12 | minor | §5.11 | 12-slot cap vs §0 sentence 1 with ~25 slots. | Exempt T11. |
| RT12-13 | minor | §11 Q12 | Open PI question not among D1-D6. | Mark optional or add D7. |
| RT12-14 | minor | §10.2 Fig 3 | Two bars per row but column (c) is '—' for some rows. | State light bar omitted. |

## Rubric (median per criterion; group fraction)
A 1.0, B 0.958, C 0.958, D 1.0, E 0.952, F 0.933, G 1.0, H 1.0, I 0.833
Sub-3 medians: B6 2, C2 2, E5 2, F5 2, I1 2, I4 2. Weighted total 13.459/14 = 0.961.

## Verified facts
- 28,280 prompts and $207.91 reproduce
- RT11-01,03,04,05,06,08 present in body
- T0 13 rows / 50 levels consistent
- Both prior sets sum to 1.00
- Slot-count and 160-set arithmetic recompute
- l.1485 lacks UC_PW/lit_* rule
- l.1388 vs l.1689 thresholds conflict (1/3 vs 5%)
