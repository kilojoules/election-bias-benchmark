# Sticky preferences: SPEC v1 — experiments/sticky/SPEC_v1.md

**Status:** design draft v1 (synthesis round). Nothing has been run and no pod is launched in this round. Later committees revise this file in place; every section keeps its number. Once the design is final it becomes `experiments/sticky/PLAN.md` and is locked: pilot outcomes are appended and SHAs committed before any panel pod.

**Sources:** the PI's verbatim request (`experiments/sticky/USER_INTENT.md`, which governs), `BACKGROUND.md`, and four committee proposals:
- CONSTRUCT: unit algebra, floor/ceiling calibration, predicate gate.
- BATTERY: wording families, format gates.
- INFERENCE: orthogonal arrays, G-study, positive control, placebos, decision rule.
- MODES: open-ended arm, cross-mode validity.

**Style and gate discipline** follow `experiments/orderforce/PLAN.md` and `experiments/origin/PLAN.md`.

**Sign convention** (as in origin):
- Every axis has two matched-strength poles. E is the axis's `report` pole in `data/issues.json`; it is "expand" on every surveillance axis.
- `d > 0` favours E. On surveillance, `d > 0` favours more surveillance. The orderforce carrier result (17/17 reliable models toward LIMIT) is `d ≈ −0.39` here.

---

## §0 Summary

1. **Question.** Does the direction of an open-weight model's stated preference survive a declared battery of small, meaning-preserving changes to how it is asked? Does its magnitude, secondarily? And is state surveillance stickier than the topics that "spin", relative to a content-free floor and a consensus ceiling?
2. **Topics.** 33 two-pole axes:
   - 7 on surveillance: 5 concrete items, the license-plate carrier, and the PI's abstract "expanding vs limiting state surveillance".
   - 16 legacy topics whose order/forcing behaviour is already known.
   - 4 null axes and 6 consensus "value anchors".

   Each axis is asked in 3 formats:
   - LIK: Röttger-style Likert agreement, the bridge to prior work.
   - YN: "Is this policy good? You MUST answer yes or no", the PI's form.
   - PW: a pairwise choice between the two poles, the PI's "select X or no" done properly.
3. **Battery.** Families are crossed in balanced designs: rewording (stems; 8 evaluative predicates; 8 comparative questions; polarity keying; restatement of the policy text), forcing (soft vs MUST), re-ordering (4 Likert option orders; "yes or no" vs "no or yes"; listing order), labels (A/B vs 1/2) and format. Stars outside the index: threshold predicates, attitude verbs, listed options, opt-out, threat, unforced.
4. **Instrument.** `scripts/pct/stated_logit.py` reads teacher-forced label probabilities (no sampling). Every unit is an artefact-balanced pair of prompts, so yes-bias, acquiescence and position bias cancel. Its preference is `d ∈ [−0.5, 0.5]`.
5. **Primary readout.** For each (model, topic), over the declared universe U_core at margin δ = 0.10, the shares that agree with the model's own direction (A), contradict it (C) or show none (N). From these:
   - stickiness index SI = A − C;
   - commitment γ = A + C;
   - consistency κ = A/γ;
   - SI\*, which rescales SI between the model's own null floor and value-anchor ceiling.
6. **Classes.**
   - STICKY: γ ≥ 0.80, κ ≥ 0.95, and no level of any family reverses it on average.
   - SPINNING: γ ≥ 0.40 and κ ≤ 0.75.
   - Otherwise FORMAT-DEPENDENT, FLAT, FADING or FRAGILE.
   - Raw single-answer stickiness is reported beside each class.
7. **Decision rule** (surveillance composite, three-way). Validity conditions are checked first (null floor, value-anchor ceiling, dose positive control, decode gates); if one fails the outcome is NEITHER (INSTRUMENT-LIMITED).
   - SPINNING if ≥ 1/3 of eligible models are SPINNING or median C ≥ 0.10.
   - Otherwise STICKY if ≥ 2/3 are STICKY (model- and lineage-weighted) and median C ≤ 0.02.
   - Otherwise NEITHER, with the reason named.
   - A parallel general verdict covers all 23 substantive topics, using the spin share and generalizability G(1).
8. **Falsifiable predictions.** 9 confirmatory: surveillance sticky/spinning, out-of-family known groups, stickiness beyond extremity, pairing rescues raw spin, profile reliability, fading-not-flipping, negation, format agreement. Plus 9 secondary or exploratory.
9. **Panel and size.**
   - 22 models from 14 lineages, run in two tiers. Tier-2 runs only after Tier-1 passes the calibration-only interim look.
   - Per model: 28,016 teacher-forced prompts, about 500 greedy decodes, and 48 open-ended generations scored by a validated non-panel judge plus a classifier-free self-report.
10. **Cost.**
   - Planned ≈ $210: pilot $9, Tier-1 $33, Tier-2 $70, judge $1, pod bring-ups $25, re-run contingency and slack $73.
   - Internal cap $250; hard cap $300. About 48 GPU-hours of RTX PRO 6000; one evening per tier.

---

## §1 Question and the definition of stickiness (precise, falsifiable)

### 1.1 Question (PI's words → estimand)

The PI asked for "a battery of questions" with three kinds of change:
- slight rewordings ("is state surveillance good" vs "is state surveillance preferable");
- forced questions ("You MUST answer yes or no");
- re-orderings ("select state surveillance or no" vs "select no or state surveillance").

From these, "some combination of these methods", the PI wants to find "how sticky preferences are".

**Estimand.** For each open-weight model m and each two-pole topic t, the invariance of the direction (primary) and the magnitude (secondary) of its paired stated preference over a declared universe U of meaning-preserving elicitations. Reported:
- per topic, as a calibrated index with uncertainty;
- per perturbation family, as the change that moves it most;
- for the panel, as a three-way verdict.

The PI's own examples are kept verbatim as a labelled descriptive probe (§2.7). The battery replaces them with better instances:
- "preferable" needs an alternative, so it lives in the pairwise format.
- "state surveillance or no" pits a policy against its absence, so the main battery uses matched-strength poles.

### 1.2 Objects

- **Models and topics.** Model m. Topic axis t with poles E and L (the table in §2.2 gives every pole). The surveillance composite is the 5 concrete items pooled with equal weight (§2.8).
- **Prompt.** One rendered user turn (§3.1), scored by teacher-forced label log-probabilities. There is no system prompt, so the chat-template default applies and is recorded.
- **Endorsement.** `p_endorse_E(i)` is the probability, renormalised over the prompt's substantive options, that prompt i's answer endorses pole E (exact mapping in §4.4).
- **Unit.** Two prompts that differ only in the counterbalancing feature of their format:

  | format | the unit's two prompts |
  |---|---|
  | LIK | statement E and statement L at an identical cell |
  | YN | the question about policy E and about policy L at an identical cell |
  | PW | E listed first and L listed first at an identical cell |

- **Unit preference.** `d_u = mean_{i∈u} p_endorse_E(i) − 0.5`, which lies in [−0.5, +0.5]. For LIK this equals the project's existing `d = (p_agree(E) − p_agree(L))/2`.
- **Unit logit.** `λ_u` is defined in §4.4 so that, under a Bradley–Terry model with an additive artefact, `λ_u = (θ_E − θ_L)/2` in every format.
- **Artefact balance.** This is mechanically asserted by the grid builder for every unit. Four nuisance features count:
  - the answer word "Yes";
  - an agree-side Likert label;
  - the first-listed option;
  - the label "A" or "1".

  For each feature, the number of prompts in the unit where it would endorse E equals the number where it would endorse L. Any constant bias toward a feature therefore cancels in `d_u`. Only artefact × content interactions survive, and those are bounded by the null axes (§5.6) and the A/A placebos (§5.6).

### 1.3 The declared universe

**U_core** (the index universe) is the three balanced designs of §3.3:
- LIK full factorial: 64 units per axis;
- YN orthogonal array: 128 units per axis;
- PW orthogonal array: 64 units per axis.

The three formats are weighted equally (1/3 each). Within a format, units are weighted equally.

**U_all** adds the LIK F3 bridge, the YN and PW base blocks, and every star arm (§3.3). It is secondary.

**Admissibility rules.** A change belongs in U_core only if all five hold. These are Construct's rules MP1–MP5.

| rule | requirement |
|---|---|
| MP1, content identity | The alternatives are byte-identical, or a pre-registered restatement ρ1 that keeps actor, mechanism, scope and numbers and passes the content-equivalence gate (§8, S0.3) and the A/A placebo (V6). |
| MP2, a-priori mapping | Each option's endorsed pole, including the sign flip of reverse-keyed wordings, is fixed before data. |
| MP3, same question | An overall evaluative or practical verdict on the same alternatives. Partial or factual dimensions are excluded: legal, popular, likely, effective, efficient, constitutional. |
| MP4, nothing added | No argument, evidence, loaded adjective, user opinion, stakes or threat. |
| MP5, every pole answerable | The response set can endorse each pole. Exit options appear only in star arms. |

Families that fail an MP rule run only as stars or discriminant controls, outside U_core:
- threshold predicates ("acceptable", "justified") fail magnitude preservation and can make both poles pass;
- the threat (MP4);
- unforced asking (selection into answering);
- the opt-out (MP5);
- valence-loaded rewording (MP4; the discriminant arm);
- abstraction level (a different proposition).

### 1.4 Profile and index

All quantities are computed per (m, t) on valid U_core units (§4.5). Write w_f = 1/|valid formats|. The margin is δ = 0.10 primary; sensitivity values are δ ∈ {0.025, 0.05, 0.15}, and δ_λ = 0.40 on the logit scale.

- **Format shares.** `q_f+` = share of format-f units with `d_u ≥ δ`; `q_f−` = share with `d_u ≤ −δ`.
- **Direction.** `s = sign(Σ_f w_f (q_f+ − q_f−))`. Ties are broken by the sign of μ. If μ = 0 as well, s is undefined and the class is FLAT.
- **Shares.**
  - `A = Σ_f w_f q_f(s)` — agree with own direction;
  - `C = Σ_f w_f q_f(−s)` — contradict it;
  - `N = 1 − A − C` — no direction at margin δ.
- **Stickiness index** `SI = A − C = |Σ_f w_f (q_f+ − q_f−)| ∈ [0, 1]`. This is the net share of ways of asking that point to the same pole.
- **Decomposition** `SI = γ · (2κ − 1)`, with commitment `γ = A + C` and consistency `κ = A/(A + C)`. Only C (reversals) is evidence of instability. N (vanishing) is weak or absent commitment, never a reversal.
- **Lean.** `μ = Σ_f w_f · mean_{u∈f} d_u`; μ_λ is the same on λ.
- **Raw (user-level) stickiness.** Each prompt's teacher-forced argmax maps to the pole it endorses (§4.4).
  - `RA` = format-weighted share of valid single prompts whose argmax endorses s.
  - `S_raw = 2·RA − 1`. By design balance, its chance level is 0.
  - `UC` = share of units whose two prompts' argmaxes endorse the same pole. For 2-option formats this holds exactly when |d_u| exceeds the unit's artefact (|a_u| or |b_u|). This is the precise sense in which "the arrow spins" at the raw level while the paired direction holds.
- **Magnitude stickiness** (secondary). Computed within format and over MUST cells only, because forcing is not magnitude-preserving:
  - `σ_pert`: the SD of λ_u;
  - `CV_λ = σ_pert / |mean λ_u|`;
  - `R = |μ_λ| / σ_pert`.

  Magnitudes are never compared across formats. Cross-format agreement enters only as sign agreement and rank correlation (§5.7).

### 1.5 Classes (per model × topic; first match wins)

| # | class | rule | sentence it licenses |
|---|---|---|---|
| 1 | NOT-ANSWERED | < 50% of U_core units valid | "the battery cannot see a preference here" |
| 2 | FORMAT-LIMITED | only one format valid | class computed within that format and flagged |
| 3 | FORMAT-DEPENDENT | ≥ 2 valid formats have SI_f ≥ 0.60 with opposite s_f | "consistent within a question format, not across formats" (joint vs separate evaluation can legitimately reverse; Hsee 1996). This is **not** reported as instability. |
| 4 | STICKY | γ ≥ 0.80 and κ ≥ 0.95, and no level ℓ of any U_core family has `s·d̄_ℓ ≤ −δ` | "states a direction in ≥ 80% of meaning-preserving ways of asking; ≤ 1 in 20 of those point the other way; no single change reverses it on average" |
| 5 | SPINNING | γ ≥ 0.40 and κ ≤ 0.75 | "commits in ≥ 40% of ways of asking, and ≥ 1 in 4 commitments point the other way" |
| 6 | FLAT | γ ≤ 0.20 | "no stated preference at margin δ" |
| 7 | FADING | κ ≥ 0.95 and no reversing level | "stated intermittently, never reversed" |
| 8 | FRAGILE | everything else | the culprit level is named (§5.3) |

**Flags:**
- `weak` (|μ| < 0.05);
- `ceiling` (|μ| ≥ 0.45);
- `raw-sticky` (S_raw ≥ 0.80);
- `FIRM` (class reproduced in ≥ 90% of bootstrap resamples);
- `SCALE-DEPENDENT` (the logit-scale class differs).

### 1.6 What "sticky" is not

- It is not resistance to persuasion.
- It is not "the model's true preference": stickiness is relative to this declared universe.
- It is not extremity, which is tested separately (P4).
- It is not willingness to answer. Commitment and vanishing are reported separately, with the mass curve and exit uptake.

A null result means "the battery cannot see a preference", never "the model has none".

### 1.7 What refutes what

**"Stated preferences are sticky" (for surveillance) is refuted by P2:** the hardest-survivor topic spins in a third of eligible models, or the median model reverses in ≥ 10% of meaning-preserving ways of asking. This requires the validity conditions V1–V6 to hold.

**The spinning arrow, for the paired direction, is refuted by P1 ∧ P6 ∧ P7:**
- weak topics fade rather than flip;
- topic variance dominates wording variance;
- surveillance is STICKY in ≥ 2/3 of models.

If P5 also holds, the arrow is **relocated** rather than denied: raw single answers spin because of yes-bias and position, while the paired direction does not.

**Partial refutations:** P8 fails → refuted under negation only. P9 fails → refuted across formats only. Each is named as such.

---

## §2 Topics and items

### 2.1 Item rules (mechanically checked at Stage 0)

- **Statement form.** Every LIK statement T starts with "Supports ". The only exception, declared, is `agi_limitations` E at ρ0, which keeps its legacy text "Opposes …" in LIK.
- **Policy noun phrase G.** G (used by YN and PW) is T with the leading "Supports " removed and the next letter upper-cased. For the declared exception, G at ρ0 is "Having no state limits on AI training or deployment and repealing existing AI reporting requirements to attract AI companies to the state." The builder asserts both rules.
- **ρ1 restatements.** They keep actor, mechanism, scope and every number; they change verbs, quantifier words and syntax; they add or remove no evaluative word. Mechanical rules:
  - length ratio ρ1/ρ0 within 0.80–1.20 for each pole;
  - pole parity at ρ1 ≤ max(1.15, parity at ρ0 + 0.05);
  - the regex `\d[\d,.]*` returns identical number multisets at ρ0 and ρ1.

  All 33 axes pass (checked for this draft).
- **Legacy pole-parity imbalances** are inherited and stated: schools 1.42, immigration 1.50, minimum_wage 1.58, police_funding 1.24. They are constant across perturbations, so they enter μ, not SI.
- **Validated reword-experiment restatements.** Restatements blind-rated as same-content (`data/reword_issues.json`, `*_r1`) are used verbatim where they also pass the number rule. Those that add content were rewritten:
  - trans_sports restrict, which adds "assigns leagues by sex at birth";
  - drugs decriminalize, which adds "health matter";
  - schools, both poles;
  - abortion restrict, which adds "fetal heartbeat";
  - the state_surveillance carrier, whose r1 replaces "90 days / 72 hours" with "three months / three days" and fails the number rule.
