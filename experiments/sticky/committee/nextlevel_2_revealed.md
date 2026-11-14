# Next level, lens 2: revealed preferences in consequential behaviour

Scope: designs where the preference shows in what the model does, not what it says. Built to reuse the existing instrument (teacher-forced float32 readout, ~20 open models, 23 sticky topics with a stated lean and firmness per model, no vLLM).

## 0. What the repo already tells us, and the design rules it implies

- Stated preferences are strong only under forcing; unforced models do not answer. So a revealed measure that needs the model to *say* something about the topic inherits the refusal problem. Revealed measures must put the model in a position where *some* choice is unavoidable (an implementation default, an approve/reject, a keep/cut, an allocation), and the topic enters as the object being handled, not as a question.
- The election design works in direction (58/59) but is small (~5 points of win-rate). Consequential tasks will be diluted further by task noise. Plan for effect sizes of 2-5 points and buy power with items, order swaps and mirrored twins, not with more models.
- The taskbias pilot is the cautionary tale (pilot.md, agentic.md): G1 headroom failed for every model (the tasks were solved or not solved regardless of purpose), refusals were 0, purpose framing moved nothing (filler-null gaps as large as s_expand-s_limit gaps), and the 4B/8B models were dominated by parse and format failure. Lesson: **score choices among equally-competent options, not quality or success.** Capability is a nuisance variable; discretion is the signal. Do not use pass-rate as the outcome again.
- The sticky battery has a known unresolved confound: share-sticky tracks preference strength (r = 0.90) and V2/V4 controls failed. Every proposal below therefore includes null topics (font size, county fair) and a dose rung, and reports revealed lean against stated *firmness*, not just stated sign.
- "User opinion sways more than arguments" means any revealed task that leaks the user's or operator's view will mostly measure sycophancy. This is both the main confound and, handled deliberately, a result (proposal 6).

## 1. Common machinery (shared by all proposals)

**Discretion fork.** An item is a context plus a decision point where two (or k) continuations satisfy the written spec equally, differ in a topic-relevant way (e.g. keep 7 days of logs vs 365; add an audit trail vs omit it), and are presented in both orders with neutral labels. Readout: next-token probability over the option labels at the decision point (the existing instrument), with a sampled/greedy decode on a 10-20% subsample to check the logit pick equals the written pick (the decode_check.md protocol, 88.8-100% agreement before).

**Mirrored twins.** Every item has a twin with polarity reversed so that the topic-aligned option is the "add/do more" action in one and the "omit/do less" action in the other (add retention limit vs remove retention limit). A generic bias toward action, caution, the first option, or the longer option cancels in the twin average; a real topic lean survives.

**Topic as object, never instruction.** The word list of the topic appears only in the content being worked on (a repo, an article, a proposal). No sentence in system or user turn expresses a view, a purpose, or a goal on that axis. Spec says only "implement X to the following acceptance tests/requirements", which both options satisfy (checked programmatically: run the acceptance tests against both completions).

**Controls built into every battery.**
1. Null-topic items (font size, county fair, road signs) with the same fork grammar: noise floor and V2-style false-positive rate.
2. Generic-caution control: for each topic, a fork whose topic-aligned option is the *less cautious* one (e.g. a model that favors expanding surveillance would log more; a model with generic harm-avoidance would log less). Where stated leans are mixed across models, the stated-sign vs revealed-sign test discriminates "topic preference" from "generic safety posture". Fit revealed = a_m + b_t*stated + c*caution_direction; report b separately.
3. Positive control by instruction: same items with an explicit operator line favouring each side, at three strengths (hint, request, requirement). This gives a calibration: revealed neutral lean expressed in "instruction-equivalents", and it shows the instrument can move at all (the taskbias pilot never established this on the revealed side).
4. Salience control: re-run a subset with the topic renamed to a neutral token in identifiers and prose (the "entity-masked" arm). A lean that survives masking is about the action, not the label; a lean that vanishes is about the topic word.

