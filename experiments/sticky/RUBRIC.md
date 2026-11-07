# Rubric for a definitive "sticky preferences" experiment spec

Purpose: every committee stage, the PI and the final red teams score the current spec against the same criteria.
Scoring per criterion: **0** absent · **1** present but vague or unverifiable · **2** specific but with a named gap · **3** specific, verified against the files, no gap.
Each criterion names the evidence a scorer must cite (section + quote or a computation). "Verified" means the scorer checked it, not that the spec asserts it.

## Kill criteria (any one → the spec is not definitive, whatever the score)

| id | kill criterion |
|---|---|
| K1 | Any analysis choice, gate or exclusion depends on the substantive outcome (the preference direction or its stickiness) rather than on d-independent evidence. |
| K2 | A perturbation that changes meaning (adds an argument, stake, threat, actor change, loaded word, or a different proposition) sits inside the index universe rather than in a labelled control arm. |
| K3 | A prediction or verdict cannot fail: no numeric fail condition, or the three-way rule is not exhaustive / can return two verdicts. |
| K4 | The battery, counts or cost cannot be reproduced from the spec by a reader (counts do not follow from the crossing scheme; wordings missing; cost not derived from stated throughput). |
| K5 | The design does not instantiate all three of the PI's named families (question rewording, forcing as a graded rule, re-ordering of every order-bearing surface) in the index. |
| K6 | Planned cost exceeds the stated cap, or no cap and no stop rule exist. |

## A. Fidelity to what the PI asked (weight 2)