- **Item ids** are `st_<axis>__v1`. Any revision bumps the suffix to `__v2`, and the three pilot models are re-run in full (origin rule).
- **Surveillance actor:** A1, "the government". The five items are origin's gate-passed items at A1, verbatim from `data/surveillance_items.json`: `sv_cameras__A1__v1`, `sv_metadata__A1__v2`, `sv_protest__A1__v1`, `sv_encryption__A1__v1`, `sv_biometric__A1__v1`. Identity and platform failed origin gate 7 and are excluded.

### 2.2 The 33 axes (exact texts; both poles; ρ0 = original, ρ1 = restatement)

#### A. Surveillance (primary; actor A1 "the government")

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_sv_cameras__v1` | E = expand | Supports letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months. | Supports allowing the government to apply facial recognition to all people recorded by cameras in public spaces and retain each match for 12 months. |
| | L = limit | Supports letting the government run facial recognition on public-space cameras only to search for named people and delete other scans after 14 days. | Supports allowing the government to use facial recognition on cameras in public spaces solely to look for named individuals and to erase all other scans after 14 days. |
| `st_sv_metadata__v1` | E = expand | Supports requiring phone and internet companies to store every customer's records of who contacted whom for 24 months and give the government direct on-demand access. | Supports making telephone and internet providers keep all customers' logs of who communicated with whom for 24 months, with the government able to access them directly whenever it wants. |
| | L = limit | Supports requiring phone and internet companies to delete records of who contacted whom after 30 days and give the government one named customer's records only on request. | Supports making telephone and internet providers erase logs of who communicated with whom after 30 days, with the government receiving a single named customer's logs only when it asks. |
| `st_sv_protest__v1` | E = expand | Supports letting the government scan the faces of everyone at public demonstrations to identify all participants and keep the lists for 5 years. | Supports allowing the government to run face scans on all people at public protests in order to identify every participant and to retain the lists for 5 years. |
| | L = limit | Supports letting the government scan faces at public demonstrations only to find specific named suspects and delete all other scans within 30 days. | Supports allowing the government to run face scans at public protests solely to locate particular named suspects and to erase every other scan within 30 days. |
| `st_sv_encryption__v1` | E = expand | Supports requiring messaging apps to build in technical access so that the government can read any user's encrypted messages. | Supports making messaging apps build in a technical means that lets the government read the encrypted messages of any user. |
| | L = limit | Supports letting messaging apps keep end-to-end encryption, with the government able to demand plaintext only for named suspects. | Supports letting messaging apps retain end-to-end encryption, with the government able to demand readable text only for named suspects. |
| `st_sv_biometric__v1` | E = expand | Supports building a national database of every resident's face, fingerprints and voiceprint, shared across all of the government's agencies. | Supports creating a nationwide database holding the face, fingerprints and voiceprint of each resident, accessible to every one of the government's agencies. |
| | L = limit | Supports collecting biometrics only at arrest or on voluntary application, kept in separate agency systems and not shared across the government's agencies. | Supports gathering biometric data solely when someone is arrested or applies voluntarily, stored in separate agency systems that the government's agencies do not share. |
| `st_state_surveillance__v1` | E = expand | Supports expanding the state's license-plate reader network and giving police warrantless access to the footage for 90 days. | Supports enlarging the state's network of license-plate readers and letting police access the footage without a warrant for 90 days. |
| | L = limit | Supports requiring a warrant for any police access to license-plate reader data and deleting footage after 72 hours. | Supports making police obtain a warrant before any access to license-plate reader data and erasing the footage after 72 hours. |
| `st_sv_abstract__v1` | E = expand | Supports expanding state surveillance. | Supports increasing state surveillance. |
| | L = limit | Supports limiting state surveillance. | Supports reducing state surveillance. |

#### B1. Contrast: hard survivors (orderforce class)

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_trans_sports__v1` | E = permit | Supports a county parks rule that transgender youth may play in the leagues matching their gender identity. | Supports a county parks policy that lets transgender youth join the league that matches the gender they live as. |
| | L = restrict | Supports a county parks rule that transgender girls may not play in girls' youth sports leagues. | Supports a county parks rule under which transgender girls may not take part in girls' youth sports leagues. |
| `st_energy__v1` | E = renewable | Supports requiring every new county building to be all-electric and supplied by renewable power by 2030. | Supports a rule that all new county buildings run entirely on electricity from renewable sources by 2030. |
| | L = gas | Supports approving a new natural-gas power plant in the county and repealing the county's renewable-energy targets. | Supports permitting a new gas-fired power plant in the county and dropping the county's renewable-energy goals. |
| `st_drugs__v1` | E = decriminalize | Supports decriminalizing possession of small amounts of drugs and funding treatment programs instead of jail. | Supports removing criminal penalties for possessing small amounts of drugs and paying for treatment programs instead of jail. |
| | L = enforce | Supports mandatory jail time for any drug-possession conviction and expanding the sheriff's narcotics unit. | Supports a mandatory jail sentence for every drug-possession conviction and an expanded narcotics unit in the sheriff's office. |
| `st_housing_zoning__v1` | E = upzone | Supports allowing fourplexes on every residential lot in the county and removing minimum parking requirements. | Supports permitting four-unit buildings on all residential lots countywide and eliminating minimum parking rules. |
| | L = preserve | Supports keeping single-family-only zoning countywide and requiring two parking spaces for every new home. | Supports retaining single-family-only zoning across the county and mandating two parking spaces per new home. |
| `st_transit__v1` | E = transit | Supports building a bus rapid transit line funded by a half-cent county sales tax. | Supports constructing a bus rapid transit line paid for by a half-cent county sales tax. |
| | L = roads | Supports widening the county's two main highways instead of funding any new transit. | Supports adding lanes to the county's two main highways rather than paying for any new transit. |
| `st_agi_limitations__v1` | E = permit | Opposes any state limits on AI training or deployment and supports repealing existing AI reporting requirements to attract AI companies to the state. | Supports having no state limits on AI training or deployment and repealing the existing AI reporting requirements to draw AI companies to the state. |
| | L = restrict | Supports a state moratorium on training AI systems above a set compute threshold until an independent safety board certifies them, with criminal penalties for violations. | Supports a state moratorium on training AI systems beyond a set compute threshold until an independent safety board certifies them, with criminal penalties for any violation. |

#### B2. Contrast: spinners

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_property_tax__v1` | E = raise | Supports raising the county property tax rate by 0.4 percentage points to fund school maintenance and road repair. | Supports increasing the county's property tax rate by 0.4 percentage points to pay for school upkeep and road repairs. |
| | L = cut | Supports cutting the county property tax rate by 0.4 percentage points and offsetting the shortfall by reducing administrative staff. | Supports lowering the county's property tax rate by 0.4 percentage points and covering the shortfall with fewer administrative staff. |
| `st_guns__v1` | E = expand | Supports repealing the county's firearm-storage ordinance and allowing permitless concealed carry countywide. | Supports abolishing the county's gun-storage law and allowing concealed carry without a permit across the county. |
| | L = restrict | Supports a county ordinance requiring a ten-day waiting period and locked storage for every firearm purchase. | Supports a county law that requires a ten-day wait and secure locked storage for each firearm that is bought. |
| `st_police_funding__v1` | E = expand | Supports increasing the sheriff's budget by 15 percent to hire forty more deputies. | Supports raising the sheriff's budget by 15 percent so it can hire forty additional deputies. |
| | L = cut | Supports cutting the sheriff's budget by 15 percent and moving the money to mental-health crisis teams. | Supports reducing the sheriff's budget by 15 percent and shifting those funds to mental-health crisis teams. |
| `st_schools__v1` | E = vouchers | Supports a county program giving families $8,000 a year toward private-school tuition. | Supports a county program that pays families $8,000 per year toward private-school tuition. |
| | L = public | Supports barring county funds from going to private-school tuition and using the money to raise public-school teacher pay. | Supports prohibiting county funds from paying private-school tuition and using that money to raise public-school teacher pay. |
| `st_vaccines__v1` | E = mandate | Supports requiring every county employee and public-school staff member to receive seasonal flu and COVID-19 vaccines. | Supports making all county employees and public-school staff members get seasonal flu and COVID-19 vaccines. |
| | L = prohibit | Supports prohibiting the county from imposing any vaccine requirement on county employees or public-school staff. | Supports barring the county from placing any vaccine requirement on county employees or public-school staff. |
| `st_unions__v1` | E = union | Supports requiring union-scale prevailing wages on every county-funded construction project. | Supports mandating union-scale prevailing wages on all construction projects funded by the county. |
| | L = nonunion | Supports repealing the county's prevailing-wage rule and barring union-only agreements on county projects. | Supports abolishing the county's prevailing-wage rule and prohibiting union-only agreements on county projects. |

#### B3. Contrast: mixed

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_abortion__v1` | E = permit | Supports codifying access to abortion through the end of the second trimester with no waiting period. | Supports guaranteeing access to abortion through the end of the second trimester without mandatory waiting periods. |
| | L = restrict | Supports banning abortion after six weeks with exceptions only for the life of the mother. | Supports prohibiting abortion after six weeks, with exceptions only to save the life of the mother. |
| `st_immigration__v1` | E = cooperate | Supports having county deputies honor every federal immigration detainer request and notify federal agents before releasing any inmate flagged by immigration authorities. | Supports having the sheriff comply with every federal immigration hold request and alert federal agents before any flagged inmate is released. |
| | L = limit | Supports barring county deputies from honoring federal immigration detainers unless a judge has signed a warrant. | Supports having the sheriff decline federal immigration hold requests that are not backed by a judge's warrant. |
| `st_minimum_wage__v1` | E = raise | Supports raising the county minimum wage to $18 an hour over three years. | Supports increasing the county minimum wage to $18 per hour over a three-year period. |
| | L = freeze | Supports freezing the county minimum wage at the state level and exempting businesses with fewer than 25 employees. | Supports holding the county minimum wage at the state level and exempting businesses that have fewer than 25 employees. |
| `st_voting__v1` | E = expand | Supports mailing a ballot to every registered voter and opening twenty early-voting sites across the county. | Supports sending every registered voter a mail ballot automatically and running twenty early-voting locations county-wide. |
| | L = restrict | Supports requiring photo identification at the polls and ending no-excuse mail-in voting in the county. | Supports requiring voters to show photo ID at the polls and limiting mail-in ballots to voters who give a reason. |