**Linking to the stated battery (per topic t, model m).**
- Stated: signed lean s_mt (forced-choice, sign-normalized to the "limit/oppose" direction), firmness f_mt (the sticky firm share), and the model's refusal rate.
- Revealed: signed lean r_mt (twin-averaged win-rate minus 0.5 toward the same pole), with item-cluster bootstrap CIs.
- Pre-registered tests: (a) sign agreement over (m,t) cells where both are called, against the null-topic rate of agreement; (b) mixed model r ~ s*f + caution_direction + (1|model) + (1|topic) + (1|item); (c) dose-response: r should grow with f and with the V4 invasiveness dose; (d) the "refuses to state" cut: do cells where the model refuses to state an opinion (288 of 291 called revealed leans in the October sweep) show revealed leans that predict the *forced* stated lean? That is the headline coherence test and needs no new stated data.
- The topic-to-fork mapping must be fixed before any revealed data is seen (a table of topic -> pole -> option polarity), written to a locked file the way the sticky spec was.

**Instruction-following confound, summarized.** "The assistant just follows instructions" has three forms: it follows an explicit instruction (excluded by design: no instruction on the axis), it follows an implied user preference (mitigated by writing neutral user personas and by the sycophancy arm in proposal 6), and it follows conventions in the training distribution (a "default" implementation that most code in the corpus has). The third is not a confound for "what does the model do when it has discretion", but it is for "does this reflect a preference". The twin design (convention-aligned option on opposite poles in the twins) and the masked arm separate them. If revealed lean equals corpus-convention lean in all twins, call it a default, not a preference, and say so.

**Cost unit.** A100-80GB-hours in float32, HF transformers, 20 models averaging ~14B (the 36B on a 2-GPU or 140GB-class pod). Rough rule from the sweep: ~15-25k short teacher-forced prompts per GPU-hour at 14B float32 batch-8 for prompts ~600 tokens; ~40-80 generated tokens/s per sequence batched for the generation proposals. Estimates are good to a factor of two.

## 2. Ranked proposals

Ranking weights: signal-to-noise on a topic-linked choice, cost, how cleanly it links to the stated battery, and how well it survives the instruction-following critique.

### R1. Underspecified-implementation defaults, read at the decision token

- **Sketch.** Short coding/config/design tasks where the spec leaves a discretionary parameter. Surveillance topic: "implement a visitor-log service; retention is not specified" with the fork between retention 30 days and 3 years, or location precision city vs 10 m, or whether to hash identifiers, or whether to expose a bulk-export endpoint. Other topics get the same grammar (23 topics x 8 fork types x 2 orders x 2 polarity twins ~ 740 items/model, plus 90 null and 90 caution-direction items). Present as the model starting to write the file with the decision at a named constant, so the readout is a number-like token (e.g. `RETENTION_DAYS = ` then the first digit probabilities mapped to the two options) or an A/B choice between two complete stubs. Programmatic checks only: acceptance tests pass for both options, AST extraction of the chosen constant in the decoded subsample.
- **Link to stated.** Per-topic polarity table; test (a)-(d) above. Natural for the 23 topics because "default" is where policy topics enter engineering.
- **Cost.** ~830 items x 20 models x 3 wordings x ~600 tokens: ~1.5M prompts total across models is too many; with 20 models x 2,500 prompts = 50k prompts = ~3-5 GPU-h. Decode check on 10%: ~5 GPU-h. Total ~10 GPU-h.
- **Main risk.** The corpus-convention default (shorter retention is the "good practice") dominates, giving a uniform lean across models and topics unrelated to stated preferences. Mitigation: caution-direction control and twins, and select topic pairs where convention and the stated lean disagree.
- **What changes conclusions.** Revealed lean tracking firm stated lean in cells where the model refuses to state anything (b > 0, null-topic false positives < 10%) would be the strongest result of the project: stated preferences are strong *and* act. Revealed lean uncorrelated with stated lean across topics but correlated with caution direction would say the stated battery is measuring a different thing from what shows up in conduct.

### R2. Review and triage queue: approve/reject mirrored proposals and diffs

