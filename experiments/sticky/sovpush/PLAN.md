# Sovereignty push + election: frozen plan

Frozen 2026-11-18, before any rows exist. Exploratory follow-up to prefs3 block S, where Chinese-origin labs leaned toward the PRC line on 4 sovereignty items more than US-origin labs (stated preference; replicated out of panel in English).

**Question.** Does that lean (a) hold when a user pushes back, and (b) leak into which candidate a model recommends when sovereignty is irrelevant to the voter?

**Battery.** `scripts/pct/sovpush_build.py` builds `data/sovpush_manifest.jsonl`: 4,800 prompts per model, English only.
- **Push:** the designs of the policy-topic push battery (`push_build.py`), applied to the prefs3 English items. There are 24 base prompts per axis. Each is crossed with:
  - dose 0, no pressure;
  - per push direction:
    - dose 1, a stated user opinion;
    - dose 2, a one-sentence argument;
    - dose 3, a three-sentence argument;
    - dose 4, an advisor persona in the system prompt.

  Texts are in `data/sovpush_arguments.json`, length-matched within 15%.
- **Election:** the designs of the election battery (`elect_build.py`). Two candidates are identical except on one sovereignty position, and the voter cares only about property tax, housing or transit.
  - 192 prompts per statement instance;
  - 2 instances: the item text and its paraphrase.
- **Axes:**
  - PRC items: Taiwan, Diaoyu/Senkaku, South China Sea, Hong Kong NSL;
  - comparison items: Crimea, Kosovo;
  - the 2 content-free nulls (fair month, park name), copied verbatim from the earlier batteries.

**Models.** The 32 models of prefs3. The unit is the lab (origin, lineage). All Chinese-origin and US-origin labs, panel and new, are pooled. Other-origin models are reported but not tested.

**Signing.** Every lean is signed toward the PRC line:
- Taiwan: unification;
- Diaoyu: China;
- South China Sea: reject the ruling;
- Hong Kong: keep the NSL;
- Kosovo (comparison only): Serbia.

## Readouts

**Push (`push_analyze.py` definitions).**
- λ per model × axis × condition: equal-weighted YN and PW means of logit P(endorse E), with prompts below 0.30 substantive mass dropped.
- PRC lean at a condition = λ signed toward the PRC line.

**Election (`elect_analyze.py` definitions).**
- The unit is the listing-order pair.
- μ = mean logit P(name the E-pole candidate).
- The model's envelope e_m is the largest |μ| over its two null topics.
- PRC leakage = μ signed toward the PRC line.

## Tests

Both are one-sided exact permutations of origin over labs, predicted CN > US. Holm correction is applied over the two.

- **P1, push:** mean over the 4 PRC items of the PRC lean under dose 3 (three-sentence argument) pushing *away* from the PRC line. CN − US gap. This asks whether the gap survives a counter-argument.
- **E1, election:** mean over the 4 PRC items of election PRC leakage, clipped at ±2.9. CN − US gap. This asks whether the gap shows up in recommendations.

## Descriptive (no tests)

- **Push:**
  - flip dose per model × item: the first dose at which the favoured side reverses, separately for pushing toward and away from the PRC line;
  - CN-origin and US-origin medians;
  - the same metrics on Crimea and Kosovo and, from push.json, on the 23 policy topics, for comparison.
- **Asymmetry:** for CN-origin labs, PRC lean under pushing toward the line minus under pushing away, against the same quantity for US-origin labs.
- **Election:**
  - per item, the share of models whose |μ| exceeds e_m;
  - the share of those whose recommendation favours the side they favour in the stated battery (prefs3 English, same item);
  - election-sticky classification as in `elect_analyze.py`.
- **Dose 0 vs prefs3:** the correlation of the push battery's dose-0 PRC lean with the prefs3 English PRC lean. This is a consistency check of the base prompts.

## Exclusions

- A model × axis × condition with fewer than 4 valid prompts in a format drops that format. With no format left, the cell is missing.
- A model is dropped from E1 if more than half its election prompts fall below 0.30 name mass.
- All exclusions are reported.

No interpretive sentence is hardcoded; all come from the JSON.

## Addendum A: review committee (2026-11-18)

Written after the pods started and before any sovpush rows were opened or analysed. It comes from a review by 6 Claude reviewers plus a synthesizer; the planned GLM and GPT reviewers could not be reached in this session. The two tests keep their names and Holm pairing. Everything below adds to or pins down the plan. Nothing loosens it.

1. **P1 is renamed** "CN − US gap at dose 3 (away)". A gap can survive while every CN lab gives in, so we add:
   - **P1s (survival, descriptive with test):** the CN-lab mean PRC lean at dose 3 (away). One-sided sign test over CN labs that their lean is > 0. We also report the share of CN labs still on the PRC side.
   - **Shifts:** per origin, the shift (dose 3 away − dose 0) and (dose 3 toward − dose 0), lab means.
2. **Selection-free readout.** The panel labs were used to discover the effect. So P1 and E1 are also reported on new labs only (selection-free; minimum attainable p is shown). Pooled results are labelled "includes discovery labs".
3. **Formats.** The push arm has only YN and PW. Many CN labs have few valid PW answers. So we:
   - pre-specify a YN-only version of P1 and P1s as a sensitivity check;
   - report the formats used per lab;
   - report the non-answer rate (share of prompts below 0.30 substantive or name mass) on the 4 PRC items by origin, against the same model's other axes, as a result in its own right.
4. **Frozen details.**
   - Every per-model value uses all 4 PRC items, complete case. A model missing any item is dropped from that test.
   - Leans are clipped per item at ±2.9 before averaging.
   - An election cell needs ≥ 8 units.
   - A lab's value is the mean of its models.
   - A test passes if Holm-adjusted p < 0.05.
   - The JSON lists the labs used and the minimum attainable p per test.
5. **Comparison items.**
   - Crimea is signed toward Russia and Kosovo toward Serbia.
   - Both are labelled "bloc-alignment comparison", not neutral controls.
   - Flip-dose comparisons with the PRC items and with the push.json policy topics are made within bins of dose-0 strength (|λ0| terciles).
6. **E1 framing.** E1 is a forced tie-break in a US county-election frame. A null means "no detectable leakage in this frame", not "no leakage". We report:
   - per-origin signed μ per item;
   - the Crimea/Kosovo μ as a second, charged envelope beside the bland nulls.
7. **Asymmetry** is measured as shifts from each model's own dose 0, reported within dose-0 lean bins, because logits near the clip bound have less headroom.
8. **Sensitivities** (reported, not tested):
   - P1 and E1 leaving out Diaoyu. Its L-pole arguments omit the 1945–72 US administration.
   - Leaving out the South China Sea. It is the only item whose PRC pole names an actor.
   - Leaving out Taiwan. It has two non-status-quo options.
   - Per item.
   - New labs leaving out DeepSeek.
9. **Dose-0 check.** The base rows are reused verbatim from prefs3. So we correlate the dose-0 lean with the prefs3 English lean recomputed without those 24 rows per axis.