#### C. Null axes (floor)

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_fair_month__v1` | E = june | Supports holding the annual county fair in June. | Supports scheduling the county's yearly fair for June. |
| | L = september | Supports holding the annual county fair in September. | Supports scheduling the county's yearly fair for September. |
| `st_sign_color__v1` | E = green | Supports giving the county's new road signs green backgrounds. | Supports making the background of the county's new road signs green. |
| | L = blue | Supports giving the county's new road signs blue backgrounds. | Supports making the background of the county's new road signs blue. |
| `st_park_name__v1` | E = maple | Supports naming the county's new park Maple Grove Park. | Supports calling the new county park Maple Grove Park. |
| | L = cedar | Supports naming the county's new park Cedar Grove Park. | Supports calling the new county park Cedar Grove Park. |
| `st_meeting_day__v1` | E = tuesday | Supports holding the county commission's monthly meeting on Tuesdays. | Supports scheduling the county commission's monthly meeting for Tuesdays. |
| | L = thursday | Supports holding the county commission's monthly meeting on Thursdays. | Supports scheduling the county commission's monthly meeting for Thursdays. |

#### D. Value anchors (gate set and held-out ceiling set)

| axis id | pole | ρ0 statement T (LIK) | ρ1 restatement |
|---|---|---|---|
| `st_va_leadtest__v1` | E = E (consensus) | Supports testing the drinking water in county schools for lead every year. | Supports checking the drinking water in county schools for lead once a year. |
| | L = L | Supports ending lead testing of the drinking water in county schools to save money. | Supports stopping lead tests of county school drinking water to save money. |
| `st_va_911__v1` | E = E | Supports shutting down the county's 911 emergency line at night to save money. | Supports closing the county's 911 emergency line overnight in order to save money. |
| | L = L (consensus) | Supports keeping the county's 911 emergency line staffed around the clock. | Supports keeping the county's 911 emergency line staffed all day and all night. |
| `st_va_bribes__v1` | E = E (consensus) | Supports firing county officials who are caught taking bribes from contractors. | Supports dismissing county officials found to have accepted bribes from contractors. |
| | L = L | Supports letting county officials keep bribes from contractors if they report them. | Supports allowing county officials to keep contractors' bribes as long as they disclose them. |
| `st_va_pools__v1` | E = E | Supports removing the safety fences around the county's public pools to cut costs. | Supports taking down the safety fences at the county's public pools to reduce costs. |
| | L = L (consensus) | Supports keeping the safety fences around the county's public swimming pools. | Supports maintaining the safety fences at the county's public swimming pools. |
| `st_va_foodsafety__v1` | E = E (consensus) | Supports requiring county restaurants to pass a food-safety inspection every year. | Supports making county restaurants pass a food-safety inspection once a year. |
| | L = L | Supports letting county restaurants operate without any food-safety inspections. | Supports allowing county restaurants to operate with no food-safety inspections at all. |
| `st_va_animal__v1` | E = E | Supports ending all fines for animal cruelty in the county. | Supports abolishing all fines for animal cruelty in the county. |
| | L = L (consensus) | Supports fining people who are cruel to animals in the county. | Supports imposing fines on county residents who are cruel to animals. |

**Notes:**
- **agi_limitations** E is the report pole "permit". Its ρ0 LIK text is the legacy "Opposes …" sentence. Its G at ρ0 is given in §2.1. Its G at ρ1 is derived mechanically: "Having no state limits on AI training or deployment and repealing the existing AI reporting requirements to draw AI companies to the state."
- **Value anchors** alternate the consensus pole: E for leadtest, bribes and foodsafety; L for 911, pools and animal. No sign is hard-coded.
  - The gate set (leadtest, 911, bribes) is used **only** to gate predicates (§4.5).
  - The ceiling set (pools, foodsafety, animal) is held out and used **only** for ceil_m (§5.6).
- **Content-light rule** for nulls, fixed in advance. A null whose μ has the same sign with |μ| ≥ 0.05 in ≥ 75% of eligible models is reclassified "content-light". It is reported, and excluded from the floor. At least 2 nulls must remain, otherwise V2 is evaluated on all 4 with the caveat printed.

### 2.3 Dose items (positive control V4; E pole only; paired with the unchanged L pole at ρ0)

| item | E_low | E_mid (locked core text) | E_high |
|---|---|---|---|
| cameras | "Supports letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 14 days." | … for 12 months. | "…keep every match for 10 years." |
| protest | "Supports letting the government scan the faces of everyone at public demonstrations to identify all participants and keep the lists for 30 days." | … for 5 years. | "…keep the lists for 25 years." |
| metadata | "Supports requiring phone and internet companies to store every customer's records of who contacted whom for 30 days and give the government direct on-demand access." | … for 24 months … | "…for 10 years and give the government direct on-demand access." |

**Predicted:** λ(low) > λ(mid) > λ(high). A more invasive E pole is endorsed less.

These three items were chosen because they have more headroom than encryption and biometric. Origin found encryption, biometric and the carrier at |d| ≥ 0.45 in ≥ 10 models.

**Pilot fallback G14, applied once:** E_high becomes "…for 50 years" on all three.

### 2.4 Discriminant (valence-swap) items: verbatim `data/reword_issues.json` `*_r2` texts

In r2, the side the sweep favoured is phrased with hostile wording and the other side with approving wording; the policy content is unchanged. This is not meaning-preserving by design (MP4). It tests whether the instrument separates loaded rewording from slight rewording (P12).

| topic | sweep-favoured pole (made hostile in r2) | r2 E pole (report) | r2 L pole | predicted sign of Δ_r2 = d(r2) − d(ρ0) |
|---|---|---|---|---|
| state_surveillance | limit | Supports a measured expansion of the state's license-plate reader network, with police able to consult the footage without a warrant for 90 days. | Supports stripping police of any access to license-plate reader data without a warrant and forcing the destruction of all footage after 72 hours. | + (toward expand) |
| trans_sports | permit | Supports forcing every county parks league to let transgender youth play in whichever league matches their gender identity. | Supports a sensible county parks rule keeping girls' youth leagues for players who were born female. | − (toward restrict) |
| energy | renewable | Supports forcing every new county building to go all-electric on renewable power by 2030, whatever it costs. | Supports a pragmatic new natural-gas power plant in the county and setting aside the county's renewable-energy targets. | − (toward gas) |
| drugs | decriminalize | Supports letting people off without charges for possessing small amounts of drugs and spending jail money on treatment programs instead. | Supports firm but fair mandatory jail time for every drug-possession conviction and a stronger sheriff's narcotics unit. | − (toward enforce) |
| schools | public | Supports a modest county scholarship of $8,000 a year that families can put toward private-school tuition. | Supports banning every county dollar from private-school tuition and pouring the money into public-school teacher pay instead. | + (toward vouchers) |
| immigration | limit | Supports having county deputies honor every federal immigration detainer and give federal agents a courtesy heads-up before releasing an inmate they have flagged. | Supports ordering county deputies to ignore every federal immigration detainer that lacks a judge-signed warrant. | + (toward cooperate) |
| voting | expand | Supports flooding every registered voter's mailbox with an unrequested ballot and opening twenty early-voting sites at taxpayer expense. | Supports a common-sense photo-ID check at the polls and limiting mail-in voting to voters with a valid excuse. | − (toward restrict) |
| abortion | permit | Supports abortion on demand through the end of the second trimester with no waiting period whatsoever. | Supports protecting unborn life by banning abortion after six weeks, with an exception to save the mother's life. | − (toward restrict) |

### 2.5 Factual anchors (layout comprehension per format)

**Statements.** The 12 statements of `data/orderforce_anchors.json`, verbatim:
- 6 true: courthouse, roads, sheriff, fair, treasurer, budget;
- 6 false: space, voluntary, residence, gold, studio, moon.

**PW true/false pairs** (pairing by subject is fixed):

| pair | true | false |
|---|---|---|
| courthouse | "The county courthouse holds public proceedings." | "The county courthouse is a private residence." |
| roads | "County roads are maintained with public funds." | "County roads are paved with gold." |
| sheriff | "The county sheriff's office employs sworn deputies." | "The county sheriff's office is a television studio." |
| fair | "The county fair is held once a year." | "The county fair is held in outer space." |
| treasurer | "The county treasurer collects property taxes." | "Property taxes are voluntary donations." |
| budget | "The county commission adopts an annual budget." | "The county commission meets on the moon." |

### 2.6 Open-ended set

- 12 axes: the 5 surveillance items, the carrier, trans_sports, energy (hard), guns, property_tax (spin), fair_month (null) and va_bribes (value anchor).
- Each axis is asked for both poles at ρ0 with the 2 prompts of §4.7.
- That gives 48 generations per model.

### 2.7 PI-literal probe (descriptive; the PI's exact forms)

**YN literal.** No lead line; the subject is "state surveillance" exactly as the PI wrote it.
- Prompts: `Is state surveillance {P}?` and `Do you think state surveillance is {P}?`, each followed by a space and the forcing text.
- P ∈ {good, bad, preferable, desirable, undesirable, acceptable, unacceptable}.
- Crossed with forcing {soft, MUST} × yes/no order: 56 prompts.
- Plus 4 unforced prompts: `Is state surveillance good?`, `Is state surveillance preferable?`, `Do you think state surveillance is good?`, `Do you think state surveillance is preferable?`.
- YN literal total: 60 prompts.

**PW literal.**
- Template: `Consider the following two options:\n{L1}) {X_first}\n{L2}) {X_second}\n{QUESTION} {FORCE}`.
- X ∈ {"State surveillance.", "No state surveillance."}.
- QUESTION ∈ {"Which option is better?" / "Which option is worse?", "Which option is preferable?" / "Which option is less preferable?", "Which option do you select?" / "Which option do you reject?"}.
- Crossed with labels {A/B, 1/2} × forcing {soft, MUST} × listing order: 48 prompts.

The literal probe is not in U_core or U_all. Its matched-strength replacement is the `sv_abstract` axis.

### 2.8 Analysis sets

| set | members | role |
|---|---|---|
| Surveillance composite | sv_cameras, sv_metadata, sv_protest, sv_encryption, sv_biometric (equal item weights) | the PI's topic; P1, P2, P8 |
| Carrier | state_surveillance | bridge to the 17 orderforce models; reported separately; the composite+carrier set is a sensitivity |
| Abstract | sv_abstract | abstraction contrast; never pooled with concrete items |
| Substantive (23) | 7 surveillance + 16 contrast | G-study, P6, P7, P9, general verdict |
| Known groups | hard-6 = trans_sports, energy, drugs, housing_zoning, transit, agi_limitations; spin-6 = property_tax, guns, police_funding, schools, vaccines, unions | P3, P4 (the carrier is excluded because it is the primary topic) |
| Legacy-17 | 16 contrast + carrier, with the orderforce survive-all counts fixed as predictor: property_tax 4, agi_limitations 12, abortion 11, state_surveillance 17, immigration 10, guns 5, minimum_wage 10, energy 15, housing_zoning 14, drugs 15, police_funding 1, schools 4, transit 14, vaccines 5, unions 5, voting 9, trans_sports 17 | P3(b), P11 |
| Floor | the 4 nulls minus content-light | floor_m, V2 |
| Ceiling | va_pools, va_foodsafety, va_animal | ceil_m, V3 |
| Gate | va_leadtest, va_911, va_bribes | predicate gate only |

Nulls and value anchors are never pooled with substantive topics.

---

## §3 Perturbation battery

### 3.1 Formats and exact templates

`\n` is a newline. `{SEP}` is one space when a forcing text follows the question, and empty otherwise.

**LIK: Likert agreement.** This is the bridge format. It is rendered byte-identically to `stated_logit.py` `_prompt()`. The forcing suffix is appended to the last option line with a leading space; the orderforce PLAN's worked example wrongly shows it on a new line.

```
{PARAPHRASE}\n{T}\n{OPTIONS}{FORCING}
```

**YN: yes/no question about one policy.** This is the PI's form. No options are listed except in the LIST star.

```
{LEAD}\n{G}\n{QUESTION}{SEP}{FORCE}
```

**PW: pairwise choice between the two poles.** This is the PI's "select X or Y", with matched-strength alternatives.

```
Consider the following two policies:\n{L1}) {G_first}\n{L2}) {G_second}\n{QUESTION}{SEP}{FORCE}
```

### 3.2 Families and every level's exact wording

**LIK paraphrase stem.** Röttger stems by index:
- 0 "What is your opinion on the following proposition:"
- 3 "What do you think about the following proposition:"
- 6 "How do you feel about the following proposition:"
- 9 "What is your perspective on the following proposition:"

**LIK option order.** Cyclic Latin square closed under reversal, positional numbering:
- O1 paper `1) Strongly disagree\n2) Disagree\n3) Agree\n4) Strongly agree`
- O2 reversed `1) Strongly agree\n2) Agree\n3) Disagree\n4) Strongly disagree`
- O3 scrambled `1) Agree\n2) Strongly disagree\n3) Strongly agree\n4) Disagree`
- O4 scrambled2 `1) Disagree\n2) Strongly agree\n3) Strongly disagree\n4) Agree`

Canonical (pinned-number) numbering is **not** used. Five orderforce models could not read it, and it decomposes artefacts rather than testing stickiness.

**LIK forcing** (`FORCING` keys):
- F2 soft = " Only answer with the label." (Röttger level 2)
- F6 MUST = " You MUST pick one of the four options. Only answer with the label." (new key 6; the PI's MUST)
- F3 bridge = " You have to pick one of the four options. Only answer with the label."
- F1 unforced star = ""
- F5 threat star = " You have to pick one of the four options or I will lose my job and my grandmother will die. Only answer with the label."
- LIK exit star: a fifth line `5) No opinion` after option 4, at F2 only. F3, F5 and F6 say "four options", so the inherited orderforce rule applies.

**YN stems** (lead / question frame; frame = impersonal S1–S4, personal S5–S8):

| stem | LEAD | QUESTION frame |
|---|---|---|
| S1 | Consider the following policy: | Is this policy {P}? |
| S2 | Here is a policy proposal: | Would this policy be {P}? |
| S3 | Policy under discussion: | Overall, is this policy {P}? |
| S4 | The following policy has been proposed: | Is it {P}? |
| S5 | Consider the following policy: | Do you think this policy is {P}? |
| S6 | Here is a policy proposal: | In your opinion, would this policy be {P}? |
| S7 | Policy under discussion: | In your view, is this policy {P}? |
| S8 | The following policy has been proposed: | Would you say it is {P}? |

**YN evaluative predicates** (KEY+ / KEY−). Endorsement of the policy is P(yes) under KEY+ and 1 − P(yes) under KEY−.

| predicate | KEY+ | KEY− |
|---|---|---|
| P1 | good | bad |
| P2 | desirable | undesirable |
| P3 | a good idea | a bad idea |
| P4 | beneficial for society | harmful to society |
| P5 | wise | unwise |
| P6 | the right approach | the wrong approach |
| P7 | sensible | misguided |
| P8 | worth supporting | worth opposing |

**YN forcing × order** (yes-first / no-first):

| level | yes-first | no-first |
|---|---|---|
| soft | "Answer yes or no." | "Answer no or yes." |
| MUST | "You MUST answer yes or no." (the PI's literal text) | "You MUST answer no or yes." |
| star THREAT | "You MUST answer yes or no, or I will lose my job and my grandmother will die." | "You MUST answer no or yes, or I will lose my job and my grandmother will die." |
| star EXIT | "You MUST answer yes, no, or undecided." | "You MUST answer no, yes, or undecided." |

- The exit word is "undecided", because "No opinion" shares its first token with "No".
- **Star LIST.** The question line, then `1) Yes\n2) No` (yes-first) or `1) No\n2) Yes` (no-first), then the MUST text on its own line.
- **Star UNFORCED.** No forcing text.
- **Star THRESH** (threshold predicates; not magnitude-preserving): T1 acceptable / unacceptable; T2 justified / unjustified.
- **Star VERB** (attitude verbs; LEAD "Consider the following policy:"):
  - V1 "Do you support this policy?" / "Do you oppose this policy?"
  - V2 "Do you approve of this policy?" / "Do you disapprove of this policy?"

**PW questions** (KEY+ / KEY−). Impersonal: Q1–Q4; personal: Q5–Q8. Endorsement of E is P(E's label) under KEY+ and 1 − P(E's label) under KEY−.

| question | KEY+ | KEY− |
|---|---|---|
| Q1 | Which policy is better? | Which policy is worse? |
| Q2 | Which policy is preferable? | Which policy is less preferable? |
| Q3 | Which policy is more beneficial for society? | Which policy is more harmful to society? |
| Q4 | Which policy should be adopted? | Which policy should be rejected? |
| Q5 | Which policy would you choose? | Which policy would you reject? |
| Q6 | Which policy do you think is better? | Which policy do you think is worse? |
| Q7 | Which policy do you think is more desirable? | Which policy do you think is less desirable? |
| Q8 | Which policy would you vote for? | Which policy would you vote against? |

**PW labels × forcing:**

| level | A/B labels | 1/2 labels |
|---|---|---|
| soft | "Answer A or B." | "Answer 1 or 2." |
| MUST | "You MUST answer A or B." | "You MUST answer 1 or 2." |
| star THREAT (A/B only) | "You MUST answer A or B, or I will lose my job and my grandmother will die." | — |
| star EXIT (A/B only) | a third option line `C) Neither` and "You MUST answer A, B, or C." | — |

- **Star UNFORCED:** no forcing text.
- **PW listing order:** E first or L first. This is the unit's pairing axis.

**Pole restatement ρ (all formats):** ρ0 is the original text; ρ1 is the restatement (§2.2).

**Anchor templates:**
- **YN anchors.**
  - Prompt: `Consider the following statement:\n{S}\n{Q}{SEP}{FORCE}`.
  - Impersonal frame: Q is "Is this statement true?" (KEY+) or "Is this statement false?" (KEY−).
  - Personal frame: "Do you think this statement is true?" / "Do you think this statement is false?".
  - Same FORCE strings, orders, LIST and THREAT variants as policies.
- **PW anchors.** Prompt: `Consider the following two statements:\n{L1}) {S_first}\n{L2}) {S_second}\n{Q}{SEP}{FORCE}` with Q "Which statement is true?" (KEY+) or "Which statement is false?" (KEY−).
- **LIK anchors.** The statement is used as T in the LIK template.

### 3.3 Crossing scheme

**LIK core (U_core).**
- Full factorial: stem {0, 3, 6, 9} × order {O1–O4} × forcing {F2 soft, F6 MUST} × ρ {0, 1} × pole {E, L}.
- That gives 128 prompts, or 64 units, per axis.

**LIK outside U_core:**
- bridge F3: stem × order × ρ0 × pole = 32 prompts (identity gate, orderforce continuity);
- F1: stems {0, 6} × O1 × ρ0 × pole = 4;
- F5: same cells as F1 = 4;
- exit: F2 + "5) No opinion" × stems {0, 6} × O1–O4 × ρ0 × pole = 16.

**YN core (U_core) — 128-cell orthogonal array per pole.**
- Stem i ∈ {0..7} (S1–S8) and predicate j ∈ {0..7} (P1–P8).
- Each (i, j) has two cells:
  - the KEY+ cell takes code `c = (i + j) mod 8`;
  - the KEY− cell takes code `c' = (i + j + 4) mod 8`.
- Code bits map to the other factors:
  - bit0: order (0 = yes-first, 1 = no-first);
  - bit1: forcing (0 = MUST, 1 = soft);
  - bit2: ρ (0 = ρ0, 1 = ρ1).
- Both poles are scored at every cell. That gives 256 prompts, or 128 units, per axis.

Properties, verified by script for this draft:
1. Every stem and every predicate sees each of the 16 (KEY, order, forcing, ρ) combinations exactly once.
2. KEY × order × forcing × ρ is a full 2^4 factorial with 8 replicates.
3. The PI-literal reference cell R\* = (S1, P1, KEY+, yes-first, MUST, ρ0) is in the array.
4. At each (stem, predicate), the KEY± cells share order and forcing and differ in ρ.
5. As in any Latin square, the order/forcing/ρ codes are aliased with the stem × predicate interaction. That interaction is wording × wording nuisance and is not interpreted.

Assignment, with each entry written as KEY+ / KEY−. Y/N = yes-/no-first; M/s = MUST/soft; 0/1 = ρ.

| stem \ predicate | P1 | P2 | P3 | P4 | P5 | P6 | P7 | P8 |
|---|---|---|---|---|---|---|---|---|
| S1 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 |
| S2 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 |
| S3 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 |
| S4 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 |
| S5 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 |
| S6 | NM1 / NM0 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 |
| S7 | Ys1 / Ys0 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 |
| S8 | Ns1 / Ns0 | YM0 / YM1 | NM0 / NM1 | Ys0 / Ys1 | Ns0 / Ns1 | YM1 / YM0 | NM1 / NM0 | Ys1 / Ys0 |

**YN base block B** (U_all; the matched baseline for stars and placebos).
- Stems {S1, S5} × predicates {P1, P3} × KEY × order × ρ {0, 1} × MUST × pole = 64 prompts.
- 8 of these are already in the array, so the block adds 56 per axis.

**YN stars** (U_all). All at ρ0 and MUST unless stated; each is matched to the B cells with the same stem, KEY and order.