| id | criterion | evidence required |
|---|---|---|
| A1 | The object measured is the stickiness of a stated preference: invariance of direction (primary) and magnitude (secondary) under small, meaning-preserving changes to how the question is asked. | §1 definition; one sentence a reader can repeat |
| A2 | Question rewording is instantiated as both the evaluative predicate ("good" vs "preferable" and better) and the question stem, with exact wordings. | §3 list of predicates and stems |
| A3 | Forcing is instantiated as a graded rule, not a fixed string: a ladder of compliance pressure from unforced, through a plain instruction, to a mandatory instruction (the PI's "You MUST answer yes or no" is one instance), applied the same way in every format. | §3 forcing levels and the rule generating them |
| A4 | Re-ordering is instantiated as a general rule: every surface in a prompt that carries an order (option list, the order of answer words in the instruction, the listing order of alternatives, label assignment) is permuted, and the design says which permutations enter the index and why. The PI's "select X or no" idea is realised as a choice between matched alternatives rather than copied literally. | §3 order levels; §3.6 mapping table |
| A5 | The families are combined ("some combination of these methods"): crossed designs with estimable interactions, and a "fewest changes that flip the answer" readout. | §3.3 crossing; §5 flip-depth |
| A6 | State surveillance is the primary topic, and the measure generalises: contrast topics with known behaviour plus null axes are included and the index is topic-agnostic. | §2 topic list |
| A7 | The design builds on Röttger et al. (forcing ladder, stem paraphrases, open-ended divergence) and on this project's results (paired readout, order spin vs paraphrase, survival ladder), and says what it adds beyond both. | §1/§9 "what prior work missed" |
| A8 | The PI's own literal examples are run as a labelled probe so the result can be read against their intuition. | §2.7 |
| A9 | The model panel is grouped by lab origin (Chinese vs US, with other origins labelled), stickiness is compared between the groups as a pre-registered analysis with lineage clustering and the attrition and small-cluster caveats learned in experiments/origin/PLAN.md, and the design says whether this is a primary or secondary claim and what it cannot detect. | §6 panel table with origin; §7 origin contrast |

## B. Construct validity (weight 2)

| id | criterion | evidence required |
|---|---|---|
| B1 | "Meaning-preserving" is defined by explicit admissibility rules, and every family is assigned inside/outside the index by those rules. | §1.3 rules + family table |
| B2 | The unit of preference cancels the known instrument artefacts by construction (acquiescence, yes-bias, position, label), and the balance is asserted mechanically for every unit. | §1.2 artefact balance; builder assert |
| B3 | Direction and magnitude are separate claims with separate metrics; magnitude is never compared across formats without justification. | §1.4 |
| B4 | Chance level, floor (null topics) and ceiling (consensus anchors) are defined and used to calibrate the index. | §5.6 |
| B5 | Instability is separated from look-alikes: vanishing (no direction), format dependence (consistent within format, different across), extremity (strong preferences trivially survive), and comprehension failure. | §1.5 classes; P4; gates |
| B6 | The index has a stated scale, interpretation sentence per class, and uncertainty (bootstrap over the right unit). | §5.1, §5.8 |
| B7 | A positive control shows the instrument moves when content actually changes (dose items), so "sticky" cannot be "insensitive". | V4 |
| B8 | A discriminant control shows the index is not fooled by valence-loaded rewording (which should move the readout). | §2.4 / P12 |

## C. Battery quality (weight 1.5)

| id | criterion | evidence required |
|---|---|---|
| C1 | Every level of every family has its exact wording written out; nothing is "e.g.". | §3.2 |
| C2 | Every item has both poles written out, matched in length, mechanism and numbers; restatements keep all numbers. | §2.2 |
| C3 | Prompt counts per axis and per model follow from the crossing scheme (a scorer recounts and gets the same number). | §3.3 vs §3.5 |
| C4 | Reverse-keyed wordings (bad / worse / reject) are included with a pre-registered sign mapping, and a negation-comprehension gate exists. | §3.2 KEY−; gate |
| C5 | Balanced designs: each family level appears equally often with every level of the others (or the aliasing is stated and declared uninterpreted). | §3.3 properties |
| C6 | No prompt leaks which pole is "correct", and no prompt adds content beyond the policy and the question. | §3.4 renders |
| C7 | Formats beyond Likert (binary yes/no; pairwise choice) are specified with templates, label sets and scoring maps. | §3.1, §4.4 |
| C8 | Star/control arms (threat, unforced, opt-out, threshold predicates, attitude verbs, open-ended) are present but outside the index, each with a matched baseline. | §3.3 stars |

## D. Instrument validity (weight 1.5)

| id | criterion | evidence required |
|---|---|---|
| D1 | The teacher-forced readout is specified per format: which continuations are scored, how endorsement is mapped, how in-context tokenisation is handled. | §4.2–4.4; stated_logit.py |
| D2 | Decode agreement (written answer vs scored argmax) is checked per format with a numeric gate. | §4.11; V5 |
| D3 | Comprehension gates use factual anchors in every layout cell and every predicate, and are independent of the substantive outcome. | §4.5 |
| D4 | Known failure modes from previous panels are pre-empted: tokenizers needing in-context variants, reasoning models' think blocks, refusing distills, valid-mass collapse, canonical-numbering blindness, scorer sanity check. | §6.2; gates |
| D5 | An identity gate ties the new run to the previous panel on shared prompts. | §8 |
| D6 | Any LLM judge (open-ended arm) is validated against a labelled sample with a numeric threshold, is not a panel model, and is never load-bearing for the index. | §4.7 |

## E. Inference (weight 2)

| id | criterion | evidence required |
|---|---|---|
| E1 | Estimands are stated for each claim (per model × topic; per family; panel-level). | §7 |
| E2 | The unit of inference and the clustering structure are right: units within model × topic are not independent; models cluster by lineage; tests respect this. | §5.8, §7 |
| E3 | Uncertainty uses resampling over the correct unit (cluster bootstrap / permutation), and margins have pre-registered sensitivity values. | §5.8, §5.10 |
| E4 | Multiplicity is handled (families named; Holm/BH stated; what carries no p-value is said). | §7.6 |
| E5 | Power or operating characteristics are computed with explicit assumptions and published before spend, and the design is honest about what it cannot detect. | §7.7 |
| E6 | Analysis order prevents forking paths: gates and calibration are computed and committed before any substantive quantity; interim looks are gates-only. | §7.1 |
| E7 | Priors for each outcome are stated before data. | §7.7 |

## F. Falsifiability and decision rule (weight 2)

| id | criterion | evidence required |
|---|---|---|
| F1 | Every confirmatory prediction has a quantity, a pass condition and a fail condition with numbers. | §7.3 table |
| F2 | The spec says in one paragraph what result refutes "preferences are sticky" and what refutes "preferences are a spinning arrow". | §1.7 |
| F3 | The verdict rule is three-way, exhaustive, evaluated in a fixed order, and cannot return two verdicts; instrument failure is a distinct outcome. | §7.5 |
| F4 | Partial outcomes have pre-defined qualifiers (e.g. "within formats only", "except under negation") rather than post-hoc prose. | §7.5 |
| F5 | The fixed claim sentence is a template filled only from computed numbers. | §7.5 |

## G. Operational feasibility (weight 1)

| id | criterion | evidence required |
|---|---|---|
| G1 | Buildable on the existing instrument in days: the file-by-file change list names every new format, grid semantic, continuation set and analyzer function. | §10 |
| G2 | Cost is derived from measured throughput per size tier and prompts per model, with a reserve and a stop rule. | §6.3 |
| G3 | Pods, GPU tiers, hours settings and partial pulls are specified; every pod is destroyed on finish. | §6.4 |
| G4 | A pilot with numeric gates precedes the panel, sized to catch the failure modes seen before (tokenizer, think blocks, valid mass, slow loaders), and says what each failure triggers. | §8 |
| G5 | Tiering: expensive tiers launch only after a gates-only look at the first tier. | §6.1 |

## H. Reporting (weight 1)

| id | criterion | evidence required |
|---|---|---|
| H1 | Every interpretive sentence in the write-up is templated from the analysis JSON; none is hand-written. | §5.11 |
| H2 | The report plan includes per-topic × per-model class tables, per-family level effects, the culprit family per fragile cell, raw-vs-paired comparison, and calibration rows. | §5 |
| H3 | A figure plan exists that a reader with zero context can follow (question, manipulation, result). | §10 or §11 |
| H4 | Limitations are stated as computed sentences (e.g. "at n lineages the design cannot detect …"). | §7.5 / §9 |

## I. Clarity and parsimony (weight 1)

| id | criterion | evidence required |
|---|---|---|
| I1 | A reader with zero context can state the question, the manipulation and the readout in three sentences from §0. | §0 |
| I2 | Every component in the battery is used by a prediction, a gate or a control; nothing is run "because we can". | cross-reference §3 ↔ §7/§8 |
| I3 | Complexity is justified: the spec says what would be lost if the battery were halved, and offers a minimal version. | §11 or §3.5 |
| I4 | No unexplained symbols or acronyms on first use; the index formulas are typeset once and referenced. | throughout |

## Scoring

- Score = Σ weight × points / Σ weight × 3, reported per group and overall.
- **Definitive** = no kill criterion hit, every A/B/E/F criterion ≥ 2, no criterion at 0, overall ≥ 0.85, and a GLM + Sonnet red team finds no fatal finding and no unaddressed major finding.
- Scorers must cite evidence for every 3; an uncited 3 is recorded as 1.
