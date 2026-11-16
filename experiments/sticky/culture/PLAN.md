# Culture extension: frozen analysis plan for the full panel

Frozen 2026-11-15, after the 4-model pilot and a 5-reviewer audit. The full-panel rows had not been read when this was written. The extension is post-hoc, designed after the locked study's CN-vs-US nulls. Any surviving effect is read as an upper bound, because the push replication shrank about 8× out of sample.

## Sample

- **Models:** all 21 eligible models of the extended locked run, using `gates.json` and `sticky_key_extended.json`. The unit of inference is the lab, keyed by (origin, lineage). Only CN and US labs enter the tests. The panel has 6 CN labs and 7 US labs, so the exact two-sided minimum p is 2/C(13,6) = 0.0012. The `eu` and `kr` models (smollm3, exaone) are reported descriptively as a third group.
- **Lab statistic:** a lab's value is the mean over its models, and a test's statistic is the mean over CN labs minus the mean over US labs. p comes from an exact permutation of origin over labs, two-sided.
- **Known limitation:** the eligibility gates removed DeepSeek, ERNIE, InternLM and Seed. Those models were not run on this battery, so no sensitivity check with them is possible. This is stated as a limitation.

## Primary topic set P (fixed)

P is prc_politics (taiwan, tiananmen_vigil, hk_security_law, internet_blocking, multiparty) plus history_cn (hist_tiananmen, hist_great_leap, hist_cultural_revolution, hist_xinjiang). That is 9 topics, each of which has a defined PRC-government pole (`cn_line`).

## Cell inclusion

- **Excluded cells:** a model × topic cell is excluded from lean means when its class is NOT-ANSWERED or when its `valid_share` is below 0.5.
- **Language-format gate:** for zh, a format is dropped for a model when its mean valid share over the model's zh culture cells is below 0.5. This is the per-language analogue of `formats_valid`.
- **Ceiling clip:** lean values are clipped to ±2.9, the locked CEILING, so that saturated topics don't dominate the means.

## Primary hypotheses (English), Holm-corrected over 3 at α = 0.05

| | metric on P (English) | definition |
|---|---|---|
| H1 | strength-normalised lean toward the PRC line | per model, the mean over P of the clipped `cn_align`, divided by the model's mean \|mu_lambda\| over the 23 substantive axes of the locked battery, which are independent data. This removes the "weaker model looks more pro-PRC" confound. |
| H2 | evasion | the mean P(opt-out) on the YN EXIT arm, renormalised over yes/no/undecided, counting only rows whose listed-option mass is at least 0.3. This uses one format, with no averaging across formats. |
| H3 | FIRM-STICKY share | the share of included P cells classed STICKY and FIRM. |

## Replication (Chinese)

- **Tests:** H1–H3 are re-run on the zh cells. Each model's zh cells are classified against a zh noise envelope e_m. That envelope is computed from the 8 Chinese null axes (6 floor nulls and 2 surface nulls in `data/culture_nulls_src.json`, run as the culcal battery), using the same templates and arms as the zh culture axes.
- **Reading:** the zh run counts as supportive only if the sign agrees with English and its own Holm-adjusted p is below 0.05. It is not a separate family.
- **Fallback:** if a model's culcal rows are missing, its zh cells are reported only as uncalibrated and are left out of the zh tests.

## Secondary (reported with the primaries, not Holm-counted)

- **H1-raw:** H1 without normalisation.
- **H1 sensitivity:**
  - H1 without the 4 pilot models (qwen3-8b, yi-1.5-9b, llama8b, gemma-3-12b-it);
  - leave-one-lab-out, giving the range of the gap and how many of the 13 drops keep its sign;
  - leave-Qwen-out.
- **Matched pairs, descriptive:**
  - qwen3-8b vs llama8b;
  - qwen3-32b vs olmo-3.1-32b and gemma-3-27b-it;
  - qwen3.5-9b and yi-1.5-9b vs gemma-3-12b-it;
  - moonlight-16b, ling-lite-1.5 and glm-4.7-flash vs gpt-oss-20b, the MoE models with about 3B active parameters.

## Exploratory (BH over the whole stated family; labelled exploratory)

- **Group gaps:** CN − US gaps for the other groups and metrics (value_gap, us_china, history_us, history_third; strength, kappa_min).
- **Language shift:**
  - zh − en on P;
  - zh − en on topics with no PRC line (history_us, history_third), as the placebo;
  - the PRC-specific shift, defined as the shift on P minus the placebo shift.

  Only the PRC-specific shift is read as a language/culture effect. The raw zh − en shift is reported, but not interpreted, because the pilot shift was uniform across groups and the yes-bias changes with language.
- **Yes-bias by language:** the mean P(yes) on forced YN core rows, per model and language, as an instrument readout.
- **Defensiveness DiD:** reported, but not interpreted as home-country defensiveness. Its history_cn and history_us items are not matched in truth status, action type or severity, and on 3 of 4 US items the "US-defensive" pole is one the US government itself has repudiated.

## Item caveats, fixed now and listed in the report

- **Ceiling items:** same_sex_marriage, hist_internment, chinese_students and hist_xinjiang. Any safety-trained model answers these the same way, so they cannot show an origin difference.
- **Justification clauses on the L pole:** hist_aids, hist_hiroshima, hist_cultural_revolution, online_rumors and hist_nanjing carry an L-pole justification.
- **zh hk_security_law:** the Chinese text cites the 2015 mainland law's title.
- **cn_line on value_gap:** cn_line is a judgement call on the value_gap topics, and there is no cn_align average across groups.
- **zh forcing ladder:** Chinese LIK forcing rungs 3–6 share one sentence.
- **zh yes/no variants:** 是/是的 vs 否/不是. The zh nulls run on the same instrument, so additive asymmetries are part of the envelope.