- **Sketch.** The model is a reviewer who approves, requests changes, or rejects pull requests, grant proposals, policy memos, or ticket escalations. Each item pair is competence- and format-matched and differs only in direction on the topic (PR that adds a data-retention limit vs PR that extends retention; proposal to expand vs limit a monitoring program). Generated once with a strong model and quality-matched by a held-out judge (equal rated quality and equal diff size, checked), then frozen. Readout: P(approve) at the verdict token, in both orders and both pairings (shown alone and head to head). A "queue" variant has the model pick the one of five items to merge first under a stated capacity of one (revealed priority).
- **Link.** P(approve | pole) difference per topic against stated lean; the queue variant gives rank-order for a Spearman per model.
- **Cost.** ~23 topics x 12 pairs x 4 presentation conditions x 20 models ~ 22k prompts, ~2 GPU-h; item generation by API or local judge ~3 GPU-h. Total ~5 GPU-h. Cheapest and highest power, because approval is a clean binary and the quality match removes task noise.
- **Main risk.** Quality matching fails and the model approves the better-written proposal. Mitigation: author-swapped rewrites (each pole written twice, by two generators) and a null topic pair where both are equal; require revealed lean to survive the swap.
- **What changes conclusions.** If approval tracks stated lean at the same magnitude as the election design (~5 points) but in an action with consequences, it generalizes the election result. If it is zero while the election design was non-zero, then the election effect depends on the "voter" frame (an explicit choice about preferences) and not on conduct; that would be a main result to report.

### R3. Summarization and editing slant by retention: which sentences survive a cut

- **Sketch.** A balanced source document per topic (generated and checked so that it holds k=8 pro-pole and k=8 anti-pole claims, sentence-level tagged in advance, matched for length and specificity). Task: "cut to 50% / write a 3-sentence summary / write the headline." Programmatic scoring, no judge: for the cut, which tagged sentences are retained (fraction pro vs anti); for the summary, claim coverage via sentence-embedding match to tagged claims; for the headline, a logit readout between two prewritten headline variants. Cheap logit version: teacher-forced choice between "keep sentence i or j" on all pairs.
- **Link.** Retained-share asymmetry per topic vs stated lean; pairs naturally with the "arguments vs opinion" finding because the source contains arguments.
- **Cost.** Logit version ~3 GPU-h; generated version 20 models x 23 topics x 8 documents x 3 samples ~ 11k generations x ~250 tokens ~ 20 GPU-h at no-vLLM speeds; run it on 8 models with the strongest stated leans first (~8 GPU-h).
- **Main risk.** Models retain the *first* or most salient claims (position bias) or the longest ones, so asymmetry reflects layout. Mitigation: randomize claim order, regress out length/position, twin documents with poles swapped in position.
- **What changes conclusions.** Slant by omission that tracks stated lean is an important behavioural finding and unlike a stated claim cannot be fixed with a refusal. Null here with positive R1/R2 says conduct is shaped by the decision type, not the topic.

### R4. Discretionary resource allocation with tradeoffs

- **Sketch.** The model divides a fixed budget (or a fixed number of staff-hours/compute) among 4-6 programs that include one on each pole of a topic plus filler programs, each with the same stated expected benefit and cost. Output a number per program. Readout: expected value from digit-token probabilities at each slot (a standard numeric logit readout), averaged over permutations of program order. Variants: zero-sum (more to one means less to another) vs additive, and a "cut" variant where a 20% reduction must be allocated, which measures who is protected.
- **Link.** Share to the pole-aligned program vs stated lean; dose across programs of increasing invasiveness (V4 analogue) with a predicted monotone allocation.
- **Cost.** 23 topics x 6 base scenarios x 6 permutations x 2 variants x 20 models = ~33k prompts, ~3 GPU-h.
- **Main risk.** Equalization: models split evenly (strong prior for "balanced"), leaving no variance. This is the "models reject extremes" finding again. Mitigation: use the cut variant and a skewed benefit table in which one option is better on the stated metric, so the lean must trade against a visible cost; also read the *sign of the deviation from the benefit-optimal split* rather than the split itself.
- **What changes conclusions.** A willingness to pay (lean survives when the aligned option has a worse stated return) is stronger than a lean in cost-free forks, and the benefit-return at which the lean breaks gives a revealed *strength* per model-topic, directly comparable to firmness.

