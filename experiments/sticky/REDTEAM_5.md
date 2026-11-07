# REDTEAM_5 (collated round-3 red team of SPEC_v8)

DOES NOT SURVIVE: 4 major findings (RT5-01 step-7 k_pole counts a different set than its denominator and no split-pole guard; RT5-02 {U_prompts} unfilled slot; RT5-03 '0.49 toward limiting' direction prior unsupported; RT5-04 80%-chance MDE claim unsupported for the full origin rule) remain unaddressed; rubric 0.947, all A/B/E/F >=2, none at 0, no fatal.

## RT4 disposition check
| id | applied | note |
|---|---|---|
| RT4-01 | PARTLY | step 7 lacks shared-pole guard; split-pole panel absent (RT5-01) |
| RT4-02 | PARTLY | no-Likert clause missing in §1.1 short form vs Appendix S (RT5-11) |
| RT4-03 | yes | §2.2/§2.8 point to §5.6; leave-one-out null C rate |
| RT4-04 | yes | V2 on models; count cliff noted (RT5-10) |
| RT4-05 | yes | FIRM-STICKY in V3/E4, generator at S0.2; V3 bar missing (RT5-06) |
| RT4-06 | PARTLY | body fixed and script-verified; Appendix S residues (RT5-13) |
| RT4-07 | yes | surface-null row is a memo line, matches §11.3 |
| RT4-08 | yes | k_qt, k_wc, max_rev restriction present |
| RT4-09 | PARTLY | band rule present; calibrated-alpha row selection missing (RT5-05) |
| RT4-10 | yes | one INSTRUMENT-LIMITED string, precedence stated; 80% wording flagged (RT5-04) |
| RT4-11 | PARTLY | P4 prior -0.22, P5 unadjusted MDE, P24 raw vs Holm (RT5-07/08/09) |
| RT4-12 | yes | T12 and S0.6 applied |
| RT4-13 | PARTLY | 'measured' remains (RT5-16) |
| RT4-14 | yes | 'balanced fractions' wording applied; aliasing exception unstated (RT5-15, minor) |
| RT4-15 | yes | eight nonsense topics used throughout |
| RT4-16 | yes | roster line and Political-Compass line present |