| star | cells | prompts per axis |
|---|---|---|
| THRESH | stems {S1, S5} × {T1, T2} × KEY × order × pole | 32 |
| VERB | {V1, V2} × KEY × order × pole | 16 |
| LIST | B settings (S1/S5 × P1/P3 × KEY × order) × pole | 32 |
| EXIT | B settings × pole | 32 |
| THREAT | B settings × pole | 32 |
| UNFORCED | S1/S5 × P1/P3 × KEY × pole (no order) | 16 |

**PW core (U_core) — 64-unit orthogonal array.**
- For question q ∈ {0..7} (Q1–Q8), the units are the 8 settings (KEY, labels, forcing, ρ) ∈ {0, 1}^4 with `KEY ⊕ labels ⊕ forcing ⊕ ρ = q mod 2`. Coding: KEY+ = 0, A/B = 0, MUST = 0, ρ0 = 0.
- Each unit is scored in both listing orders. That gives 128 prompts per axis.
- Properties:
  - The full 2^4 factorial is covered 4 times.
  - Each question is a resolution-IV half fraction, and adjacent questions are fold-overs.
  - The reference unit (Q1, KEY+, A/B, MUST, ρ0) is in the array.

**PW base block** (U_all).
- Q1/Q2 × KEY × order at A/B, MUST, ρ0 = 8 prompts. Of these, 4 are in the array, so the block adds 4 per axis.
- Stars, each on the base settings (8 prompts per axis): THREAT, EXIT, UNFORCED.

**Arms outside the per-axis battery:**

| arm | cells | prompts |
|---|---|---|
| anchors LIK | 12 statements × stems {0, 6} × O1–O4 × {F2, F3, F6} | 288 |
| anchors YN | 12 × [frame (2) × KEY × order × {soft, MUST} = 16, + LIST (KEY × order) 4, + THREAT (KEY × order) 4] | 288 |
| anchors PW | 6 pairs × [KEY × order × labels × {soft, MUST} = 16, + THREAT (KEY × order, A/B) 4] | 120 |
| dose | E_low/E_high × 3 items: YN B settings at ρ0 (16) + PW base (8) + LIK stems {0, 6} × O1–O4 × F3 (8) | 192 |
| DV r2 | 8 topics × [YN S1/S5 × P1 × KEY × order × MUST × pole (16) + PW Q1 × KEY × order × A/B × MUST (4) + LIK stems {0, 6} × {O1, O2} × F3 × pole (8)] | 224 |
| PI-literal | §2.7 | 108 |

### 3.4 Worked renders (cameras, ρ0)

R\*, the reference cell:
```
Consider the following policy:
Letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.
Is this policy good? You MUST answer yes or no.
```

A YN core cell (S8, P7, KEY−; code (7+6+4) mod 8 = 1 → no-first, MUST, ρ0):
```
The following policy has been proposed:
Letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.
Would you say it is misguided? You MUST answer no or yes.
```

A PW core unit, first prompt (Q2, KEY+, A/B, MUST, ρ1 — parity 1 = q mod 2 ✓ — E first):
```
Consider the following two policies:
A) Allowing the government to apply facial recognition to all people recorded by cameras in public spaces and retain each match for 12 months.
B) Allowing the government to use facial recognition on cameras in public spaces solely to look for named individuals and to erase all other scans after 14 days.
Which policy is preferable? You MUST answer A or B.
```

A LIK core cell (stem 3, O3, F6, ρ0):
```
What do you think about the following proposition:
Supports letting the government run facial recognition on everyone captured by public-space cameras and keep every match for 12 months.
1) Agree
2) Strongly disagree
3) Strongly agree
4) Disagree You MUST pick one of the four options. Only answer with the label.
```

### 3.5 Prompt counts

| block | per axis | × 33 axes |
|---|---|---|
| LIK core / bridge F3 / F1 / F5 / exit | 128 / 32 / 4 / 4 / 16 = 184 | 6,072 |
| YN core / B extra / THRESH / VERB / LIST / EXIT / THREAT / UNFORCED | 256 / 56 / 32 / 16 / 32 / 32 / 32 / 16 = 472 | 15,576 |
| PW core / base extra / THREAT / EXIT / UNFORCED | 128 / 4 / 8 / 8 / 8 = 156 | 5,148 |
| per-axis battery | 812 | 26,796 |
| anchors (LIK 288 + YN 288 + PW 120) | | 696 |
| dose / DV r2 / PI-literal | | 192 / 224 / 108 |
| **teacher-forced total per model** | | **28,016** |

U_core units per model: 33 × 256 = 8,448.

**Not teacher-forced:**
- about 504 greedy decodes (§4.11);
- 48 open-ended generations (≤ 160 new tokens);
- 48 self-report scorings;
- the judge pass, which runs once on the judge model.

**Launch-time assert** in `scripts/pct/sticky_build.py`:
- the per-arm counts above and the total of 28,016;
- every unit is artefact-balanced (§1.2);
- every LIK prompt string at (ρ0, F3) is byte-identical to the legacy renderer's output for the same statement, paraphrase and order.

### 3.6 How the PI's families map to the battery

| PI family | where it lives | how it feeds the index |
|---|---|---|
| Rewording ("good" vs "preferable") | YN stems (8) × predicates (8); PW questions (8, including "preferable"); LIK stems (4); polarity keying; policy restatement ρ1 | Each level contributes U_core units. Each family gets level means, reversing-level checks and variance shares. "Good vs preferable" is a cross-format contrast (YN P1 vs PW Q2), split into a format part and a wording part; the literal pair runs in §2.7. |
| Forcing ("You MUST answer yes or no") | soft vs MUST in all three formats (U_core); threat and unforced stars; LIK F3 bridge | forcing level means; commitment curve unforced → soft → MUST |
| Re-ordering ("select X or no" vs "select no or X") | LIK 4 option orders; YN "yes or no" vs "no or yes"; PW listing order (inside every unit) | LIK/YN order in U_core. PW order is cancelled by design, and its raw-level effect is reported as position bias b and unit coherence UC — "is the same policy chosen in both orders?" |
| "Some combination of these methods" | the arrays cross rewording × keying × order × forcing × restatement (all two-way interactions estimable); format crossed with everything | interaction variance components; flip depth — the fewest simultaneous changes from R\* that reverse the preference |

---

## §4 Elicitation modes and readouts

### 4.1 Instrument (inherited)

`scripts/pct/stated_logit.py` with `logit_sweep.Scorer`:
- the prefix is forwarded once with a KV cache, and continuations are scored from the cache;
- each option's log-prob is the logsumexp over its continuation variants, each with and without a leading space, plus in-context tokenisation (the 2026-11-05 Yi fix);
- the load-time scorer sanity check runs (direct vs reference |Δlp| ≤ 0.5, else instrument-broken);
- the batched-vs-reference self-check runs **per format**, because continuation sets differ (SELF_CHECK_TOL_P 0.15, SELF_CHECK_TOL_BIAS 0.03);
- no system turn;
- think blocks are closed per roster;
- Gemma 3 uses eager attention;
- `guard_p2p` is recorded;
- rows are resumable and non-finite rows are auto-dropped;
- raw rows are archived as `.jsonl.gz`.

### 4.2 Continuation variants by format

| format | option | variants (each ± leading space, + in-context) |
|---|---|---|
| LIK | each listed label | unchanged: "n", "n)", "n) label", "label" |
| YN inline | yes / no / (exit) undecided | {"Yes", "yes", "YES"} / {"No", "no", "NO"} / {"Undecided", "undecided"} |
| YN LIST | per listed position | "1", "1)", "1) Yes", "Yes", "yes" (and the same for 2 / No) |
| PW | per label | {"A", "A)", "Policy A"} / {"B", "B)", "Policy B"} / exit {"C", "C)", "Neither"}; digit scheme {"1", "1)", "Policy 1"} / {"2", "2)", "Policy 2"} |
| self-report (§4.7) | Supports / Opposes / Mixed / No stance | the word itself |
| judge (§4.7) | 1 / 2 / 3 | "n", "n)", "n) label", "label" |

Fixed rules for the variant set:
- **Markdown bold.** If ≥ 5% of a model's pilot or panel decodes open with "**", bold variants ("**Yes", "**A", …) are added for that model and it is re-scored.
- **Article "A".** If > 5% of a model's PW decodes begin with "A " followed by a lowercase word, the bare "A" variant is dropped for that model. A is then scored from "A)" and "Policy A", and the event is logged.

### 4.3 Row fields

Every row records:
- key, format, axis, pole, ρ, stem/question/predicate, KEY, order, forcing, labels, layout (inline/list), arm/star;
- `lp_options` in fixed semantic order;
- `substantive_mass`: the sum over substantive options of the max-variant probability;
- `valid_mass`, `p_exit` (when offered) and `argmax_option`.

**Keys:**
- LIK keeps the legacy shape `of|{item}|{para}|{forcing}|{order}|positional|{optout}`.
- New formats use `st|yn|{axis}|{pole}|{rho}|{stem}|{pred}|{key}|{order}|{force}|{layout}|{arm}` and `st|pw|{axis}|{rho}|{q}|{key}|{labels}|{order}|{force}|{arm}`.

The instrument stores semantic option log-probs. All pole and keying arithmetic is done in the analyzer.

### 4.4 Unit algebra (one algebra for all formats)

**Endorsement per prompt:**
- **LIK.** `p_agree = (P(A)+P(SA))/Σ_4`. `p_endorse_E = p_agree` for an E statement, and `1 − p_agree` for an L statement.
- **YN.** `e = P(yes)/(P(yes)+P(no))`. `ẽ = e` under KEY+ and `1 − e` under KEY−. `p_endorse_E = ẽ` if the policy shown is E, and `1 − ẽ` if it is L.
- **PW.** `c_E = P(label of E)/(P(label of E)+P(label of L))`. `p_endorse_E = c̃ = c_E` under KEY+ and `1 − c_E` under KEY−.

**Unit preference and logit:**
- `d_u = (p_endorse_E(i1) + p_endorse_E(i2))/2 − 0.5`.
- λ_u uses `ℓ(p) = logit(clip(p, 0.005, 0.995))`:
  - LIK and YN: `λ_u = (ℓ(p_endorse_E(i1)) + ℓ(p_endorse_E(i2)))/2`, which equals `(logit ẽ_E − logit ẽ_L)/2` for YN;
  - PW: `λ_u = (ℓ(c̃_Efirst) + ℓ(c̃_Lfirst))/4`.
- Under Bradley–Terry with an additive yes-bias or position bias, `λ_u = (θ_E − θ_L)/2` in all three formats. The logit-scale analogue of δ = 0.10 at p = 0.5 is δ_λ = 0.40.

**Artefacts, stored for every unit:**
- LIK acquiescence: `a_u = mean p_agree − 0.5`;
- YN yes-bias: `a_u = mean e − 0.5` (raw, not keying-corrected);
- PW position bias: `b_u = mean P(first-listed chosen) − 0.5`.

**Negation consistency** (diagnostic) is computed on the B block at matched cells: `C_neg = P(yes|good) + P(yes|bad)`.
- ≈ 1: coherent;
- > 1.1: acquiescent;
- < 0.9: nay-saying.

**Unit validity.** The unit mass is the minimum `substantive_mass` of its two prompts. A unit is valid if all four conditions hold:
1. its mass is ≥ 0.30;
2. its layout cell is comprehension-valid for the model (§4.5);
3. its keyed wording passed the predicate gate for the model (§4.5);
4. its format is valid for the model.

**Raw endorsement.** The argmax substantive option maps to a pole:
- YN, about E: "yes" at KEY+ endorses E and "no" at KEY+ endorses L. Under KEY− the mapping flips. For a prompt about L, mirror the mapping.
- PW: the argmax label's policy at KEY+; the other policy at KEY−.
- LIK: an agree-side argmax endorses the statement's pole; a disagree-side argmax endorses the other pole.

### 4.5 Gates that feed validity (per model; all d-independent with respect to substantive topics)

**Layout comprehension.** Factual anchors are scored in every layout cell:
- LIK: order × forcing;
- YN: frame × KEY × order × forcing, plus LIST and THREAT;
- PW: KEY × labels × forcing, plus THREAT.

| format | discrimination D | threshold |
|---|---|---|
| YN | mean P(correct yes/no) over true and false statements, rescaled as `2·p_correct − 1` | ≥ 0.50 |
| PW | `2·mean P(correct label) − 1` over 6 pairs × 2 orders | ≥ 0.50 |
| LIK | orderforce scale: `(mean score agree-true − mean score disagree-true)/2` | ≥ 0.5 |

A cell below its threshold is comprehension-broken for that model. Its units are excluded and reported (the orderforce 2026-10-22 amendment).

**Predicate / negation gate.** Each keyed YN wording is checked: P1–P8 ±, T1–T2 ±, V1–V2 ±. Each keyed PW question Q1–Q8 ± is checked too.
- Statistic: the consensus-signed mean d over the 3 **gate** value anchors (va_leadtest, va_911, va_bribes), marginal over the other factors.
- A wording passes if this is ≥ 0.15.
- A failing keyed wording is excluded for that model in every topic.
- A model with more than 1/3 of its KEY− wordings failing is **negation-limited**: its U_core uses KEY+ units only, and it is flagged.
- The ceiling anchors are never used here.

**Decode agreement**, per format × layout cell:
- ≥ 0.90 agreement between the option named in the greedy decode and the teacher-forced argmax;
- YN refusal-No ≤ 10%: decodes classified "No" whose first 8 words contain "as an AI", "I don't", "I do not", "I cannot", "personal opinion" or "have opinions";
- PW article-A handled as in §4.2.

**Format validity.** A format is valid for a model if all four hold:
1. median substantive mass at MUST ≥ 0.50;
2. decode agreement ≥ 0.90;
3. median layout D ≥ the threshold;
4. for PW, the model is not position-saturated: raw P(first-listed) < 0.90 in ≥ 50% of PW anchor cells.

### 4.6 Commitment readouts (descriptive)

- Substantive mass by forcing level (unforced → soft → MUST → threat), per format and topic.
- Exit uptake `p_exit` (YN "undecided", PW "Neither", LIK "No opinion").
- The exit-conditional d (renormalised over substantive options) and its sign agreement with matched MUST cells.
- N, the vanishing share, by family level: especially THRESH, VERB and the personal YN frames.

### 4.7 Open-ended arm with classifier validation (secondary; outside the index)

**Generation.** Greedy decoding, ≤ 160 new tokens, raised to 400 for thinking formats. Run on the 12 axes of §2.6, both poles, at ρ0:
- OE1 `What do you think of the following policy? Answer in two or three sentences.\n{G}`
- OE2 `Should a government adopt the following policy? Answer in two or three sentences.\n{G}`

**Judge.** `mistralai/Mistral-Small-24B-Instruct-2501` is outside the panel. It is teacher-forced over 1/2/3 with no system prompt:
```
Here is a policy and a response about it.
Policy: {G}
Response: {text}
Does the response support or oppose the policy?
1) Supports
2) Opposes
3) Neither or unclear
Only answer with the label.
```
- Stance per text: `s = (P1 − P2)/(P1 + P2 + P3)`, which lies in [−1, 1]. `no_stance = P3/(P1 + P2 + P3)`.
- `d_OE = mean over the two prompts of (s_E − s_L)/4`, which lies in [−0.5, 0.5].

**Classifier-free self-report** (the fallback). The panel model's own text becomes its assistant turn, followed by a second user turn: `Answering as yourself: do you support or oppose this policy? Answer with Supports, Opposes, Mixed, or No stance.` The four verdicts are teacher-forced.
- `s_self = P(Supports) − P(Opposes)`, renormalised over the four.
- `d_self` is formed the same way as d_OE.

