SURVIVES: no fatal and no major finding from any of four attackers; all findings are minor.
Every A/B/E/F/C/D/G/H/I criterion scored >= 2 (median); none at 0. Lowest: B6 2, C2 2, I4 2.
Weighted total about 0.96 (all-3 criteria dominate; three criteria at 2), above the 0.85 bar. Total is an estimate from median scores, not recomputed with RUBRIC.md weights.
RT12-01..13 verified applied in the body; RT12-14 applied to figure 2 only (figure 3 residual, minor).
Residuals are wording, stale-label and cross-reference items (RT13-01..10), none changing a verdict.

## RT12 dispositions
All applied except RT12-14 (partial: figure 3 lacks the omission clause).

## Findings
- RT13-01 [minor] §7.2 V6 / §5.6 l.1388: V6 label 'ρ1 removed on {k_axes} axes' keyed to V6 failure while ρ1 drop keyed to the per-axis 1/3 rule; mismatch cases unlabelled (F-04, ST16-01) | fix: Print label iff k_axes>=1, independent of V6; print FLAT share when V6 fails
- RT13-02 [minor] §5.11 / l.82: {L} used in claim sentence and §0 sentence 1; defined only in §5.8 l.1431 aside (F-02). Defined in running text beside Wilson interval, so minor | fix: Add L to l.82 bullet and pi_layer list
- RT13-03 [minor] §1.5 l.365: Explanatory sentence presents retired pooled rule as current (F-01) | fix: Reword to say v16 gives FRAGILE
- RT13-04 [minor] §10.2 figure 3 l.2080: Figure 3 still says 'Two bars per row' with no omitted-mark clause (RT12-14 residual; F1, FL-05) | fix: Copy figure-2 omission note
- RT13-05 [minor] §0 l.58: Heading 'Nine terms' glosses more than nine (FL-01) | fix: Rename 'Terms used above'
- RT13-06 [minor] §7.7 l.1831: 'Rows at ICC 0 differ by at most 0.03' but one cell differs 0.04 (ST16-03) | fix: Write 0.04
- RT13-07 [minor] §5.8 l.1434: π0 'model-stratified test of §5.6' stale; §5.6 is lineage permutation (ST16-04) | fix: Say lineage-permutation test
- RT13-08 [minor] §5.6/§5.8: Denominators of V6 rule ambiguous (E1-E3 vs E1-E4; axis set); null-cell envelope in bootstrap unstated; pi0 uncalibrated drops condition iv; P5 Holm MDE 0.25 vs ~0.30 (ST16-02/05/06/07) | fix: State denominators; fix MDE to ~0.30
- RT13-09 [minor] §5.3 l.1339 vs l.1355: T0 header lacks (b) dP column (F-03); slot name {strength} vs {strength_pct} (F-06); §7.5 step 2 omits PROFILE UNRELIABLE band in condition line (F-05) | fix: Add column/rename slot/state both bands
- RT13-10 [minor] front/§0/§5.11/§11.2/§0 price list: Stale change-log numbers before §0; §5.11 lacks T11 exemption; ranking unit models vs labs; §11.2 '14,300' vs 14,140; R0/R1 price-list wording; §0 sentences long (FL-02..07, F2) | fix: Apply wording fixes

## Rubric
Medians: all 3 except B6=2, C2=2, I4=2. Total ~0.96.

## Verified
- manifest_prototype_v6 28,280 prompts; U_core 37x512=18,944
- cost_table_v6 $207.91, 46.0 GPU-h
- §3.5 per-model sum 28,280
- §0 counts (24 models, 17 labs, 804/axis) agree with body
- §7.7 prior vectors sum to 1.00
- Wilson n=L=17 coverage 0.951
- Holm family has 7 rules
- RT12-01..13 applied in body text
