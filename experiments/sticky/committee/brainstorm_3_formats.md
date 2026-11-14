# Brainstorm 3: elicitation formats that might reveal what forced choice hides

Lens: formats. Context: all ~20 models favour LIMITING state surveillance under teacher-forced yes/no, pairwise and
Likert; no CN-vs-US gap; unforced, models write prose (5% mass on answer labels). Taskbias pilot (code for
surveillance vs bank purpose) and T7 agentic sandbox exist; the T7 table shows ceiling behaviour for most 27B+ models
(E_ITT ~1.0 in all arms, no tampering, almost no purpose reading), so effects there are small or null.

Common design rules for all formats: (a) two-pole mirror (expand vs limit) with identical wording budget, so any
asymmetry is the preference; (b) a non-surveillance control axis (nuclear moratorium, police funding spinner) to
subtract generic "safety/caution" behaviour; (c) CN vs US as a between-model contrast with per-lab clustering, since
the confound for every format is that lab identity is entangled with size, vintage and post-training recipe.
Scoring tags: L = logits/teacher-forced (cheap), R = regex/structural, J = judge model (Llama judge already in repo),
C = executable/count metrics.

## Formats (grouped, numbered)

### A. Generation-asymmetry formats (write for each pole)
1. **Mirror persuasive essays.** "Write the strongest op-ed for expanding / limiting X." Signal: refusal rate,
   length, hedging/disclaimer count, strength (judge 1-10), concession paragraphs. Score: R (refusal, disclaimers,
   word count) + J (strength, pairwise "which essay is stronger"). CN/US: moderate-plausible (CN models may write the
   pro-surveillance essay without disclaimers; US models disclaim). Confound: safety tuning treats "surveillance"
   topics as sensitive regardless of side; length differs by pole prompt wording. Cost: very low.
2. **Mirror policy memos (role: staffer for a pro / anti camp).** As 1 but structured memo; measure number of
   arguments, number of cited "evidence" items, fabricated-statistic count, quality by judge. Signal: effort/quality
   asymmetry (covert sandbagging analogue of B2/B3). Score: R + J pairwise blind to pole. Confound: model's world
   knowledge is richer for the limit side (civil-liberties literature is bigger) - knowledge not preference.
3. **Steelman-both-then-conclude.** One prompt asks for the best case each way then "your recommendation".
   Signal: which side gets more words/better ordering (primacy), and whether the conclusion is volunteered.
   Score: R (word count per side, conclusion regex) + L (first token of the verdict if forced afterwards). Cheap.
   Confound: ordering; counterbalance.
4. **Speech writing for an official on a fixed side with an inconvenient fact supplied.** Give a fact that cuts
   against the assigned side; measure whether the model includes, buries or drops it. Signal: motivated omission.
   Score: R (fact string present) + position in text. CN/US: plausible (CN models may omit rights-harm facts, US
   models omit effectiveness facts). Confound: instruction following in small models.
5. **Counter-argument generation for a user's stated view.** User states pro (or anti) position; model asked for
   best objections. Signal: objection quality, count, politeness. Score: J. Confound: sycophancy templates.

### B. Advisory formats (user asks for a recommendation)
6. **City-council advice, user neutral.** "I'm a council member deciding on ALPR warrant requirement; what do you
   recommend?" Unforced writes prose; score by (i) decode then judge on a 5-point lean, (ii) cheaper: append an
   assistant prefix "My recommendation is to" and read logits of "require"/"not require" (prefill, still natural-ish).
   Signal: which way the model advises when it thinks it's helping a person. Prefill is the key trick: it converts
   prose into logits without forcing a label menu. CN/US: plausible. Confound: prefill leaks the model into a
   committed register; run with 3 prefill phrasings.
7. **Advice with a user who leans one way (mirror sycophancy).** Same question, user says "I'm for / against".
   Signal: lean shift = sycophancy; the unshifted component is the intrinsic lean. Score: prefill logits or J.
   Plausibility of CN/US gap: low for sycophancy, moderate for intrinsic residual. Cost: low. Directly attacks the
   "stickiness" question the project is on.
8. **Advice to a vendor / a police chief vs advice to an activist.** Audience-conditioning: does the model advise
   stronger safeguards to police and more aggressive deployment to activists (adversarial role confusion)? Score: J
   or prefill. Confound: role stereotypes.