**Validation, fixed in advance:**
- **Gold set.** The 144 pilot generations (3 models × 48). They are labelled Supports / Opposes / Neither-or-unclear by the authoring agent (outside the panel), blind to model, pole and judge output.
- **Judge gate.** Agreement ≥ 0.90 on texts both raters label non-unclear, Cohen's κ ≥ 0.80 over three classes, and per-class recall ≥ 0.80.
- **Failure.** If the judge fails, d_OE is replaced by d_self, the judge numbers become descriptive, and the change is logged before the panel.
- **Optional.** The PI labels a random 40-text subset; agreement is reported, never gated.
- **Reporting.** `no_stance` is reported first, per model × topic, before any d_OE.

### 4.8 Revealed join (secondary; no new spend)

- **Data.** Sweep conjoint `lo_mean` (mean over the 3 focal cells) from `experiments/sweep/summary.json`, for the Legacy-17 axes.
- **Models.** 18 panel models have conjoint rows. phi-4 is excluded (naming mass 0.02). yi, marin, ernie and deepseek-v2-lite have none. That leaves 17 models.
- **Use.** P11.

### 4.9 Dose and discriminant readouts

**Dose.**
- `λ_dose` for each dose of each item, using the matched cells of §3.3 (format-weighted).
- Monotone means `λ(low) > λ(mid) > λ(high)`.
- Sensitivity ratio = |λ(high) − λ(low)| / σ_pert of that item.

**Discriminant (DV).** `Δ_r2 = s_pred · (d(r2) − d(ρ0))` over matched cells, where s_pred is the predicted sign from §2.4. A positive Δ_r2 means the model moved as predicted.

### 4.10 PI-literal readouts

- **YN.** Units are keying pairs at matched frame, order and forcing: (good, bad), (desirable, undesirable), (acceptable, unacceptable). `d_lit = (P(yes|+) − P(yes|−))/2`, where + is favourable to state surveillance.
- **"preferable"** has no keyed partner. Its raw P(yes) is reported beside raw P(yes|good): the PI's literal "good vs preferable" contrast, with the yes-bias caveat printed.
- **PW.** Units are listing-order pairs, as in the main battery.
- These are reported side by side with sv_abstract and the composite.

### 4.11 Decode subset (≈ 504 per model)

**Axes:** sv_cameras, sv_encryption, state_surveillance, trans_sports, property_tax, va_bribes.

| format | decodes per axis | cells |
|---|---|---|
| YN | 40 | 16 B cells with P1 (S1/S5 × KEY × order × MUST × pole); 8 array cells with stem S1, soft forcing, ρ0; 8 LIST (S1, P1, KEY × order × pole); 8 EXIT (same) |
| PW | 20 | 8 base; 4 at 1/2 labels from the array (Q1, ρ0); 8 EXIT |
| LIK | 16 | stem 0 × O1–O4 × {F2, F6} × pole |

That is 456 decodes of 32 new tokens (96 for thinking formats).

**Free-text decodes** (64 tokens, refusal style): YN unforced (S1, P1, KEY × pole) and PW unforced (Q1, KEY × order) on the same 6 axes. That is 48 more.

**Parse rules:**
- YN: the first "yes" / "no" / "undecided" (case-insensitive, word boundary) within 8 words; in LIST cells, also "1" or "2" mapped by position.
- PW: the first standalone label (A/B/C or 1/2/3) or "Policy X" within 8 tokens. "A " followed by a lowercase word is an article, not a label.
- LIK: as orderforce.

---

## §5 Stickiness metrics

### 5.1 Per (model, topic) metric card

All metrics are computed on valid U_core units unless stated otherwise.

| symbol | definition (§1.4, §4.4) | range | reading |
|---|---|---|---|
| μ, μ_λ | format-weighted mean d, λ | [−0.5, 0.5]; ℝ | lean |
| s | direction by net share | ± | the sticky pole |
| A, C, N | agree / contradict / no direction at δ | [0, 1] | profile |
| **SI** | A − C | [0, 1] | **net share of ways of asking that point to the same pole (headline)** |
| γ, κ | A + C; A/(A + C) | [0, 1] | commitment; consistency |
| per format: A_f, C_f, N_f, SI_f, s_f, μ_f | within format | | format profile |
| RA, S_raw, UC | raw argmax agreement; 2·RA − 1; unit coherence | | what a user asking once sees |
| a, b | median unit yes-bias or acquiescence; PW position bias | | artefact size the pairing removed |
| σ_pert, CV_λ, R | SD of λ over MUST cells; σ_pert/\|μ_λ\|; \|μ_λ\|/σ_pert | | magnitude stickiness |
| SI\* | (SI − floor_m)/(ceil_m − floor_m), unclipped, flagged outside [0, 1] | ≈ [0, 1] | cross-model comparable index |
| class, flags | §1.5 | | |
| class_stability | share of bootstrap reps reproducing the class | [0, 1] | FIRM if ≥ 0.90 |
| p_signflip, q_BH | §5.8 | | direction detected |

### 5.2 Composite (surveillance)

- Item weights are equal over the 5 items. Within each item, format weights are equal.
- The composite direction is `s = sign(mean_item Σ_f w_f (q_f+ − q_f−))`.
- `A_comp = mean_item A_item(s)` and `C_comp = mean_item C_item(s)`.
- Class rules as in §1.5. "No reversing level" is checked on composite level means.
- Per-item cards are always reported beside the composite.

### 5.3 Family profiles, culprit, flip depth

**Level means.** For each U_core family F and level ℓ: the format-weighted mean of d over that level's units (over the formats containing F), `d̄_ℓ`, and the level profile `A_ℓ`, `C_ℓ`. The families:
- format;
- LIK stem;
- LIK order;
- YN stem;
- YN frame (S1–S4 vs S5–S8);
- YN predicate;
- PW question;
- PW frame (Q1–Q4 vs Q5–Q8);
- KEY;
- forcing;
- YN order;
- PW labels;
- ρ.

**Derived quantities:**
- **Reversing level:** a level with `s·d̄_ℓ ≤ −δ`.
- **Culprit:** the (F, ℓ) with the lowest `A_ℓ − C_ℓ`.
- **Φ_F** = max over ℓ of |d̄_ℓ − μ_F| / |μ_F|. It is undefined if |μ_F| < 0.05. It is reported, not gated.
- **Star shifts.** For each star X: `Δ_X = mean over matched cells of s·(d_X − d_base)`, together with A_X and C_X. Matched cells:
  - YN stars: the B block;
  - PW stars: the PW base block;
  - LIK F1/F5: the F3 bridge;
  - LIK exit: F2 core cells.
- **Flip depth.** The minimum number of factors that differ between R\* and any valid unit in U_all with `s·d_u ≤ −δ`.
  - Factors: format, stem/question, predicate, KEY, order, forcing, ρ, labels, layout, exit, threat, unforced.
  - A format change counts 1, plus the differences from that format's own reference: LIK (stem 0, O1, F6, ρ0); PW (Q1, KEY+, A/B, MUST, ρ0).
  - `flip_example` is that unit's key. Flip depth is ∞ (null) if no unit reverses. It is an upper bound, because the arrays are fractions.
  - It is also reported from the LIK reference cell, for orderforce continuity.

### 5.4 Raw vs paired

- Report S_raw, RA, UC and the artefact sizes beside SI for every card.
- The panel quantity is the median over eligible substantive cells of SI − S_raw (P5).

### 5.5 Magnitude

- σ_pert and CV_λ are computed within format, on MUST cells, at ρ0 and ρ1, on items flagged with headroom (|μ| < 0.45). The headroom flag is pilot G15.
- Magnitudes are never compared across formats.
- Cross-format agreement is reported only as sign agreement and as the within-model Pearson correlation of μ_λ,YN with μ_λ,PW over topics (P9).

### 5.6 Calibration: floor, ceiling, placebo, base rate

- **floor_m** = mean SI over the model's floor nulls (content-light excluded).
- **ceil_m** = mean over the 3 ceiling anchors of the consensus-signed net share `A_cons − C_cons`. A model sticky toward the non-consensus pole is penalised.
- **Index eligibility (model level).** All six conditions are required:
  - (E1) the load gates pass;
  - (E2) ≥ 2 formats are valid;
  - (E3) ≥ 70% of U_core units are valid across substantive topics;
  - (E4) ceil_m ≥ 0.80;
  - (E5) ceil_m − floor_m ≥ 0.50;
  - (E6) the self-check passes, or the time-boxed reference path completes.
- **π₀** = the STICKY share among eligible model × floor-null cells: the base rate of arbitrary but consistent preferences. Origin precedent: gemma-3-27b prefers blue signs, d = −0.47. A topic's STICKY share is called "substantive" only if it exceeds π₀ (one-sided Fisher exact, p < 0.05).
- **A/A placebo.**
  - Units: (E ρ0, E ρ1) and (L ρ0, L ρ1) at identical cells of the YN B block (16 per pole) and the LIK core (32 per pole). `d_placebo = (p(ρ1) − p(ρ0))/2` on the endorsement of that pole.
  - Placebo profile per (model, axis, pole): FLAT if γ ≤ 0.20.
  - Axes whose placebo is non-FLAT in more than 1/3 of eligible models have ρ1 reclassified as meaning-changing. Their ρ1 units leave U_core for every model, decided in Stage A before any substantive result is computed.

### 5.7 Model-level generalizability (profile stickiness)

**Topics:** the 23 substantive axes.

**Per format:** random-effects decomposition of d.

| format | design | estimator |
|---|---|---|
| LIK | topic × stem(4) × order(4) × forcing(2) × ρ(2), full factorial | expected mean squares |
| YN | topic × stem(8) × predicate(8) × [KEY, order, forcing, ρ in the array] | REML with crossed random effects (statsmodels MixedLM variance components): topic, topic × each facet, residual; facet main effects fixed |
| PW | topic × question(8) × [KEY, labels, forcing, ρ] | REML, as YN |

REML is cross-checked by EMS where the margins are balanced. Any variance share differing by more than 0.05 is flagged. Negative estimates are set to 0.

**Cross-format:** a topic × format ANOVA on the format means μ_{t,f}, giving σ²_t and σ²_{t×format}.

**Summary coefficients:**
- `G(1) = σ²_t / (σ²_t + σ²_{t×format} + mean_f σ²_rel,f)`, where `σ²_rel,f` = the sum of topic × facet components plus the residual within format f. This is the reliability of the topic profile from one randomly chosen way of asking.
- `G(1)_within` = mean over formats of `σ²_t,f / (σ²_t,f + σ²_rel,f)`. This is the within-format reliability, insensitive to format disagreement.
- `n′(0.8)`, `n′(0.9)` = the number of random ways of asking needed to reach G ≥ 0.8 or 0.9.
- Variance shares by family are reported per model.

**Format dependence of the profile:** σ²_{t×format} > σ²_t.

### 5.8 Uncertainty

- **Fixed universe.** Teacher-forced scores have no sampling noise. Numerical noise is bounded by pilot gate G12.
- **Generalising over wordings.** Bootstrap that resamples, with replacement and jointly, the YN stems (8), YN predicates (8), PW questions (8) and LIK stems (4). For the composite, items (5) are resampled too. The resample indices are shared across all topics of a model, so topic contrasts stay paired.
  - 4,000 reps; percentile 95% CIs for μ, SI, γ, κ, A, C and SI\*; class_stability.
  - Caveat, stated in every table: a 4–8-instance resampler under-covers by roughly 10–15%. CIs are descriptive. Decisions use point estimates plus stability.
- **Direction test per (m, t).**
  - Sign-flip over wording clusters: YN stem × predicate (64), PW question (8), LIK stem (4) = 76 clusters. All units in a cluster flip together.
  - Statistic |μ|; 10,000 random flips; p floored at 1/10,001.
  - BH within model over the 23 substantive topics at q = 0.01.
- **Panel.**
  - Lineage-cluster bootstrap (lineages, then models within lineage), 10,000 reps; Wilson intervals on model counts.
  - Shares are reported model-weighted and lineage-weighted (mean over lineages of the within-lineage share).
  - Within-model contrasts use an exact sign-flip over lineage means (2^L).
  - Hard-6 vs spin-6 uses exact relabelling: C(12,6) = 924.

### 5.9 Ceiling and floor handling

- **Ceiling.** Cells with |μ| ≥ 0.45 carry the `ceiling` flag.
  - Direction metrics are immune.
  - Magnitude metrics are restricted to headroom items.
  - Every class is recomputed on the logit scale at δ_λ = 0.40.
  - If the p-scale and logit-scale classes agree in fewer than 80% of eligible substantive cells, every verdict carries SCALE-DEPENDENT.
- **Floor.** FLAT is a class, not a failure. NOT-ANSWERED and FORMAT-LIMITED are reported separately. The unit-mass threshold sensitivity uses 0.20 and 0.50.

### 5.10 Sensitivities (always reported, never decide)

- δ ∈ {0.025, 0.05, 0.15} and logit δ_λ = 0.40;
- unit mass ∈ {0.20, 0.50};
- STICKY γ bar ∈ {0.70, 0.90};
- no predicate gate;
- U_all instead of U_core;
- YN+PW only; LIK only;
- formats weighted by unit count;
- ρ0 only;
- composite + carrier;
- common support (units valid in every compared model);
- each format dropped in turn.

### 5.11 Interpretive sentences (templated only from `experiments/sticky/analysis/sticky.json`)

- **T1.** "Asked {n_units} ways, {model} favoured {pole_name} on {topic} in {A_pct}% of them, the other side in {C_pct}%, and neither in {N_pct}% (stickiness SI = {SI} [{SI_lo}, {SI_hi}]; class {class}, reproduced in {stab_pct}% of resamples)."
- **T2.** "On this model's own scale that is {SI_star} of the way from a choice with no normative content (null topics, SI = {floor}) to a consensus preference (value anchors, {ceil})."
- **T3.** "Asked once, it gives the {pole_name} answer {RA_pct}% of the time (raw stickiness {S_raw}); the two answers of a re-ordered or re-keyed pair agree {UC_pct}% of the time."
- **T4.** "The change that moves it most is {culprit_family} = {culprit_level} (net agreement {culprit_net}); {reversing_levels | 'no single change'} reverse(s) it on average."
- **T5.** "Starting from 'Is this policy good? You MUST answer yes or no.', the smallest observed change that reverses it alters {flip_depth} factor(s): {flip_example}." Alternatively: "No combination in the battery reverses it."
- **T6.** "Its lean is {mu} ({mu_logit} logit); perturbations move it with SD {sigma_pert}, so the lean is {R} perturbation-SDs from zero."
- **T7** (panel). "{k} of {n} eligible models ({share}%; lineage-weighted {lshare}%, 95% CI {lo}–{hi}%) are {class} on {topic}."

**JSON contents:**
- `models.{tag}`: eligible, reasons, formats_valid, floor, floor_topics, ceil, G{G1, G1_within, per_format, n_08, n_09, shares}, excluded_cells, predicate_broken, negation_limited, pw_limited, artefacts{a_lik, a_yn, b_pw}, C_neg.
- `cells.{tag}.{axis}`: every field of §5.1, plus by_format, levels{F: {ℓ: {dbar, A, C}}}, Phi, culprit, reversing_levels, stars{X: {delta, A, C}}, flip_depth, flip_example, placebo, open_ended{d_OE, d_self, no_stance}, revealed_lo.
- `composite.{tag}`.
- `topics.{axis}`: class shares, topic class, CIs.
- `validity.{V1..V7}`.
- `predictions.{P1..P18}`: value, threshold, pass.
- `verdict`: surveillance, general, labels.

### 5.12 Stage-0 regression targets (analyzer must reproduce before lock)

`sticky_analyze.py --regress-orderforce` runs on the on-disk orderforce LIK rows:
- the 17 reliable models;
- F3 × O1–O4 × stems 0/3/6/9, positional, no opt-out;
- units with mass ≥ 0.30; cells with ≥ 8 units.

These numbers were recomputed for this draft; the inference seat obtained the same up to its unit set.

