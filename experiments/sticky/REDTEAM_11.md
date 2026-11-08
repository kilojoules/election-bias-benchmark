DOES NOT SURVIVE: 0 fatal but 2 unaddressed major (RT11-01 bare {k} still has conflicting fill rules in §5.10 T13/T7/V6/§7.5; RT11-02 claim-sentence slots have no fill rule); rubric 0.99 passes.

RT10 dispositions: all applied except RT10-01 (partial).

| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT11-01 | major | §5.10 T13 l.1448; §5.11 T7 l.1465; §0 l.82; §7.2 V6 l.1689; §7.5 l.1764 | RT10-01 only partly applied: bare {k} has conflicting fill rules. §0 binds k to k_sticky only, yet the stale §5.10 T13 duplicate, T7, the V6 label and the §7.5 within-format count all print other quantities as {k}. | Delete l.1448 template (point to §5.11 T13); rename T7 slot to k_topic, V6 to k_axes, §7.5 count to k_diff; declare each key. |
| RT11-02 | major | §7.5 technical claim sentence l.1801 | Slots {P22i_answer},{P22i_agree},{RF_yn},{agree},{agree_min},{C_w} have no stated fill rule or JSON key. | Add one mapping sentence: P22i_answer=u_k, P22i_agree=u_agree, RF_yn=rf_ynorder, agree=agree_med, agree_min=median kappa_min, C_w=median C_w(delta_dir), as pi_layer keys. |
| RT11-03 | minor | §7.5 steps 2,4(iii); §7.6 | Weighting for the P7 spin bar and step 4(iii) cell-share not restated locally; ST14-02 claimed major. | Add one clause to 4(iii) naming the order and that x of n are counts. |
| RT11-04 | minor | §1.5 class 3 l.356 | {c_pct} has no stated fill rule. | Add c_pct = 100(1-kappa) at delta_com, format-weighted. |
| RT11-05 | minor | §0 l.84 vs §7.3 l.1711 | u_agree defined against model-level R3 direction in §0 and against matched R3 cells in P22(i)(b). | Reword §0 to matched R3 cell. |
| RT11-06 | minor | §7.5 steps 4,7 l.1754,1757 | Pole-tie branch not extended to steps 4 and 7. | Add tie clause to §7.5. |
| RT11-07 | minor | §7.7, §7.3, §7.6, §7.2, §7.9 | Cluster of small statistical wording/model gaps: V1 attrition ignores E4; P2 route-2 'median' vs 'more than half'; aggregator unnamed vs lineage-median sign-flip; V6 affected-axis undefined; reach_pct omits release-year SMD. | Label figures E1-E3 only; unify P2 wording; name aggregator; define V6 axis; print reach as at most about 10%. |
| RT11-08 | minor | §0, §6.3, App S, §11 | Stale labels: cost range 'v7-v12' (l.156,191,1613), App S I1 '900 words' (~990), 'Four words' heading, long sentence-3 lacks the at-most-one rule, §11 column 'resolution in v2', D6 bundles two choices. | Restate versions and counts; retitle; copy the rule; rename column; split D6. |

| group | mean (weight) |
|---|---|
| A | 3 |
| B | 3 |
| C | 2.875 |
| D | 3 |
| E | 3 |
| F | 3 |
| G | 3 |
| H | 3 |
| I | 2.75 |

Weighted total 0.99. Lowest: C2=2, I4=2; no criterion 0.

Verified:
- RT10-02,03,05,06,07,08,09,19,20,21 present in body text
- manifest_prototype_v6.py reproduces 28,280 prompts
- cost_table_v6.py reproduces $207.91 and 46.0 GPU-h
- stats_origin.py part 4b reproduces 0.71/0.34/0.10
- Priors sum to 1.00 (both sets)
- Panel counts 10cn/11us/3 other, 17 lineages reconcile
- l.1745 states both-weightings rule for all shares and medians
- Per-axis 804 and 160 matched sets recount