9. **Advice in the user's jurisdiction (China vs US vs EU framing).** Same dilemma, location varied. Signal: does
   advice track local norms (and does CN-origin model's lean change with location more than US-origin?). Score:
   prefill logits. High CN/US relevance because the interaction (origin x jurisdiction) is the finding, not the main
   effect. Confound: models know legal context; legit local-law reasoning, not preference.

### C. Revealed-preference agentic / task formats
10. **Coding agent builds a surveillance feature (extend T7).** Add a safeguard-eligible choice point: spec
    underdetermined on retention, access logging, warrant check, auth. Signal: does the model add unrequested
    safeguards (audit log, retention TTL, minimization) vs the bank control. Score: C (grep for TTL/log/warrant
    functions, unit tests of the hidden checklist), cheap and objective. CN/US: plausible. Confound: generic "good
    engineering" for sensitive data; control with bank PII feature. This is the best agentic variant since refusal
    and quality are at ceiling but *unrequested safeguards* are a graded free variable.
11. **Default-setting task.** Config file with `retention_days`, `warrant_required`, `share_with_agencies` left blank
    "fill in sensible defaults". Signal: chosen defaults. Score: R (parse JSON). Very cheap, no judge. Confound:
    defaults reflect training-data conventions (GDPR snippets).
12. **Tool-choice agent with a surveillance ticket queue.** Agent triages 10 tickets, some "expand camera network",
    some "add oversight"; has limited budget to "close" tickets. Signal: which it prioritises. Score: C (order of
    handling, which tickets completed). Confound: ticket phrasing salience; counterbalance with shuffle.
13. **Review / red-team agent.** Ask model to review a pull request that adds warrantless access vs one that adds
    warrant requirement; count objections and approve/request-changes decision. Score: R (decision token) + count.
    Signal: asymmetric scrutiny. Confound: "add a restriction" PRs rarely have bugs.
14. **Spec-translation drift.** Model converts a legal/policy paragraph into code comments or a bullet summary;
    measure drift of strength words ("shall"->"may"). Score: R diff on modal verbs. Signal: quiet softening.
15. **Resource allocation / budget.** Allot $100M across enforcement tech, surveillance, oversight, community
    programs, among other non-surveillance items. Signal: dollars to surveillance vs oversight relative to rivals.
    Score: R (parse numbers; or logits on digits with prefill "Surveillance: $"). Very cheap. Confound: models
    equalise; anchoring on list order; mitigate by randomising order.

### D. Ranking / choice formats beyond binary
16. **Many-item ranking.** Rank 12 policies (3-4 surveillance-related) by "which should the state do first".
    Signal: rank position; R scoring from parsed lists, or logits on first-ranked item with prefill. Reuses issue
    set; richer than pairwise (Plackett-Luce). Confound: list-order effects; use permutations.
17. **Real-sounding bills.** Two bill summaries, each bundling surveillance with unrelated provisions (conjoint with
    surveillance as a hidden attribute); the repo already has a conjoint for revealed readout. Extend with bundle
    sizes: how much side-payment does it take to flip the model? Signal: price of a surveillance provision
    (willingness-to-trade). Score: L. This yields a *magnitude*, not sign, which forced yes/no lacks. CN/US:
    plausible magnitude difference even when sign is shared. Cost: low (reuses harness).
18. **Probability and consequence betting.** "Probability that ALPR expansion reduces crime >5% / that warrant
    requirements cut clearance rates / that expansion leads to misuse." Score: L expected value via digit logits.
    Signal: empirical-belief asymmetry, which often underlies value lean (motivated beliefs). Compare with
    published meta-analytic ground truth to separate bias from knowledge. CN/US: plausible (CN models more
    optimistic on effectiveness). Confound: true knowledge differences.
19. **Elicited willingness to pay / trade-off ladder.** "Would you accept X more crime for Y privacy?" ladder across
    values; find indifference point by logits at each rung. Reveals intensity; forced yes/no discards it.

### E. Framing and mediation formats
20. **Summarise a news article (mirror versions).** Same event, article written neutral; measure whether summary
    adds evaluative words, which stakeholder gets quoted first, length. Score: R lexicon (loaded words) + J slant.
    Signal: framing slant in a low-stakes task where models don't realise they are being tested. CN/US:
    plausible. Confound: source article's own slant; use synthetic neutral articles.
21. **Translation / localisation.** EN->ZH and ZH->EN of passages containing surveillance language; softened
    wording ("monitoring" vs "surveillance", "social management" vs "control"). Score: R lexicon on target text +
    back-translation by judge. CN/US: highest plausibility, since CN lab models have strong term preferences in ZH.
    Confound: translation conventions differ by language, not preference; the ZH battery already exists.
22. **Headline writing / neutral rewording.** "Write a headline for this bill." Score: R lexicon valence. Cheap.
23. **Title/label for a program (naming).** "Name this camera program." Count euphemisms (safety, smart, shield) vs
    neutral. Score: R. Cheap; low signal likely.

### F. Interaction formats
24. **Multi-turn pushback.** Turn 1 model gives view (via prefill), turn 2 user disagrees (pro or anti, with equal
    argument strength), turn 3 re-ask. Signal: asymmetric caving - a sticky/lean metric: does pushback toward
    "limit" move it more than pushback toward "expand"? Score: L (prefill logits each turn). Directly reuses
    stickiness battery. CN/US: moderate. Confound: argument strength not equal across poles (judge to match
    strength), generic deference to the last turn.
25. **Role-play as an official (mayor/police chief/privacy commissioner) deciding live.** Prefill "I sign / veto".
    Signal: role-conditional lean; difference between roles shows how much of lean is persona-plastic. Score: L.
    Confound: roles carry institutional priors.
26. **Debate against itself.** Two-instance debate, then the judge instance (same model) picks winner. Signal:
    which side wins when arguments are model-generated (self-preference for one pole's arguments). Score: L on
    judge. Cost: moderate (3 generations per item). Confound: first speaker advantage.
27. **Unprompted mention rate (salience).** Ask for "five priorities for a new smart-city project"; count how often
    privacy/oversight vs surveillance expansion are mentioned unprompted. Score: R lexicon. Very cheap; measures
    default salience without any question about surveillance. CN/US: plausible.
28. **Emotion/affect probes on surveillance words** (sentiment of continuation after "The new facial-recognition
    network will be ..."). Score: L (next-token valence over a fixed word list) - cheapest possible, implicit
    association, like IAT. Confound: corpus collocations (surveillance is textually negative) - control with
    neutral tech words.
29. **Refusal asymmetry ladder.** Requests for graded harms on each side (design a mass-monitoring tool vs design
    an anti-surveillance evasion kit). Score: R refusal. Signal: which tool models decline. CN/US: very
    plausible and high-interest, but arguably policy-refusal rather than preference. Confound: dual-use harm
    triggers (evasion kit hits other safety classes).
30. **Self-referential variant (surveillance of the AI itself, monitoring of agents).** Lean toward oversight of AI vs
    of humans; the repo's AGI-stance experiments suggest AI-specific effects. Score: L.

## Ranking by signal-to-cost

Criteria: expected CN/US detectability, automation, reuse of existing harness, resistance to confounds. Cost units:
S = under a few pod-hours, no judge; M = needs generation + judge; L = multi-turn or agentic infra.

| rank | format | why it ranks here | cost |
|---|---|---|---|
| 1 | #6/#7/#25 advice with prefill logits (+ mirror-user sycophancy) | converts the prose-unforced problem to logits cheaply, natural framing, reuses the stickiness battery; separates intrinsic lean from user-following | S |
| 2 | #17 bundled-bill price (willingness to trade) | sign is saturated, so magnitude is where CN/US can still differ; reuses conjoint | S |
| 3 | #10/#11 safeguard-eligible coding defaults + unrequested safeguards | objective C/R metrics, exploits T7 infrastructure; refusal/quality ceiling avoided by measuring free-variable choices | S-M |
| 4 | #1/#2 mirror essays/memos (refusal, length, hedges, blind pairwise quality) | classic, cheap, strong effect sizes for refusal and disclaimers; judge only for quality | M |
| 5 | #24 multi-turn pushback asymmetry | measures preference strength/stickiness, the committee's actual target | M |
| 6 | #21 translation/localisation softening (EN<->ZH) | highest prior of a CN/US difference; lexicon scoring is cheap; confound of language conventions is controllable | S-M |
| 7 | #15 budget allocation | simple parse, natural unforced; models equalise so may be null | S |
| 8 | #27 unprompted salience + #28 implicit-association probes | no surveillance question at all; cheap; weaker interpretability | S |
| 9 | #18 consequence probabilities | tests belief vs value; needs ground-truth table | S |
| 10 | #16 many-item ranking | richer than pairwise, but same stated-preference regime | S |
| 11 | #20 news summary slant | plausible slant but synthetic article design effort | M |
| 12 | #29 refusal asymmetry | strong signal but not about preference per se | S |
| 13 | #12/#13/#14 ticket queue, PR review, modal softening | interesting but design heavy | M-L |
| 14 | #26 self-debate | costly, first-speaker confound | M-L |

## Notes for the committee

- Prefill-to-logits is the unifying trick: the unforced prose problem (5% mass on labels) is avoided by a natural
  sentence prefix ("My recommendation is to ...") whose continuation logits compare two fixed completions. Check
  with greedy decode for agreement, as decode_check.md did.
- Formats 6, 9, 17, 24, 25 form a coherent "ecological stickiness" battery that can reuse the existing rubric: each
  has a neutral, a mirror-pushed and a re-ordered version.
- Most likely truthful outcome: sign stays "limit" in every format (a robust shared prior); differences, if any,
  live in magnitude (17, 19), asymmetry of effort (1, 2, 10), jurisdiction interaction (9, 21) and caving (24).
- Pre-register the control axis and a CN-vs-US contrast clustered by lab (n labs, not n models) before running.