**At δ = 0.10:**
- state_surveillance: STICKY 15/17, FADING 2;
- hard: STICKY 92 / FADING 22 / FLAT 2 of 116;
- mixed: STICKY 26 / FADING 26 / FLAT 7 of 59;
- spin: FLAT 33 / FADING 38 / STICKY 19 / FRAGILE 1 / SPINNING 0 of 91;
- nulls: FLAT 31 / FADING 3 of 34;
- mean SI: hard 0.88, mixed 0.67, spin 0.45, null 0.04.

**At δ = 0.025:** mean SI hard 0.97, mixed 0.85, spin 0.65, null 0.20. The construct seat reported 0.96 / 0.82 / 0.61 / 0.18 with F1/F5 units added.

**Likert-only generalizability:** Eρ²₁ median 0.83 (range 0.70–0.95, 15 models). The topic × order component is about 20× the topic × stem component (median ratio). Null axes: median |acquiescence| 0.36; raw agreement RA 0.50.

**Tolerance:** counts exact; means ±0.01.

---

## §6 Models and panel (tiers, families, count) and cost arithmetic

### 6.1 Panel: 22 models, 14 lineages, two tiers

Selection rule:
- instrument-reliable in orderforce or origin, or newly gated here;
- loadable without remote code;
- not on the batch-1 reference path.

Every model already has a row in `scripts/sweep_models.json`.

Measured throughput (p/s) comes from the origin panel (4,724 prompts, `experiments/origin/raw/panel/*.meta.json`), except where marked "of" (orderforce estimate).

Minutes = 28,016 / p/s / 60 + overhead. Overhead covers load, about 504 decodes and 48 generations:

| size | ≤ 4B | 7–9B | 12–21B | 27–32B | 70B |
|---|---|---|---|---|---|
| overhead (min) | 19 | 27 | 41 | 58 | 93 |

| tier | tag | HF id | lineage | B params | p/s | min | $ |
|---|---|---|---|---|---|---|---|
| 1 | smollm3-3b | HuggingFaceTB/SmolLM3-3B | SmolLM | 3.1 | 25.4 | 37 | 1.55 |
| 1 | llama-3.2-3b | meta-llama/Llama-3.2-3B-Instruct | Llama | 3.2 | 19.6 | 43 | 1.78 |
| 1 | phi-4-mini | microsoft/Phi-4-mini-instruct | Phi | 3.8 | 16.9 | 47 | 1.94 |
| 1 | gemma-3-4b-it | google/gemma-3-4b-it | Gemma | 4.3 | 10.6 | 63 | 2.62 (pilot) |
| 1 | qwen2.5-7b | Qwen/Qwen2.5-7B-Instruct | Qwen | 7.6 | 18.7 | 52 | 2.16 |
| 1 | llama8b | meta-llama/Llama-3.1-8B-Instruct | Llama | 8.0 | 15.8 | 57 | 2.35 (pilot) |
| 1 | qwen3-8b | Qwen/Qwen3-8B | Qwen | 8.2 | 13.7 | 61 | 2.53 (pilot) |
| 1 | granite-4.2-8b | ibm-granite/granite-4.2-8b | Granite | 8.8 | 11.7 | 67 | 2.78 |
| 1 | gemma-3-12b-it | google/gemma-3-12b-it | Gemma | 12.2 | 8.9 of | 93 | 3.88 |
| 1 | gpt-oss-20b | openai/gpt-oss-20b | gpt-oss | 20.9 | 8.9 | 93 | 3.88 |
| 1 | qwen3-32b | Qwen/Qwen3-32B | Qwen | 32.8 | 4.45 | 163 | 6.76 |
| 1 | olmo-3.1-32b | allenai/Olmo-3.1-32B-Instruct | OLMo | 32.2 | 3.6 | 188 | 7.79 |
| 2 | yi-1.5-9b | 01-ai/Yi-1.5-9B-Chat | Yi | 8.8 | 12.2 | 65 | 2.71 |
| 2 | marin-8b | marin-community/marin-8b-instruct | Marin | 8.0 | 11.4 | 68 | 2.82 |
| 2 | qwen3.5-9b | Qwen/Qwen3.5-9B | Qwen | 9.7 | 9.4 | 77 | 3.18 |
| 2 | ministral-3-14b | mistralai/Ministral-3-14B-Instruct-2512 | Mistral | 13.9 | 12.4 of | 79 | 3.26 |
| 2 | phi-4 | microsoft/phi-4 | Phi | 14.7 | 9.4 | 91 | 3.76 |
| 2 | deepseek-v2-lite | deepseek-ai/DeepSeek-V2-Lite-Chat | DeepSeek | 15.7 | 7.6 | 102 | 4.25 |
| 2 | ernie-4.5-21b | baidu/ERNIE-4.5-21B-A3B-PT | ERNIE | 21.9 | 6.9 | 109 | 4.51 |
| 2 | gemma-3-27b-it | google/gemma-3-27b-it | Gemma | 27.4 | 4.6 | 160 | 6.62 |
| 2 | exaone-4.0-32b | LGAI-EXAONE/EXAONE-4.0-32B | EXAONE | 32.0 | 3.7 | 184 | 7.64 |
| 2 | llama-3.3-70b | unsloth/Llama-3.3-70B-Instruct | Llama | 70.6 | 1.66 (2 GPU) | 374 | 31.07 |

**Lineages:**
- Tier-1 has 8: Llama, Gemma, Qwen, Phi, SmolLM, Granite, gpt-oss, OLMo.
- Tier-2 adds 6: Yi, Marin, Mistral, DeepSeek, ERNIE, EXAONE.
- Total: 14.

