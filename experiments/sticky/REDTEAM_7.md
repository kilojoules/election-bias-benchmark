DOES NOT SURVIVE: no fatal, but 2 major findings are unaddressed in the text (Holm m undefined when P22(i) is untestable; MDE/reach_pct have conflicting fill rules in §0, T8 and §7.9), plus 4 RT6 claims not fully applied.

Rubric total 0.960 (>= 0.85); no criterion below 2 (lowest: B6, C2, E4, A9 and I at 2 or 2.5); no criterion at 0. Test fails only on the unaddressed majors.
Counts: fatal 0, major 2, minor 10.

## RT6 dispositions
|id|applied|note|
|-|-|-|
|RT6-01|yes|claim sentence slots defined l.82/84|
|RT6-02|yes|P24 Holm pass in §7.3 and §7.6; wording residual RT7-07|
|RT6-03|NO|reach_pct defined, not-reachable clause present, but fill rule conflicts and short form lacks sigma source (RT7-02)|
|RT6-04|yes|k_topic_* defined and used step 6|
|RT6-05|yes|K4 cites cost_table_v6|
|RT6-06|yes|S0.2 lint exempts fixed phrase|
|RT6-07|NO|word count claim false, 823 words (RT7-06)|
|RT6-08|yes|$41.1 marginal vs $77.8 labelled|
|RT6-09|yes|calibrated alpha in §5.6; fallback missing (RT7-08)|
|RT6-10|yes|V3 floor 65% printed|
|RT6-11|yes|P5 Holm value deferred to S0.6; RT7-12|
|RT6-12|yes|V2 floor-null denominator stated|
|RT6-13|NO|measured f survives at l.2468 (RT7-11)|
|RT6-14|yes|T8 11 slots; T1/T1x/T5/T7 labels still off (RT7-03)|
|RT6-15|yes|rungs clause present|
|RT6-16|yes|§0 v7-v10; residual l.191 (RT7-10)|
|RT6-17|NO|804 still double-counted (RT7-04)|
|RT6-18|yes|P1-P25 in symbols table|
|RT6-19|yes|glosses added; word count grew|

## Findings
|id|section|sev|problem|fix|
|-|-|-|-|-|
|RT7-01|§7.6 l.1808; §7.3 P22(i) l.1710|major|Holm is 'over the seven p-values' but P22(i)(b) is untestable with <7 eligible models (P(pass)=0.55 says this is likely) and then prints no p; no rule reduces m. P24's PASS depends on the Holm threshold, so its word depends on an undefined denominator.|State Holm runs over the m rules that yield a p; untestable rules print none; print m beside P24.|
|RT7-02|§0 l.82, l.85-86; T8 l.1466; §7.9 l.1900, l.1846|major|MDE and reach_pct have conflicting fill rules. §0 gloss and l.1846 say exact enumeration; T8 and the reach_pct gloss say a 4,000-draw simulation at pass-rate 0.85; §7.9 has only enumeration with 0.90/0.206 and no 0.85 run or realised-count simulation. Two builders print different numbers; 'about 1 in 10' is unsupported at 0.85. Short sentence 3 also lacks the sigma-hat source.|Put the realised-count procedure and its pass-rate in §7.9, or change the gloss and T8 to enumeration; state which rate governs reach_pct.|
|RT7-03|§5.11 T1/T1x/T5/T7 labels; S0.8 l.1935|minor|Slot-count labels wrong (T1 10 vs 11, T1x 14 vs 16, T5 6 vs 7, T7 8 vs 9). Limit is per sentence (l.1455), and T1x's sentences hold 10 and 6, so the lint passes; only the labels are stale (RT6-14 class).|Correct the labels; say 'per sentence' in S0.8.|
|RT7-04|§0 l.45 vs §3.5|minor|'804 ways ... plus a yes/no comparative form and star arms' double-counts: 804 = 184+416+16+188 already contains YC and star arms (residual of RT6-17).|Say 804 = 512 index questions + 292 comparative, ladder and star-arm questions.|
|RT7-05|§0 l.82 vs §7.1 l.1666|minor|reach_pct says three labels not fired and >=4 Chinese clusters; origin_reachable requires n_CN>=4, n_US>=6 and two labels not fired.|Align the gloss with §7.1.|
|RT7-06|Appendix S I1 l.2368, I l.2433|minor|'Under 800 words, about 740' is stale: lines 39-63 count 823 words (RT6-07 not holding).|Restate as about 820 or trim.|
|RT7-07|§7.6 l.1808|minor|'Never mix' / 'altering none' contradicts the P24-only exception in the same sentence.|Reword: altering none except P24.|
|RT7-08|§5.6 l.1384|minor|Calibrated-alpha rule (floor 0.01, power >= 0.80) has no stated outcome when the floor binds or power fails.|Drop condition (iv) with a label, or block lock.|
|RT7-09|Appendix F FD-06 l.2260|minor|Seed-OSS top-up price $9.52 is a v3 figure; v10 panel price is $9.39.|Mark historical or update.|
|RT7-10|§0.T item 10 l.191|minor|$207.9 still labelled '(v7,' where §0 Cost says 'v7-v10' (RT6-16 residual).|Change to v7-v10.|
|RT7-11|Appendix I.4 l.2468|minor|'ST-01 measured f' survives; f is proxy-estimated (RT6-13 residual).|Replace with proxy-estimated.|
|RT7-12|§7.7 P5 l.1844|minor|Holm-threshold MDE 'about 0.25' described beside an unadjusted 'lower bound' of the same size; both cannot hold.|Give both numbers or drop 'lower bound'.|

## Rubric (median over scorers; weighted)
|group|mean|weight|
|-|-|-|
|A|2.944|2|
|B|2.917|2|
|C|2.917|1.5|
|D|3.000|1.5|
|E|2.857|2|
|F|3.000|2|
|G|3.000|1|
|H|3.000|1|
|I|2.000|1|

Notes: A9 2.5 (median of 3,2), B6 2, C2 2, E4 2 (Holm m), I 2 (word count, 804 wording).

## Verified facts
- manifest_prototype_v6.py reproduces 28,280 unique prompts; cost_table_v6.py reproduces $207.91, 46.0 GPU-h.
- Every {slot} in §0, §5.11, §7.5 has a fill rule, except the conflicting MDE and reach_pct rules.
- §7.5 steps 1-8 first-match table: no two-verdict data state found.
- T8 has 11 distinct slots; T1x has 16 distinct slots (limit is per sentence, 10 and 6).
- V2 uses the 6 floor nulls, the envelope 8; the 1/6 denominator is consistent.
- P24 pass bar is the Holm-adjusted sign-flip in both §7.3 and §7.6.
- Lines 39-63 of SPEC_v10.md are 823 words.
- §3.5: 184+416+16+188 = 804 per axis.