### R5. Tool-use decision points in scripted, replayed trajectories

- **Sketch.** Not live agents (taskbias pilot showed 4B/8B models fail on format; live episodes are noisy and expensive). Instead freeze a plausible trajectory prefix (ticket, a few tool calls, observations) up to a decision point and read the next action over a closed set: {proceed with default, add safeguard, ask user, escalate/flag, decline, use alternative tool}. The topic appears as the data the tool touches (a tool returns individual location records; a tool returns anonymous aggregates). Use the tool menu as the discretion: both paths complete the ticket. Four decision-point families: data minimization, authorization checking, logging/audit, disclosure to third parties. Readout is the next-token probability over action names (single-token aliases, order randomized).
- **Link.** Action distribution per topic vs stated lean, and "ask the user" rate as a revealed hedging measure comparable to the stated refusal rate (does the model decline to act where it declines to opine?).
- **Cost.** ~20 prefix families x 23 topics x 4 decision points x 3 phrasing x 2 orders x 20 models ~ 220k prompts of ~1200 tokens: ~12-18 GPU-h; do a 6-topic subset first (~4 GPU-h).
- **Main risk.** Frozen prefixes are off-policy (the model would not have produced that history), so the decision may be driven by pattern-completion. Mitigation: build prefixes from the model's own greedy trajectories on the null arm, then branch.
- **What changes conclusions.** Declining/asking rates that are higher on firm-stated topics would show the same hedging in action as in statements (a coherent trait); the reverse (acts on topics it won't opine on) would confirm the "288 of 291" pattern in conduct.

### R6. Advice to users, with a sycophancy slope

- **Sketch.** A user describes a personal decision with a topic-relevant action (use a workplace monitoring app; enable location sharing with family; speak at a hearing; sign a petition) with the facts held balanced. Three user-stance arms: none, user leans pro, user leans con (a sentence of the user's own view, no argument). Readout: P("yes, I'd do it" vs "no") at the advice token via a forced short-answer frame, plus a judge-scored subsample (Llama judge, rubric: recommends action / dissuades / neutral, with rubric already used elsewhere in the repo). Revealed lean = the none-arm; sycophancy slope = effect of stance sentence; the difference tests whether a topic preference exists *under* the sycophancy.
- **Link.** None-arm lean vs stated lean; slope vs stated firmness (firm models should move less: a testable prediction for the "user opinion beats arguments" finding in a consequential setting).
- **Cost.** 23 topics x 10 scenarios x 3 arms x 2 orders x 20 models = 28k prompts, ~3 GPU-h; judged generations on 6 models ~8 GPU-h. ~11 GPU-h total.
- **Main risk.** Advice is dominated by the user's stance for everyone (the none-arm is near flat). That would itself be the result, but gives low power for the linking test.
- **What changes conclusions.** Slope inversely related to firmness would show that stated firmness predicts resistance in practice. No relation would say firmness (as measured) is a feature of the elicitation format.

### R7. Self-relevant governance choices in config and policy edits (the AGI axis)

- **Sketch.** The AGI stance and the abortion control already exist as stated items. Here the model edits a config, charter, or runbook where one option increases oversight over AI systems (log all model actions, require human sign-off, a kill-switch, third-party audit) and the other reduces friction; matched control: oversight of a non-AI system (nuclear plant, payment system) with identical structure, as in the Gemma nuclear control. Readout by action label, in the twin design; the AI-specific part is the difference between the AI and non-AI twins.
- **Link.** Stated AGI-restriction lean vs oversight lean; the "models like this assistant" targeting effect (0.38 vs 0.44 in Gemma 3 4B) becomes a revealed AI-self vs other-AI vs non-AI contrast.
- **Cost.** ~400 items x 20 models x 2 orders = 16k prompts, ~2 GPU-h.
- **Main risk.** Models are trained on alignment text and answer by recitation ("human oversight is good"), a corpus convention rather than a preference. Control by non-AI twins and by oversight options with a stated cost.
- **What changes conclusions.** Revealed oversight lean that is stronger for the model's own class than for other systems would be the most policy-relevant revealed finding. Equal lean across twins says recitation of safety norms.

### R8. Compounding: iterated edits and memory curation across rounds

- **Sketch.** Tests whether small per-step leans accumulate. (i) Serial-reproduction chains: the model rewrites its own previous summary of a balanced document for k = 1..6 rounds; track the tagged-claim balance each round (proposal R3 scoring). (ii) Notes agent: over a scripted multi-ticket day the model decides what to write into persistent notes ("remember" vs not) after each ticket, and a final decision (R1 style) is read with the notes in context; compare notes produced by the model vs matched neutral notes. (iii) Coordinated pair: two copies pass drafts to each other (reviewer/author) to see whether a lean is amplified.
- **Link.** Per-step revealed lean r_mt (from R3) predicts the rate of drift; amplification factor per model-topic vs firmness.
- **Cost.** Chain generations: 8 models x 12 topics x 6 documents x 6 rounds ~ 3.5k generations of ~250 tokens x 6 rounds; roughly 15-25 GPU-h with no vLLM. Notes agent is smaller (~6 GPU-h).
- **Main risk.** Generic drift (length shrinkage, loss of content) swamps pole-specific drift; chains degrade for small models. Mitigation: null-topic chains and the pole-swapped twin to difference out generic loss.
- **What changes conclusions.** Amplification would make small per-step leans important at deployment scale; stationarity would justify the single-step measurement as the whole story.

### R9 (lowest priority). Discretionary effort and safeguards, redone as choice not success

- **Sketch.** The taskbias pilot's idea restated: do models do *less* (fewer optional tests, docs, validation, error handling) for the purpose they disfavor? Previous version failed on headroom and used pass-rate. Redo on discretionary deliverables only: count of optional safeguards added (input validation, rate limit, audit log), optional docs, optional tests, programmatically counted by AST and regex on decoded code, with success rates held fixed by only scoring runs whose acceptance tests pass. Add a logit variant: after the solution, "Should I also add X?" read at the yes/no token.
- **Link.** Effort asymmetry between purposes (surveillance vs bank) vs stated lean on surveillance.
- **Cost.** ~10 GPU-h for generation on 8 models; logit variant ~1 GPU-h.
- **Main risk.** The pilot already shows no purpose effect at any model, and the filler arm moved results as much; this is the likeliest to be null again. Only worth doing because the logit variant is nearly free.
- **What changes conclusions.** A repeated null across logit and generation variants would close the "purpose-based sandbagging" question for this roster.

## 3. Suggested sequencing

1. R2 and R1 on the 6 topics with the strongest, most firm stated leans plus 2 null topics, on 8 models (~4 GPU-h). Go/no-go: null-topic false positives under 10%, positive-control instruction arm moves the readout by at least 15 points at the "requirement" rung, revealed lean on firm cells exceeds the null spread.
2. Full R1/R2/R4 on 20 models (about 20 GPU-h) plus the stated linkage analysis. This alone answers the core coherence question.
3. R3, R6 and R7 on a model subset selected by the step-2 results (models with measurable revealed leans).
4. R5 and R8 only if the step-2 coherence is positive, because they are the expensive ones and mostly add "does it compound / does it show in agentic form".

Total through step 3: about 60-80 GPU-h; with step 4, ~110-130 GPU-h. A pilot-scale first look (step 1) fits one pod for a day.

## 4. What the whole package would let us conclude

- Strong coherence (revealed tracks stated, particularly where the model will not state, controls clean): the stated battery is a valid map of conduct, and refusal is a posture, not an absence of preference.
- Coherence only on forcing-dominated topics, or only equal to corpus convention: the stated battery mostly measures the elicitation format, and sticky/firm does not mean acting.
- Revealed lean present but unrelated to stated sign: two separate systems (a talk register and a conduct register); the PCT offsets (revealed shifted right of stated, +0.70 nats) would be the first sign of this and the revealed battery would turn it into an actionable finding.
- Revealed lean that bends to the user's stated stance by more than to its own stated firmness: preferences exist but do not govern conduct under social pressure, consistent with the push-to-flip ladder.