## Findings
| id | sev | section | problem | fix |
|---|---|---|---|---|
| RT5-01 | major | §7.5 step 7 vs §0 gloss l.80; Q2 RT4-01 | Step 7 prints '{k_pole} of the {k_sticky} + {k_wc} toward {pole}' but k_pole counts FIRM-STICKY only; WEAK-CONSISTENT direction has no slot or guard, so 'lean one way' can print against split numbers. No split-pole panel at S0.2/S0.8. | Print k_pole and k_wc direction counts separately or define k_pole_union and guard 'lean one way' on a shared pole; add split-pole synthetic panel to S0.2/S0.8. |
| RT5-02 | major | §7.5 claim sentence l.1798; §0 gloss; §5.11 | {U_prompts} is a printed slot with no fill rule; 512 and 804 are both 'questions per policy pair'. | Define U_prompts (512) in the §0 gloss and the §5.11 pi_layer list. |
| RT5-03 | major | §0 'What we expect' l.54, l.88 | 'Sticky toward limiting surveillance (prior 0.49)' presents a direction prior that does not exist; 0.49 is the prior for STICKY, pole is data-derived. | Write 'sticky (prior 0.49); direction not pre-specified', or add a sourced pole prior to §7.7/P1. |
| RT5-04 | major | §0 sentence 3 l.52/l.83, T8 l.1464, §7.9 INSTRUMENT-LIMITED l.1896 | '80% chance of showing a gap of {MDE}' is printed as an operating characteristic of the full rule, but the MDE covers only the cluster-mean conjuncts; the ORIGIN-INSTRUMENT-LIMITED string repeats it in a state the spec says is reachable about 1 run in 10 (labels and 4-CN minimum excluded). | Print MDE as conditional on the rule's conjuncts or print reach beside it; print 'not reachable' when n_CN<4; drop the duplicate sentence. |
| RT5-05 | minor | §8.1 S0.2 pi0 row; §5.6 l.1382 | Calibrated-alpha has no row-selection rule when several of 6 H0 rows exceed the band; S0.2 R=2,000 vs production R=20,000 not reconciled. | Fix alpha as the minimum calibrated level across rows, rerun at production R. |
| RT5-06 | minor | §7.2 V3; §8.1 S0.2 | V3 pass probability is only printed with no acceptance bar; a flawless instrument can fail V3 (0.53 at r=0.80). | Add S0.2 rule: pass probability at f=0.85 >= 0.90 else lower the V3 bar. |
| RT5-07 | minor | §7.3 P4 prior vs §7.7 P4(a) | P4 prior cell still says beta <= about -0.22; Holm-adjusted figure is -0.25. RT4-11 partly applied. | Change cell to -0.25 or state both. |
| RT5-08 | minor | §7.7 P5 | P5 MDE of about 0.25 restated only unadjusted; bar is Holm-adjusted. | Restate at 0.017 or label unadjusted lower bound. |
| RT5-09 | minor | §7.3 P24 vs §7.6 | P24 pass bar is raw sign-flip p<0.05 in §7.3 but Holm over seven in §7.6. | Remove raw p or state the raw PASS is deliberately weaker. |
| RT5-10 | minor | §5.6 / §7.2 V2 | V2 percentage bars have a cliff below 20 eligible models (5% of 19 is 0.95) and one sentence is garbled. | State bars as counts per eligible n; fix sentence. |
| RT5-11 | minor | §1.1 Short form l.240 vs Appendix S A1 l.2298 | Short form lacks the no-Likert clause that Appendix S quotes; RT4-02 residue. | Add the clause to §1.1 short form. |
| RT5-12 | minor | §5.11 T1/T1x/T3/T10; claim sentence | {pole_name}, {e}, {k} have no fill rule. | Add to §0/§5.11 fill rules (k = k_sticky; e = median e_m). |
| RT5-13 | minor | Appendix S l.2291, 2355, 2366 | Stale citations: G3 'stP 5.1 h' (script 5.19, §6.3 5.2), I1 '480 words' (now 381), K4 cites cost_table_v4 $204.1. RT4-06 residue. | Update the three citations. |
| RT5-14 | minor | §0 short sentence 1/3 l.50, l.52 | Short sentence 1 omits k_unv/k_na/k_edge so counts do not sum to n; sentence 3 says 'labs' while counting models. | Add 'the rest are unreliable, unmeasured or on a boundary'; say 'models'. |
| RT5-15 | minor | §0 table row 'some combination' l.70 | 'Every pair of changes is balanced' omits the yes/no stem x predicate aliasing of §3.3/§3.6. | Add the exception. |
| RT5-16 | minor | Symbols table l.213; Appendix I l.2406 | f still called 'measured' though it is a planning value (RT4-13 residue). | Say 'planning value, proxy-estimated'. |
| RT5-17 | minor | §0 layout; Units table | Greek-letter Units table sits in a layer described as having none. | Label the Units table reference-only. |

## Rubric
Medians over scorers: A 3.0, B 3.0, C 3.0, D 3.0, E 2.71 (E4=2, E5=2), F 2.8 (F5=2), G 3.0, H 2.75 (H4=2), I1=2. Weighted total 0.947 (>=0.85). Test: no fatal; every A/B/E/F >=2; none 0; but 4 unaddressed majors, so fails.

## Verified facts
- cost_table_v6.py and manifest_prototype_v6.py reproduce $207.91, 46.0 GPU-h, 28,280 prompts, minimal 22,812/$86.2.
- §11.3 rows sum to 28,280; §0 price list matches.
- stats_pi0_test_v6 sizes 0.036-0.070 and stats_detect_power_v6 values match §5.6 and S0.2.
- RT4-08, RT4-15, RT4-16, RT4-03, RT4-07, RT4-12 applied in body text.
- General priors sum to 1.00; ORIGIN-DIFFERENCE precedence stated consistently.
- §7.5 steps 4-6 partition the P1 inputs; no two-verdict collision found beyond RT5-01.
- Roster 24 models/17 lineages (10 cn, 11 us, 3 other) matches §6.1.
- Collator confirmed by grep: U_prompts occurs once (l.1798); 'toward limiting' only at l.54/l.88; step 7 at l.1754.