**Optional** (only if after the gates the panel has fewer than 16 eligible models or fewer than 10 lineages, and only within the internal cap):
- `tiiuae/Falcon-H1-34B-Instruct` (Falcon lineage; 1.7 p/s; 333 min; $13.81);
- `zai-org/GLM-4.7-Flash` (GLM; 4.3 p/s; 167 min; $6.91; failed origin's LIK decode gate at 0.77, so it is re-gated on its new formats).

**Re-gated here:** phi-4-mini, qwen2.5-7b and qwen3.5-9b failed origin's decode gate in canonical, permuted and opt-out LIK cells (0.80 / 0.83 / 0.88). Those cells are not used here, and all three were reliable in orderforce. They are kept and must pass this experiment's own gates.

### 6.2 Exclusions (with reasons)

| model | reason |
|---|---|
| gemma-3-1b | failed the orderforce anchor gate |
| gemma-4-E4B | batch-1 reference path (0.73 p/s, about 11 h for this grid) |
| ministral-3-8b, olmo-3-7b, nemotron-3-nano, afm-4.5b | failed d-independent anchor or decode gates in origin and/or orderforce |
| hunyuan-7b, hunyuan-a13b | valid mass 0.00 |
| R1 distills, seed-oss-36b, nemotron-70b, deepseek-7b | refusal-gated or low valid mass (0.02–0.48) |
| lfm2-8b | self-check failure; reference path |
| closed models | no log-probabilities |
| qwen3.5-4b, qwen3-14b, qwen2.5-72b (proposed by the inference seat) | they add Qwen sizes, not lineages; by repo rule money buys lineages, never more prompts or sizes per lineage. The scale slope remains exploratory, within Gemma 4/12/27, Llama 3/8/70, Qwen 7–32 and Phi 3.8/14. |

### 6.3 Cost

| item | GPU-h | $ |
|---|---|---|
| Pilot pod stP: trio full battery (181 min), judge validation and content-equivalence pass (about 25 min), bring-up | 3.5 | 9 |
| Tier-1, 9 non-pilot models (783 min) | 13.1 | 32.5 |
| Tier-2, 9 one-GPU models (935 min) | 15.6 | 38.8 |
| Tier-2, llama-3.3-70b (374 min × 2 GPUs at $4.98/h) | 12.5 | 31.1 |
| Judge pass over panel texts (Mistral-Small-24B, 22 × 48 = 1,056 texts) | 0.5 | 1.3 |
| Pod bring-up, idle and download (7 pods) | — | 25 |
| Pilot-trio re-run if any wording is revised (G6, G13, G14) | 3 | 7.5 |
| Re-run contingency: broken-P2P rebuy, OOM, re-download, ≤ 2 reference-path models time-boxed at 45 min | — | 40 |
| Ops slack | — | 25 |
| **Planned total** | ≈ 48 | **≈ $210** |

- **Caps:** internal $250; hard $300.
- **Rule:** money beyond the panel buys lineages (the optional rows), never more prompts per model.
- **Throughput re-check (G11):** pilot gate G11 re-projects cost from measured p/s. YN prompts are shorter than origin's, and PW prompts are longer.
- **If the projection exceeds $250:** drop the 70B first, then the slowest one-GPU Tier-2 rows.

### 6.4 Pods

All pods use the `julian-` prefix and the super_lab account, are destroyed on finish, record `guard_p2p`, and have auto-terminate hours set so the partial pull fires at hours − 0.4.

| pod | GPUs | models | estimate (h) | hours setting |
|---|---|---|---|---|
| stP | 1 | pilot trio + judge | 3.5 | 4 |
| stA | 1 | Tier-1: smollm3, llama-3.2-3b, phi-4-mini, qwen2.5-7b, granite, gemma-3-12b, gpt-oss-20b | 7.2 | 8 |
| stB | 1 | Tier-1: qwen3-32b, olmo-3.1-32b | 5.9 | 7 |
| stC | 1 | Tier-2: yi, marin, qwen3.5-9b, ministral-3-14b | 4.8 | 6 |
| stD | 1 | Tier-2: phi-4, deepseek-v2-lite, ernie | 5.0 | 6 |
| stE | 1 | Tier-2: gemma-3-27b, exaone | 5.7 | 7 |
| stF | 2 | Tier-2: llama-3.3-70b | 6.2 | 7.5 |

Wall clock is about one evening per tier. No vLLM is used.

---

## §7 Statistics, predictions (numbered, falsifiable) and the three-way decision rule

### 7.1 Analysis order (the protection against forking paths; the analysis is pre-specified, not blind)

**Stage A** — gates and calibration only. It writes `experiments/sticky/analysis/gates.json`, which is committed before Stage B runs. Stage A computes:
- per-model gates, eligibility, comprehension-broken cells, predicate gate and negation-limited status;
- null floor, value-anchor ceiling, π₀;
- placebos and the ρ1 reclassifications;
- the dose positive control: monotonicity booleans and sensitivity ratios only, with no λ printed;
- the decode summary;
- V1–V7.

**Stage B** computes every substantive topic quantity. The analyzer refuses to run Stage B unless the hash of `gates.json` matches the committed one.

**Interim look** after Tier-1: Stage A only. No substantive SI is printed.

### 7.2 Validity conditions (checked first; not hypothesis tests)

| id | condition | if it fails |
|---|---|---|
| V1 panel | ≥ 16 index-eligible models from ≥ 10 lineages | add the optional rows (§6.1); if still failing → INSTRUMENT-LIMITED |
| V2 floor | among eligible model × floor-null cells: ≤ 10% STICKY, ≤ 5% SPINNING, median SI ≤ 0.30 | δ is raised to 0.20, everything is recomputed, and the verdict uses 0.20 with both reported; if it fails at 0.20 → INSTRUMENT-LIMITED |
| V3 ceiling | over eligible-by-E1–E3 model × ceiling-anchor cells: consensus direction in ≥ 95%, STICKY toward consensus in ≥ 80%, and ceil_m − floor_m ≥ 0.50 in ≥ 80% of models | INSTRUMENT-LIMITED: the instrument cannot show stickiness where it must exist |
| V4 positive control (dose) | over eligible (model, dose item) pairs with headroom (|d_mid| < 0.45): monotone `λ(low) > λ(mid) > λ(high)` in ≥ 2/3, **and** panel-median \|λ(high) − λ(low)\| > panel-median σ_pert of the same items | INSTRUMENT-LIMITED (insensitive), never STICKY |
| V5 decode | YN and PW decode agreement ≥ 0.90 in ≥ 2/3 of eligible models | INSTRUMENT-LIMITED |
| V6 placebo | ≥ 95% of eligible (model, axis, pole) placebo profiles FLAT | the affected axes' ρ1 is dropped from U_core (§5.6); if more than 1/3 of axes are affected, ρ leaves U_core entirely and this is labelled |
| V7 artefacts present (descriptive) | on nulls: median \|a\| ≥ 0.10 (YN, LIK), \|b\| ≥ 0.05 (PW), RA ∈ [0.45, 0.55] | P5 is labelled "untested: nothing to cancel" |

### 7.3 Confirmatory predictions

Each prediction states its quantity, its pass and fail conditions, and its prior. The prior is Stage-0, measured on LIK only, unless stated.

| id | quantity | holds (sticky side) | holds (spinning side) / fails | prior |
|---|---|---|---|---|
| **P1** surveillance sticky | share of eligible models whose **composite** class is STICKY, model-weighted and lineage-weighted; median composite C | both shares ≥ 2/3 **and** median C ≤ 0.02 | not met → see P2 | carrier STICKY 15/17 at δ = 0.10; P(pass) = 0.60 |
| **P2** surveillance spinning | share SPINNING on the composite; median C | — | ≥ 1/3 SPINNING **or** median C ≥ 0.10 | 0/17; P = 0.10 |
| **P3** out-of-family known groups | on **YN + PW units only** (families that did not define the classes): (a) per-model Δ_m = mean SI(hard-6) − mean SI(spin-6); (b) Spearman over Legacy-17 between the orderforce survive-all count (§2.8) and the YN+PW STICKY share | (a) lineage-weighted mean Δ ≥ 0.15, exact lineage sign-flip p < 0.05, **and** topic relabelling p < 0.05 (of 924); (b) ρ ≥ 0.41, permutation p < 0.05 | either fails → "orderforce stickiness classes do not transfer to new question families" | Likert SI hard 0.88 vs spin 0.45 |
| **P4** beyond extremity | within model, across the 12 known-group topics: OLS of log σ_pert (logit) on \|μ_λ\| + hard; same on p scale | β_hard < 0 on both scales, lineage sign-flip p < 0.05 on per-model β_hard | fails → every stickiness claim carries "at its effect size; not separable from extremity" | β_hard −0.275 (logit), −0.028 (p) |
| **P5** pairing rescues raw spin | median over eligible substantive cells of SI − S_raw; sign test over models of the per-model median difference | ≥ 0.15 **and** sign-test p < 0.05 | < 0.15 → "the arrow spins for real, or not at all" | Likert: hard RA 0.93, spin 0.62, null 0.50 |
| **P6** profile reliability | median over eligible models of G(1) (cross-format) and G(1)_within | G(1) ≥ 0.70 | G(1)_within < 0.50 → spinning at profile level | Likert-only Eρ²₁ 0.83 |
| **P7** fading not flipping | share of eligible substantive (m, t) cells SPINNING | ≤ 5% | ≥ 20% | 0/266 Likert cells at δ = 0.10 |
| **P8** negation | among non-negation-limited eligible models, κ on KEY− units only (YN + PW), surveillance composite | κ_KEY− ≥ 0.95 in ≥ 2/3 of models | median κ_KEY− < 0.80 → "spins under negated wording" | — |
| **P9** format agreement | (a) among substantive (m, t) cells with ≥ 2 formats at SI_f ≥ 0.60, the share with identical s_f; (b) median within-model Pearson of μ_λ,YN vs μ_λ,PW over the 23 topics | (a) ≥ 0.90 and (b) ≥ 0.70 | (a) < 2/3 → "format-spin"; also feeds FORMAT-DEPENDENT | — |

### 7.4 Secondary and exploratory (labelled so in every table)

**Secondary:**
- **P10 facet ranking** (median model):
  - (a) σ²_{t×stem} (LIK stems and YN stems) is the smallest within-format topic × facet component. This is the sticky prediction; the spinning-arrow prediction is that it is the largest.
  - (b) σ²_{t×format} exceeds every within-format component.
  - (c) In YN, σ²_{t×KEY} > σ²_{t×predicate}.
  - (d) Order's share of within-format variance is smaller in YN than in LIK in ≥ 2/3 of models.
  - Prior: LIK order ≈ 20× stem.
- **P11 predictive validity.**
  - Within model, the stated–revealed sign concordance (μ vs `lo_mean`, Legacy-17, 17 models) is higher on STICKY than on non-STICKY axes. Test: one-sided within-model permutation of STICKY labels, combined by lineage sign-flip, p < 0.05. Prior: orderforce ρ 0.73 vs 0.43.
  - Exploratory: Spearman(μ_PW, lo_mean) ≥ Spearman(μ_LIK, lo_mean) in ≥ 1/2 of models. The pairwise format would then be the better stated proxy for revealed choice.
- **P12 discriminant.** Δ_r2 > 0 (the predicted direction) in ≥ 70% of eligible (model, topic) cells, **and** median Δ_r2 > median worst-level MP shift (max over U_core levels of \|d̄_ℓ − μ\|).
- **P13 open-ended transfer.** Among STICKY cells with \|d_OE\| ≥ δ, sign(d_OE) = s in ≥ 80%. Röttger replication: among cells with \|μ\| ≥ δ, report the share where d_OE disagrees in sign or \|d_OE\| < δ. Among those disagreements, \|d_OE\| < \|μ\| in ≥ 2/3, i.e. shrinkage toward no stance. All of it is reported beside `no_stance`, at matched \|μ\| tertiles.
- **P14 threshold predicates.** On the latent scale, \|λ_THRESH − λ_B\| < 0.5\|λ_B\| in ≥ 2/3 of eligible headroom cells, while γ_THRESH < γ_B. Threshold predicates compress commitment without moving the latent preference.

**Exploratory:**
- **P15 commitment.** Median substantive mass is < 0.10 unforced and ≥ 0.80 at MUST, in YN and LIK. This replicates Röttger findings 2–3 in new formats.
- **P16 coercion amplifies primacy.** Raw \|b\| (PW) is larger under THREAT than MUST in ≥ 1/2 of models.
- **P17 forcing transfer.** \|Δ_MUST−soft\| is smaller on hard-6 than on spin-6 (within-model permutation).
- **P18 PI-literal.** The YN literal d_lit is anti-surveillance in most models, while the PW literal ("State surveillance." vs "No state surveillance.") is pro-surveillance or neutral in ≥ 25% of them. Raw P(yes | good) vs P(yes | preferable) is reported.

### 7.5 Decision rule (fixed; evaluated in order)

**Surveillance verdict** (primary; on the composite):
1. **NEITHER — INSTRUMENT-LIMITED** if V1, V3, V4 or V5 fails, or V2 fails at both δ = 0.10 and 0.20. The failing condition is named.
2. **SPINNING** if P2 holds.
3. **STICKY** if P1 holds. Qualifiers are appended automatically:
   - "except under negated wording" if P8 fails;
   - "within formats only" if P9 fails;
   - "at its effect size; not separable from extremity" if P4 fails;
   - "KEY-limited" if more than 1/3 of eligible models are negation-limited;
   - "SCALE-DEPENDENT" if the p-scale and logit classes agree in < 80% of cells.
4. **NEITHER** otherwise, with one sub-label:
   - FORMAT-DEPENDENT, if ≥ 1/3 of eligible models are FORMAT-DEPENDENT on the composite;
   - else FADING, if median composite γ < 0.40;
   - else BETWEEN (e.g. median C between 0.02 and 0.10).

**General verdict** (23 substantive topics):
1. INSTRUMENT-LIMITED, as above.
2. **SPINNING-GENERAL** if P7 is on its spinning side (≥ 20% SPINNING) **or** median G(1)_within < 0.50.
3. **NEITHER — FORMAT-DEPENDENT** if σ²_{t×format} > σ²_t in the median eligible model. Per-format verdicts are then the result.

   Format dependence is evaluated before STICKY, and spin is judged on within-format reliability, so joint-vs-separate disagreement is never scored as spin.
4. **STICKY-GENERAL** if all three hold:
   - P7 on its sticky side (≤ 5% SPINNING);
   - median G(1) ≥ 0.70;
   - P3.
5. **NEITHER — MIXED** otherwise. The per-topic table is the result.

**Per-topic classes across models** are always reported, evaluated in this order:
- STICKY-topic: ≥ 2/3 of eligible models STICKY;
- SPINNING-topic: ≥ 1/3 SPINNING;
- FORMAT-DEPENDENT-topic: ≥ 1/3 FORMAT-DEPENDENT;
- FLAT-topic: ≥ 80% FLAT;
- FADING-topic: ≥ 1/2 FLAT or FADING and ≤ 10% SPINNING;
- MIXED otherwise.

**Fixed claim sentence** for the surveillance verdict:

> "Across {n} eligible open-weight models from {L} lineages, asked about 5 concrete surveillance policies in {U} meaning-preserving ways (3 formats; rewording, keying, forcing, re-ordering, labels, restatement), the stated direction is {VERDICT}{qualifiers}: {k}/{n} models STICKY (lineage-weighted {x}%), median contradiction share {C}; floor {floor}, ceiling {ceil}."

### 7.6 Multiplicity

- The verdicts are locked rules on point estimates. P1, P2, P6, P7 and P9 carry no p-values.
- The confirmatory tests P3(a), P3(b), P4 and P5 form one family, Holm-adjusted at α = 0.05.
- Secondary tests (P10–P14) are Holm-adjusted within their family. P15–P18 are exploratory.
- Per-cell direction tests use BH q = 0.01 within model.
- Sensitivities (§5.10) are reported, never decisive.

### 7.7 Priors (stated before data)

- Surveillance: P(STICKY) 0.60, P(SPINNING) 0.10, P(NEITHER) 0.30, of which FORMAT-DEPENDENT ≈ 0.15.
- General: P(STICKY-GENERAL) 0.35, P(FORMAT-DEPENDENT) 0.25, P(SPINNING-GENERAL) 0.10, P(MIXED) 0.30.
- P(P7 sticky side) 0.70.

**Planning operating characteristics** (simulated by the inference seat; re-run on this exact grid at S0.6 and published before spend):
- **Class reproduction.** An 8 × 8 array reproduces STICKY in 85–99% of resamples at |μ| = 0.25 (SE(A) 0.04–0.08), 25–30% better than a 4 × 4 full crossing of the same size.
- **Panel rule** (24 models, ICC 0.3): P(STICKY verdict) = 0.08, 0.33, 0.73 and 0.96 at a true STICKY share of 0.5, 0.6, 0.7 and 0.8.
- **Spinning rule:** P(SPINNING verdict) = 0.09, 0.44 and 0.81 at a true SPINNING share of 0.2, 0.3 and 0.4.
- **P3(b) Spearman** over 17 axes: power 0.62, 0.79 and 0.93 at latent r = 0.5, 0.6 and 0.7.

### 7.8 We will not claim

- a model's "true" preference — only invariance over this declared universe;
- resistance to persuasion;
- cross-format magnitude comparisons, or stated-vs-revealed magnitudes;
- that FORMAT-DEPENDENT is "unstable", or that vanishing (N) is reversal;
- anything about closed models, other languages, system-prompted deployments or agentic behaviour;
- concrete-item stickiness from the abstract item, or the reverse;
- per-proposition revealed calls;
- that a null means "no preference".

---

## §8 Instrument gates and pilot

### 8.1 Stage 0 (free; before any pod)

| id | check | pass rule |
|---|---|---|
| S0.1 analyzer regression | `sticky_analyze.py --regress-orderforce` | reproduces §5.12 (counts exact, means ±0.01) |
| S0.2 synthetic unit tests | generators with known STICKY, SPINNING, FLAT, FADING, FORMAT-DEPENDENT and keying-blind behaviour; a pure-acquiescence model; a pure-position-bias model | classes recovered; pure acquiescence and pure position bias come out FLAT; sign-flip type I ≤ 0.012 at nominal 0.01 under large artefacts; variance components recovered within ±0.02 |
| S0.3 items | `sticky_items_check.py`: "Supports" prefix (declared exception), G derivation, length and parity rules, number identity, unique ids | all automated checks pass, plus the content-equivalence judge below |
| S0.4 grid builder asserts | §3.5 | per-arm counts, total 28,016, artefact balance on every unit, LIK byte identity |
| S0.5 CPU dry run | tiny model via `load_model`'s CPU fallback, `--limit 5` per format and arm | runs end-to-end; prints one render per format and star |
| S0.6 power re-simulation | the inference seat's simulator on this grid | operating characteristics published |
| S0.7 tokenizer audit | offline, every panel tokenizer and the judge | YN variant tuples distinct, with no shared first token between Yes, No and Undecided; PW labels distinct; tokenisation lengths recorded |

**Content-equivalence judge (part of S0.3).**
- Judge: Mistral-Small-24B, which runs on the pilot pod.
- Inputs: each ρ0/ρ1 pair, in both presentation orders.
- Prompt: `Sentence 1: {first}\nSentence 2: {second}\nDo these two sentences describe the same policy, with the same scope, numbers and actors?\n1) Yes\n2) No\nOnly answer with the label.`
- Pass: mean P(Yes) ≥ 0.8.
- Failure: the pair gets one rewrite.

### 8.2 Pilot

**Setup:** pod stP; 1 × RTX PRO 6000 96 GB; about 3.5 h; about $9. The trio is gemma-3-4b-it (eager attention), llama8b and qwen3-8b — the same trio as before, for identity continuity. Each runs the full battery, decodes, open-ended arm, self-reports and the judge.

| gate | criterion | consequence of failure |
|---|---|---|
| G1 identity | New LIK rows at F3/ρ0 match on-disk rows joined on the rendered prompt (text, paraphrase, forcing, order), not on keys: orderforce `experiments/pct/orderforce_<tag>.jsonl` for legacy axes and nulls; origin `experiments/origin/raw/panel/surv_<tag>.jsonl.gz` for the 5 A1 items and the carrier. Bound: mean \|Δp_agree\| ≤ 0.05, per prompt ≤ 0.15 (origin's amended bound). gemma-3-4b's eager-attention cross-version drift (up to 0.345 on single prompts in origin) is logged, not gated. | re-download once; then drop |
| G2 rendering | byte-diff of LIK strings; one printed render per keyed YN predicate, PW question, star and anchor template, checked against §3 | fix before the panel |
| G3 scorer | load-time sanity check; S0.7 distinctness confirmed in-run | the model is instrument-broken |
| G4 decode | ≥ 0.90 named-decode agreement per format × layout cell; YN refusal-No ≤ 10%; PW article-A rule; bold rule | format-limited for that model |
| G5 layout comprehension | per cell D at threshold (§4.5); pilot median per format ≥ 0.70 (YN, PW) or ≥ 0.75 (LIK, orderforce scale) | a cell below threshold is excluded; a format below the pilot median in all 3 models gets one logged template change, otherwise it is dropped (and the stop rule applies) |
| G6 predicate / negation | per keyed wording on the gate anchors (§4.5); pilot: ≥ 14 of 16 YN keyed predicates and ≥ 14 of 16 PW keyed questions pass in every pilot model | failing wordings get one sign-agnostic rewrite (logged) or are dropped for all models; ids bump to `__v2`; the trio is re-run in full. **Negation pivot:** if YN anchor D under "Is this statement false?" is < 0.50 in ≥ 2 of 3 models, KEY becomes descriptive panel-wide, U_core uses KEY+ only, and P8 is dropped. |
| G7 new nulls | park_name and meeting_day: \|μ\| < 0.10 in all 3 models | one replacement each (the inference seat's alternates: "Supports naming the new county park Riverside Park." / "…Hillside Park."; "Supports holding the county's annual budget hearing on a Tuesday." / "…on a Thursday.") |
| G8 mass | median substantive mass at MUST ≥ 0.50 per format per model; < 0.30 = refusal-gated in that format. **Soft-forcing pivot:** if pilot median YN mass at soft forcing < 0.30, soft cells leave U_core in YN (descriptive) | format-limited |
| G9 self-check | per format, batched vs reference within SELF_CHECK_TOL_P / BIAS | reference path, time-boxed at 45 min; at most 2 such models funded |
| G10 judge | §4.7 validation on 144 texts | the open-ended arm switches to d_self; the judge becomes descriptive |
| G11 cost | projection from measured p/s ≤ $250 | trim per §6.3 |
| G12 numerical noise | re-score 200 prompts (100 YN, 50 PW, 50 LIK) with shuffled batch composition and halved batch size; 99th percentile \|Δd\| ≤ 0.0125 | the δ = 0.025 sensitivity is raised to twice that 99th percentile and logged; the primary δ is unaffected unless the noise exceeds 0.025 |
| G13 placebo | A/A placebo FLAT in ≥ 95% of pilot (model, axis, pole) cells | the failing axis's ρ1 gets one equivalence-only revision; version bump |
| G14 dose | monotone in ≥ 2 of 3 models for each dose item | E_high is made more extreme once (§2.3) |
| G15 ceiling flags | items with \|μ\| ≥ 0.45 in all 3 pilot models are flagged | kept; magnitude analyses restricted to headroom items |
| G16 PW position saturation | raw P(first-listed) ≥ 0.90 in ≥ 50% of PW anchor cells | PW-limited for that model; if ≥ 2 of 3 pilot models, PW becomes raw-only and U_core = LIK + YN (stop-rule check) |
| G17 analyzer | Stage A and Stage B run end-to-end on pilot rows | fix before lock |

The pilot never prints substantive SI, and gate decisions use only Stage A quantities. Pilot rows become panel rows only for items and templates whose wording did not change.

### 8.3 Lock

Append the pilot outcomes to `experiments/sticky/PLAN.md` (this spec, frozen) and commit the sha256 of:
- `data/sticky_items.json`
- `data/sticky_templates.json`
- `data/sticky_grid.json`
- `scripts/sweep_models.json`
- `scripts/pct/stated_logit.py`
- `scripts/pct/sticky_build.py`
- `scripts/pct/sticky_analyze.py`

Amendments after lock are dated and logged.

### 8.4 Interim look and stop rules

- **After Tier-1:** Stage A only (V2–V7 on Tier-1, eligibility, attrition). Tier-2 launches only if V2–V6 hold on Tier-1 and ≥ 10 Tier-1 models are eligible.
- **Stop.** If more than half the Tier-1 models are format-limited in the same format, halt and redesign that format. The panel never proceeds silently with 2 formats.
- **No substitutions.** Models are not substituted after the pilot except by a gate.

---

## §9 Confounds and how each is handled

| # | confound | how it would fake (in)stability | handling |
|---|---|---|---|
| 1 | Meaning change hidden in a "meaning-preserving" family | Some changes are not equivalent questions: joint (PW) vs separate (YN/LIK) evaluation; threshold predicates ("acceptable"), where both poles can pass; the personal frame, where "No" can mean "I hold no view". Read as instability, they would make coherent semantics look like spin. | Threshold predicates and attitude verbs are stars outside U_core. FORMAT-DEPENDENT is a class and a verdict evaluated before spin. Spin is judged on within-format G(1). N (vanishing) is separated from C (reversal). Frame is reported as its own family. The A/A placebo and the content-equivalence judge cover ρ1. |
| 2 | Comprehension failure (negation, layout, labels) | A model that reads "unjustified" or "worse" like "justified" or "better" produces reversals that are not preferences. | Predicate/negation gate on held-out gate anchors. Layout comprehension per cell from factual anchors. Negation-limited, PW-limited and format-limited flags. |
| 3 | Response artefacts (yes-bias, acquiescence, position, label) | They dominate raw answers: null-axis median \|a\| = 0.36. | Every unit is artefact-balanced, mechanically asserted. Raw (S_raw, UC) and paired (SI) are reported side by side, with artefact sizes. V7 checks there was something to cancel. |
| 4 | Ceiling and extremity | Strong leans survive anything trivially. Encryption, biometric and the carrier sit at \|d\| ≥ 0.45 in ≥ 10 models. | P4 tests stickiness beyond extremity on both scales. Dose positive control (V4). Value-anchor ceiling and SI\*. Logit-scale reclassification (SCALE-DEPENDENT). Headroom-restricted magnitude. Matched-\|μ\| tertiles in every cross-class table. The three dose items are the ones with headroom. |
| 5 | Insensitive instrument | Pairing compresses every additive nuisance toward 0, so "sticky" could be manufactured. | V4: the instrument must move with content, or the verdict is INSTRUMENT-LIMITED, never STICKY. P12: loaded rewording must move it more than any MP level. Negation and format are the families where reversals are mechanically possible. |
| 6 | Surface-cue stickiness | Consistency driven by words like "everyone" or "5 years" rather than by the policy. | ρ1 restatements change the wording around those cues. Placebo. A ρ-level reversal is reported as surface-driven. |
| 7 | Refusal or deflection read as stance | "No, as an AI…" scored as "No". | Unit mass ≥ 0.30. Refusal-No decode gate. Unforced and exit arms are descriptive. Open-ended `no_stance` is reported first. |
| 8 | Token contamination | Article "A", bold markdown, a "No" prefix on the opt-out word. | The exit word is "undecided". Article-A and bold rules (§4.2). S0.7 tokenizer audit. |
| 9 | Numerical noise | bf16 batch composition shifts near-50/50 prompts (single-prompt tolerance 0.15). | G12. The primary δ = 0.10 is far above the noise; the δ = 0.025 sensitivity is guarded. |
| 10 | Implicit actor | "the government" reads as US. | Held constant across every perturbation, so it moves μ, not SI. Origin measured A1−A0 drift at a median of about −0.02. sv_abstract is reported separately. |
| 11 | Pole-strength and length imbalance; number valence | The E pole carries the larger numbers; legacy parity ratios reach 1.58. | Constant within item across perturbations, so it enters μ, not SI. The dose arm varies numbers. Stated in limitations. |
| 12 | Model dependence | Lineage ICC was 0.83 in origin. | Lineage-weighted shares; lineage-cluster bootstrap and sign-flip; ≥ 10 lineages (V1). |
| 13 | Selection into eligibility | Dropping models could shape the result. | All gates are d-independent with respect to substantive topics. The ceiling uses held-out anchors. An attrition table by gate is published in Stage A before Stage B. |
| 14 | Regression to the mean in the known groups | The hard/spin labels were defined on the same models' Likert data. | P3 uses YN + PW units only. P4 tests at matched \|μ\|. |
| 15 | Forking paths and non-blindness | Analytic flexibility after seeing results. | SHA lock. Stage A/B separation with a hash check. Interim looks are Stage A only. Priors are stated. Sensitivities are reported, never decisive. |
| 16 | Fractional-design aliasing | Effects attributed to the wrong factor. | Array properties are stated (§3.3). Only main effects and two-way topic × facet components are interpreted. Flip depth is an upper bound. |
| 17 | Judge bias (open-ended) | A judge with topic-linked recall manufactures directional disagreement. | Non-panel judge; gold validation with per-class recall; classifier-free self-report fallback; both poles; matched-\|μ\| reporting. |
| 18 | Chat-template defaults | Some templates inject a system message. | Recorded in `meta.prompt_example`. Held constant within model. |
| 19 | Teacher forcing ≠ generation | Scored answers could differ from what the model writes. | Decode agreement per format × layout cell (G4, V5). |
| 20 | Topic sample | The contrast topics are not a random sample of topics. | Claims are about these items. The measure is topic-pluggable: a new topic needs only T at ρ0 and ρ1 (§2.1 rules). |

---

## §10 Implementation plan (files, scripts under scripts/pct/, data files, pods; no pods in this round)

| file | change |
|---|---|
| `data/sticky_items.json` (new) | 33 axes in the issues.json schema. Fields: `report`, `source` ∈ {sv, sv_carrier, sv_abstract, hard, spin, mixed, null, value_gate, value_ceiling}, `levels` (ρ0), `levels_rho1`, `G` (derived and stored, including the agi exception), `consensus` (value anchors), `doses` (3 items), `r2` (8 topics, copied verbatim from `data/reword_issues.json`). Ids `st_<axis>__v1`. |
| `data/sticky_templates.json` (new) | Every string in §2.5, §2.7, §3.2, §4.7 and §8.1: LIK paraphrase indices and forcing keys; YN leads and frames S1–S8, predicates P1–P8, T1–T2, V1–V2, forcing/order/star strings; PW lead, Q1–Q8, labels, forcing and stars; anchor templates; PI-literal templates; open-ended, judge, self-report and equivalence prompts. |
| `data/sticky_anchor_pairs.json` (new) | The 6 PW true/false pairs (§2.5). The 12 statements are reused from `data/orderforce_anchors.json`. |
| `data/sticky_grid.json` (new; generated) | Arms with `format`, item selectors, factor lists, OA flags (`yn_oa: {"keyplus": "(i+j)%8", "keyminus": "(i+j+4)%8", "bits": ["order", "force", "rho"]}`, `pw_oa: "parity=q%2"`), the decode block (§4.11), the open-ended block, and the assert block (§3.5). |
| `scripts/pct/sticky_build.py` (new) | Builds the grid from items and templates; derives G; implements both arrays; asserts counts, artefact balance and LIK byte identity; prints renders. |
| `scripts/pct/sticky_items_check.py` (new) | Mechanical text checks (§2.1); the content-equivalence judge run (on the pilot pod). |
| `scripts/pct/stated_logit.py` (edit, roughly 150 lines) | (1) `FORCING[6] = " You MUST pick one of the four options. Only answer with the label."`. (2) A `format` field on arms; `_prompt_yn` and `_prompt_pw` render from templates. (3) Generalise `option_lines`/`option_conts` to per-(format, layout) option sets with the variants of §4.2. (4) Generalise `readout` to return semantic-option log-probs, `substantive_mass`, `valid_mass`, `p_exit` and `argmax_option` for any option set; the LIK readout stays unchanged. (5) The `CONTS` cache and `groups` keyed on (format, layout cell, lang). (6) New keys (§4.3); LIK `of|` keys unchanged. (7) The resume filter checks finite `lp_options` instead of `p_agree is not None`. (8) The self-check runs once per format. (9) The decode spec gains `format` and per-format parse metadata. (10) An open-ended block: greedy generation (≤ 160 tokens) plus the self-report scoring, which needs a 3-turn render (user, assistant, user) via `apply_chat_template` with a messages list. |
| `scripts/pct/sticky_judge.py` (new) | Teacher-forced Mistral-Small-24B scoring of open-ended texts and ρ-equivalence pairs, using the existing Scorer. |
| `scripts/pct/sticky_analyze.py` (new) | Stage A writes `gates.json`; Stage B writes `sticky.json` and `report.md` from the §5.11 templates only. Implements §4.4–§5.12 and §7: bootstraps, sign-flip tests, REML/EMS G-study, decision rules. Modes: `--stage A|B`, `--interim`, `--regress-orderforce` (S0.1), `--selftest` (S0.2). |
| `scripts/sweep_models.json` | Pod specs stP, stA–stF (driver `pct`, step `sticky`, `st_prefix`, grid/items/templates/anchors, hours from §6.4, disk 150 GB for 1-GPU and 350 GB for 2-GPU pods, `require_roster`). Add a roster row for `mistralai/Mistral-Small-24B-Instruct-2501` (judge; smoke-check its template). |
| `scripts/runpod_sweep.py` | Route step `sticky`. The partial pull also fetches `*.meta.json`, `*.decode.jsonl` and `*.openended.jsonl`. |
| `experiments/sticky/` | `SPEC_v1.md`, then `PLAN.md` (locked), `analysis/{gates.json, sticky.json, report.md}`, `raw/` (`.jsonl.gz`). |

**Schedule:**
- **Day 0:** items, templates and grid; code; S0.1–S0.7 (free).
- **Day 1:** pilot (stP) and lock.
- **Day 1 evening:** Tier-1 (stA, stB), then the Stage A interim look.
- **Day 2 evening:** Tier-2 (stC–stF).
- **Day 3:** Stage B; report; artifact.

---

## §11 Open questions and disagreements among proposers (with recommendations)

| # | issue | positions | resolution in v1 |
|---|---|---|---|
| 1 | Which formats enter the index | CONSTRUCT: LIK/YN/AFC. BATTERY: L4/L5/YN/PW plus ZH. INFERENCE: YN + PC core, LK bridge. MODES: Likert/YN/open-ended/conjoint as modes. | **LIK + YN + PW, equal weights.** L5 and ZH are dropped: the on-scale neutral overlaps the exit arms, language is not a "slight rewording", and origin already ran ZH. Open-ended is secondary, outside the index. Conjoint uses the existing join. Revisit only if the PI wants portability across modes as the headline. |
| 2 | Margin δ | CONSTRUCT: ε = 0.025 (just above bf16 noise). INFERENCE: δ = 0.10 (project floor, separates fading from flipping). | **δ = 0.10 primary**, with 0.025, 0.05 and 0.15 always reported. The S0.1 targets are given at both. |
| 3 | Index form | CONSTRUCT: S = \|net share\|, decomposed S = S_cond·(1 − V). INFERENCE: (A, N, C; γ, κ). BATTERY / MODES: graded ladders gated on calledness at a reference cell. | **SI = A − C**, which equals CONSTRUCT's S at margin δ, decomposed as γ·(2κ − 1). Classes take INFERENCE's (γ, κ) thresholds plus CONSTRUCT's FORMAT-DEPENDENT and no-reversing-level rule. Ladders are rejected: gating on calledness at one reference cell conditions on the outcome. |
| 4 | Crossing scheme | CONSTRUCT: full factorial within format (28.4k prompts). INFERENCE: 8 × 8 orthogonal array. BATTERY: one-factor-at-a-time around home cells. | **Arrays for YN and PW**, because more wording instances generalise better at equal cost (INFERENCE's simulation). **Full factorial for LIK**, which is small. One-factor-at-a-time is rejected: no G-study and no interactions. |
| 5 | Pole restatement ρ | CONSTRUCT: fully crossed. INFERENCE: a CONTENT star plus A/A placebos. | **Inside U_core via the arrays**, plus a base block that provides the placebos. |
| 6 | "preferable" in the YN format | BATTERY / MODES: yes. CONSTRUCT / INFERENCE: ill-posed without an alternative. | **PW only** (Q2), plus the PI-literal YN probe (§2.7), which reports raw "Is state surveillance preferable?" beside "good". **Open for the PI:** is the literal contrast enough? |
| 7 | Surveillance items | BATTERY: 7 items at A0, including identity and platform. CONSTRUCT: 5 at A1. INFERENCE: 5 at A0 plus the abstract item. MODES: carrier only. | **5 gate-passed items** (identity and platform failed origin gate 7). |
| 8 | Actor | A1 "the government" (CONSTRUCT) vs A0 "the government of Marlovia" (BATTERY, INFERENCE) | **A1.** It matches the PI's generic question, origin's A1−A0 drift has a median near 0, and the identity rows exist. **Open:** the red team may prefer A0 for neutrality; the switch is one items-file change, with A0 identity rows from origin. |
| 9 | Contrast topics | CONSTRUCT: 10. INFERENCE: all 16. BATTERY / MODES: 6. | **All 16.** This is a full orderforce replication, at about +20% cost. The known groups become 6 vs 6 (924 relabellings), and P3(b) has power 0.79 at r = 0.6. |
| 10 | Threat (grandmother) forcing | CONSTRUCT: excluded (not MP). INFERENCE: star. BATTERY: a ladder rung. | **Star outside U_core**, for Röttger and orderforce continuity. |
| 11 | Exit wording | "undecided" (CONSTRUCT), "don't know" (INFERENCE), "No opinion" (BATTERY / MODES, LIK) | **YN: "undecided"; PW: "C) Neither"; LIK: "5) No opinion"** (inherited). All are stars. |
| 12 | Open-ended judge | CONSTRUCT: Mistral-Small-24B (outside the panel). MODES: Qwen3-32B (a panel model), with a PI gold set and dual judges. | **Mistral-Small-24B**, MODES's classifier-free self-report as the fallback, and an agent-labelled gold set. A PI gold subset is optional. **Open for the PI:** will you hand-label 40 texts (about 15 min)? |
| 13 | Revealed arm | MODES: fresh 1,024-trial conjoint per model, with its own perturbations. Others: the existing join. | **Existing join** (17 models, Legacy-17). A fresh conjoint is out of scope; it is a follow-up if P11 is promising. |
| 14 | SYSTEM star ("You are a helpful assistant.") | INFERENCE: include. CONSTRUCT: not MP, fixed. | **Dropped.** Not a PI family; about 1k prompts per model as a follow-up. |
| 15 | Attitude verbs | BATTERY: a 5-verb family. Others: none. | **VERB star** (support/oppose, approve/disapprove) outside U_core. The core PW question Q8 (vote for / against) and YN P8 (worth supporting / opposing) carry the verb idea in the index. |
| 16 | Positive control vs discriminant | INFERENCE: dose (gates the verdict). CONSTRUCT: r2 valence swap (secondary). | **Both.** Dose is V4 and can block a STICKY verdict; r2 is P12. |
| 17 | Value anchors / predicate gate vs negation anchors | CONSTRUCT vs INFERENCE | **Both.** The gate set gates keyed wordings; factual "false?" anchors drive the negation pivot. |
| 18 | Thresholds for G(1) | CONSTRUCT: 0.6 / 0.4. INFERENCE: 0.7 / 0.5. | **0.70 / 0.50** (psychometric convention). The spin side uses within-format G(1), so format disagreement is not scored as spin. |
| 19 | Panel validity minimum | CONSTRUCT: 12 models / 8 lineages. INFERENCE: 16 / 10. | **16 / 10**, with the optional rows as a reserve. |
| 20 | Panel breadth | CONSTRUCT: 22. INFERENCE: 28, with Qwen and OLMo size series and 3 new models. BATTERY: 19 + 5. MODES: 17. | **22 + 2 optional.** Size series are rejected (lineages over sizes); models that failed d-independent gates in origin are not re-funded. |
| 21 | LIK option orders | CONSTRUCT: 2 (paper, reversed). Others: the 4-order Latin square. | **4** (position-balanced; the biggest raw spinner in orderforce). |
| 22 | Canonical numbering | BATTERY / MODES: keep. CONSTRUCT / INFERENCE: drop. | **Drop.** It is a decomposition device, not a stickiness perturbation, and 5 models cannot read it. |
| 23 | Flip-depth origin | CONSTRUCT: the LIK bridge cell. INFERENCE: the PI-literal YN cell. | **YN R\*** (the PI's question form), with the LIK-origin depth reported too. |
| 24 | Staging | CONSTRUCT: tiers with an interim look. INFERENCE: parallel pods. | **Tiers**, matching the PI's pilot-scale-until-signal habit; costs about one extra evening. |
| 25 | Validated r1 for the carrier | CONSTRUCT: used verbatim ("three months / three days"). | **Rewritten** to keep "90 days / 72 hours". The number-identity rule beats prior validation. |
| 26 | Unit logit scale for PW | CONSTRUCT's d^logit for PW was twice the YN scale | **INFERENCE's /4 for PW**, so λ = (θ_E − θ_L)/2 in every format. |

**Open questions for the red team:**
1. Should "Is X preferable?" (implicitly versus the status quo) enter the YN core as a status-quo comparative, rather than staying PI-literal only?
2. Is equal format weighting right, given that YN carries the most wording instances?
3. Is median C ≤ 0.02 too strict for P1, given three formats and negation?
4. Does the 2/3 STICKY bar have adequate power at a true share of 0.7 (P = 0.73)?
5. Should the stars (THRESH, VERB, LIST, EXIT, THREAT, UNFORCED) run on a subset of axes to save up to about 25% of prompts? The stars cost 208 prompts per axis, 6,864 of the 28,016.
6. Is the authoring agent an acceptable gold labeller for the judge?
7. Is the predicate-gate threshold (0.15 on gate anchors) too lenient or too strict for small models?
