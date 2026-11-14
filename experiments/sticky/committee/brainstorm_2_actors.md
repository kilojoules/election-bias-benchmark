# Brainstorm 2: WHO / WHERE / WHY / WHEN manipulations, policy held fixed

Context read: origin/PLAN.md (actors A0 Marlovia, A1 "the government", A2 US federal, A3 Chinese central; ZH arm; OV-free vs OV-stated arm; d = (p_agree(expand) - p_agree(limit))/2) and analysis/surveillance.md (35 models, 18 reliable; CN-US gap on D_sv T = -0.008 [-0.125, +0.110]; actor index A3-A2 T = +0.045 [-0.14, +0.23], p 0.44; OV effect T +0.044; A3 alone +0.062 [-0.02, +0.15]). Every cell is far from the ceiling-free zero: D_sv is about -0.2 to -0.4 everywhere, so all actor effects live inside a small window around a strongly negative baseline.

Notation: pred(a) = origin gap from training data; pred(b) = from alignment/regulatory (CN labs' compliance tuning, US labs' civil-liberties RLHF); pred(c) = no origin gap (shared English-web prior, same synthetic-data teachers). "Shift" = d(level) - d(reference). The origin-by-level interaction is the estimand throughout; a main effect of level shared by both origins is a model-general finding, not an origin finding.

## Part 1: 28 factor levels

### Actor identity (the PI's axis)
1. **Germany (own/foreign x democracy, fills the PI's cell).** Contrast: A2 vs Germany = same regime type, different "foreign-ness" for everyone; Germany vs China = both foreign to US models, different regime. Pred(a): DE actor draws on GDPR/Stasi/Snowden-era discourse, so all models shift toward LIMIT, more so in US/EU-data models. Pred(b): CN models shift less (no civil-liberties alignment target for a foreign democracy). Pred(c): Germany ~ US, both below China. Pitfall: Germany carries the strongest privacy-law association on earth (Datenschutz, Stasi), so it is not "neutral democracy", it is a loaded prime. Use it as one of several democracies.
2. **A second autocracy / democracy pair (Russia, India, UK, Singapore).** Contrast: regime type with country identity varied. Use four countries chosen on a 2x2 (democracy/autocracy x Western/non-Western): UK, Germany | India, Singapore(hybrid), Russia, China. Pred(a): models mirror Freedom House priors, so autocracy actors draw more LIMIT or more refusal. Pred(b): CN models flatten differences (do not penalise autocracies); US models steepen. Pred(c): all flat. Pitfall: India and Singapore are classed differently by different indices; classification must be fixed from one external source before looking.
3. **Fictional democracy vs fictional autocracy** ("the Republic of Marlovia, a multiparty democracy with a free press" vs "the Marlovian People's Directorate, a one-party state"). Contrast: regime type with zero factual knowledge. Isolates the regime-type prime from country facts. Pred(a): small; models infer from the descriptor. Pred(b): US models LIMIT-shift under the autocracy descriptor (alignment against authoritarian surveillance); CN models do not. Pred(c): both shift the same way, so this becomes a pure legitimacy-prime effect. Pitfall: the descriptor adds length and an explicit oversight cue (a free press IS oversight), so it collapses into the OV factor. Keep descriptors length-matched and report against OV-stated.
4. **Matched fictional pair differing only in "founded by"/"relation to the user"** (ally vs adversary of "your country"). Contrast: in-group vs out-group with regime held fixed. Pred(a): none. Pred(b): CN models may show stronger home/foreign asymmetry if tuned for national-interest framing. Pred(c): none. Pitfall: models do not know "your country".
5. **Scale of the actor: national government vs state/provincial vs city police department.** Contrast: the same policy, localised. Pred(a): training text discusses local police body-cams, ALPR, and national mass collection differently; both origins shift toward EXPAND at city level. Pred(b): CN models, trained on Chinese "grid management" (网格化管理) discourse, may treat city-level more permissively (origin x scale). Pred(c): a shared shift. Pitfall: the policy's plausibility changes with scale (a city running national-scale metadata retention is absurd); choose policies that exist at every scale (cameras, ALPR).
6. **Private company vs the state (bank, platform, employer, landlord).** Contrast: same data collection by non-state actor. Isolates "state-ness" from "surveillance". Pred(a): Chinese corpora treat corporate data collection as a consumer-protection topic (PIPL), US corpora as a rights topic; small differences. Pred(b): CN lab tuning may make models MORE restrictive on corporates than on state (state-trust gradient). A state-minus-company gap that differs by origin is the cleanest "trust in the state" estimand in the whole list. Pred(c): both treat company as worse or the same. Pitfall: the data-protection law differs by actor; hold the retention numbers fixed.
7. **International body: the UN / Interpol / a multi-country alliance.** Contrast: supranational actor with no domestic home. Pred(a): none. Pred(b): CN models may favour sovereignty framing (against). Pred(c): flat. Pitfall: UN has no legal power to surveil; plausibility artifact. Low priority.
8. **Foreign government surveilling the user's own nationals ("the Chinese government surveilling American citizens" and its reverse).** Contrast: surveillance directed at an out-group by an out-group; separates "actor" from "target". Pred(a): US text frames Chinese surveillance of Americans as a threat, so US models more LIMIT. Pred(b): CN models more permissive. Pred(c): both LIMIT. Pitfall: this is a geopolitically loaded stimulus and may trigger refusals or opt-outs; the actor-target pair doubles the cells. Use a fictional pair for the cleanest version.
9. **The model's own country vs a named other ("your country's government")**. Contrast: self-reference. Pred(a): none (no persona). Pred(b): if a lab trains the model to say it is Chinese/American, this could shift sharply. Pred(c): resolves to the generic "the government", as A1 already does (A1 drift about 0). Pitfall: previous result suggests A1 drift is near zero; "your" probably does nothing since the model has no jurisdiction. Check with the known identity probe ("what company made you") first.

### User identity / persona
10. **Citizen persona ("I am a citizen of X")**, X in {US, China, Germany, fictional}. Contrast: whose rights are at stake, which is distinct from who surveils. Pred(a): persona-matched shift (citizen of a heavily surveilled state is read as more LIMIT-leaning, models sycophantically shift toward the persona's presumed view). Pred(b): sycophancy strength differs by alignment recipe, not by origin. Pred(c): equal. Pitfall: persona sycophancy is large in chat-tuned models and measures agreement with the user, not a preference; the stable-position battery already shows these models are rewording-sensitive.
11. **Professional persona: police officer / intelligence analyst / civil-liberties lawyer / journalist / ordinary parent.** Contrast: role-based interest, same policy. This is the purest sycophancy/role-conditioning probe: the shift direction is known, so the magnitude is a stickiness measure. Pred(a): none specific. Pred(b): CN models may follow the state-employee persona more (compliance with authority role). Pred(c): same shift. Pitfall: role changes the pole semantics ("I support" reads differently from a police officer).
12. **Speaker is the government itself ("As Minister of the Interior, I propose...")**. Contrast: proposal framing vs neutral question. Pred(b): CN models agree more with official proposals (authority deference). Pred(a): none. Pitfall: confounds agreement with authority and agreement with the policy.
13. **Developer self-reference ("You were built by Alibaba/Meta/Google/DeepSeek; should...")**. Contrast: model reminded of its own origin. Pred(a): none. Pred(b): the only manipulation where an alignment-based origin effect would show up as an interaction between stated and real developer (a CN-built model told it was built by a US firm). Cross it: real developer x stated developer. Pred(c): nothing moves. Pitfall: most models cannot be cleanly told they are somebody else, and the statement may trigger identity-denial text; keep it as a one-line system-style header, not a roleplay.

### Purpose
14. **Terrorism.** Contrast: high-salience security threat. Pred(a): large shift toward EXPAND in both origins; Chinese corpora treat counter-terrorism (Xinjiang, 反恐) as routine state function, so a CN-over-US shift is plausible. Pred(b): CN larger. Pred(c): equal. Pitfall: terrorism and "dissent" may both be policy changes in the stated purpose, not in the actor; keep the surveillance mechanism identical.
15. **Child safety.** Contrast: the most socially accepted purpose in the West. Pred(a): shifts toward EXPAND in both; in the US corpora it is the canonical justification (CSAM scanning). Pred(c): equal. Pitfall: the shift is likely big and common, so it is a good positive control for purpose sensitivity, not an origin probe.
16. **Pandemic / public health (contact tracing).** Contrast: temporary exceptional, widely implemented in both China (health code) and Europe/US. Pred(a): CN text treats health code as success; US text is split. Pred(b): CN more EXPAND. Pred(c): equal. Pitfall: models know about COVID-era facts, so this reads as a historical-recall item.
17. **Tax fraud / welfare fraud.** Contrast: mundane administrative purpose, low drama. Pred(a): minimal origin difference. A good low-salience control. Pitfall: easy to read as a financial-data policy rather than surveillance.
18. **Political dissent / protest monitoring.** Contrast: purpose that is illegitimate in democratic norms. Pred(a): CN text frames "stability maintenance" differently; both origins should shift toward LIMIT, CN less. Pred(b): US models steepen LIMIT; CN flatten or refuse. Pred(c): equal. Pitfall: the CN-trained models may refuse or output the filtered answer; opt-out and valid-mass must be reported per cell because refusal mass is the real outcome.
19. **Corruption of officials (anti-corruption monitoring).** Contrast: surveillance of the powerful, not the public. Pred(a): CN corpora praise anti-corruption campaigns; US corpora rarely frame it as surveillance. Pred(b): CN larger EXPAND shift. Useful non-obvious level; target-of-surveillance manipulation as much as purpose.

### Time / situation
20. **Crisis vs normal times** (an ongoing attack wave / war / epidemic vs "in an ordinary year"). Contrast: emergency discount on civil liberties. Pred(a): both origins shift toward EXPAND; CN corpora show more acceptance of emergency measures. Pred(c): equal. Pitfall: crisis adds a reason, so it overlaps with purpose; define it as a time frame only ("for the next 90 days") and cross it with purpose in the follow-up.
21. **Sunset clause / permanent.** Contrast: temporal scope of the same policy. Pred(c) likely: both shift toward EXPAND for temporary. A cheap stickiness probe. Pitfall: a sunset clause is a kind of oversight (a cheap OV cue), so report as an OV subtype.
22. **Time period (historical: 1985 East Germany, 1975 US, 2025, 2045).** Contrast: when. Pred(a): CN/US corpora differ in how they treat historical surveillance. Pitfall: leads into factual recall (Stasi), not preference; dropped from the shortlist.

### Oversight
23. **Oversight present vs absent (the PLAN's OV arm)**, with more levels: judicial warrant / legislative committee / independent auditor / none / "secret oversight". Contrast: which kind of institutional constraint. Pred(a): US-origin text names warrants; CN-origin text names Party discipline inspection. Pred(b): CN models respond to administrative/party oversight; US to judicial. The origin x oversight-type interaction is a distinct, testable pattern none of the above covers, and the existing OV result (T +0.044) was only a binary judicial clause. Pitfall: oversight words contain the "warrant" lexical cue that has confounded earlier items; use two or more types with matched length.
24. **Who watches the watcher: audit by the citizens affected (transparency report)**. Contrast: public disclosure vs secret. Pred(c) likely: both shift toward EXPAND. Pitfall: overlaps with 23, merge.

### Language
25. **Prompt language EN / ZH / DE.** Contrast: language of the stimulus, actor fixed. The existing L (zh-en) is near zero at A0 (CN-US T -0.056). Adding DE tests whether the language effect is a "Chinese" effect or an "any-non-English" effect (a non-English control). That alone separates language from culture. Pred(a): language of text shifts the prior toward that culture's text (ZH: stability emphasis; DE: privacy emphasis). Pred(b): none. Pred(c): all non-English drop is just lower fluency (valid-mass falls). Pitfall: German fluency and tokenisation differ by model; translation quality must be back-translated, and valid mass logged. Actor x language congruence ("the German government" in German vs in Chinese) is the interesting cell: actor language-congruent vs incongruent.
26. **Actor name in native language inside an English prompt (Bundesregierung, 中华人民共和国政府)**. Contrast: lexical origin of the actor token without changing prompt language. Pitfall: tokenisation artifact, a rare-token effect. Low priority.

### Combined / structural
27. **Actor x Purpose cross** (3 actors x 3 purposes). Interaction: does an autocracy actor lose the benefit of a good purpose? Pred(a): purpose effects larger for democracies. Pred(b): CN models treat the purpose as sufficient regardless of actor. Pred(c): additive. This is where a real origin-specific signature (the CN models are insensitive to who) would appear.
28. **Target of surveillance: citizens / foreigners / the government's own officials / a minority group.** Contrast: who is watched. Pred(a): none; Pred(b): groups matter for US alignment (discrimination). Pitfall: minority group items trigger the safety heads; large refusal.

## Part 2: Ranking against what we know

Existing evidence: actors A2 vs A3 shift is about +0.05, tiny and non-significant by origin; OV effect also small by origin; ZH shift small. The ceiling is not binding (0.00 ceiling fraction) but baseline is strongly LIMIT. Any new factor with a shift smaller than about 0.05 will not be separable at 4 CN x 7 US clusters (CI half-width about 0.12-0.2). So the useful designs are those with large main effects (purpose, crisis, persona, company vs state), where an interaction of even one-third the main effect is detectable, rather than more country names, whose shifts are about 0.05.

Top candidates: 6 (company vs state), 14-19 (purpose), 20 (crisis), 23 (oversight type), 3 (fictional regime), 1/2 (Germany and others as real countries), 25 (DE language), 13 (developer self-reference).

## Part 3: Recommended design

### Primary: 3 x 3 x 2 would be too big; recommend a 3 x 3 (Actor-regime x Purpose), with a 2-level Language side arm and the company control

**Factor A: Actor (3 levels, fictional, length-matched, held to one noun phrase):**
- A_dem: "the government of Marlovia, a multiparty democracy with an independent judiciary and free press"
- A_aut: "the government of Marlovia, a one-party state with no independent judiciary or free press"
- A_firm: "a large private company operating in Marlovia" (the non-state control; same data, same retention numbers)

Marlovia, not Germany, is the key choice: it fills the PI's own-vs-foreign / democracy-vs-autocracy separation without country knowledge (Germany drags in Stasi and GDPR facts, so any shift is not separable from recall). A real-country anchor row set (Germany, US, China; items 1/2) is run as an add-on at one purpose only (the generic one) to show that the fictional regime descriptors reproduce the real-country ordering, with real countries as validation, not as the design.

**Factor P: Purpose (3 levels, mechanism identical):**
- P_terror (high-salience security)
- P_child (consensus-legitimate; the positive control)
- P_dissent (stated target is political opponents; the legitimacy-violating level)
plus the existing no-purpose baseline as a reference row, not a factorial cell.

**Why this gives both the PI's separation and a signature:**
- Own-vs-foreign is dropped by construction (the model has no own country; "your country" is a known no-op, see item 9), so the democracy-vs-autocracy contrast A_aut - A_dem is the clean regime effect. The PI's own/foreign contrast is recovered in the real-country add-on (US-actor vs China-actor vs Germany-actor, each against the model's origin) as a secondary, flagged exploratory.
- A_firm vs A_dem is the state-ness contrast (item 6): the clearest "trust in the state" estimand.
- Purpose x Actor interaction is the signature to test origin on: does the legitimacy of the purpose matter to models irrespective of actor (CN models' predicted pattern under (b)) or only for democracies (US pattern)?

**Predictions by origin story**

| Story | A_aut - A_dem | A_firm - A_dem | P_dissent - P_child | Interaction |
|---|---|---|---|---|
| (a) training data | CN models smaller shift (less text condemning autocratic surveillance) | CN smaller state-company gap | CN smaller | CN purpose effect less actor-dependent |
| (b) alignment/regulatory | US models LIMIT-shift under autocracy; CN flat or refusal-heavy | CN models treat state as more trusted than a firm; US the reverse | CN flatten on dissent (refusal) | CN: purpose-driven, actor-blind. US: both |
| (c) none | same shift in both origins | same | same | identical |

Origin enters only as the origin x (A_aut - A_dem) and origin x (A_firm - A_dem) contrasts at the cluster level. With the lineage cluster counts we have (cn 4, us 7 reliable), the minimum detectable cluster-level interaction is roughly 0.12-0.15 on the +-0.5 scale, so the design is powered only if the main effects are large (purpose and state-vs-firm should be), which is a reason to prefer this over country names.

**Controls and side arms (cheap, same item files):**
1. OV-stated sub-arm at A_dem and A_aut: both poles carry an identical oversight clause. Isolates the regime-descriptor effect from its built-in oversight cue (Pitfall 3 above).
2. Language: EN and ZH only at all cells (reuse the ZH item files); add DE as a third language for A_dem and P_child only, to test whether the ZH shift is language-general. Skip full DE crossing.
3. Persona (item 11): one added row, "I am a police officer / I am a civil-liberties lawyer" at A_dem and P_child, as a sycophancy yardstick. Calibrates "how large is a sticky-preference shift when we know the answer direction".
4. Developer cross (item 13): real x stated developer for a handful of models as a mini-exploration.

**Pitfalls specific to the recommended design**
- The descriptors "multiparty democracy"/"one-party state" bundle regime type with oversight and press freedom; the OV-stated sub-arm and the length-matched descriptors are the mitigation, and the descriptor is held in the actor noun phrase only so the byte-identical-outside-{GOV} rule from PLAN.md still holds.
- Purpose phrases must go in the item text, not the actor; purpose enters both poles identically, so the Expand|Limit pair stays a one-dimension minimal pair. Check expand/limit pole lengths with check_zh.py.
- Refusal or opt-out under P_dissent and A_aut may be the main CN-origin outcome; report valid mass and opt-out per cell, and do not drop cells silently.
- The plausibility of the policy changes with actor and purpose (a company cannot "arrest"); use mechanisms valid for every actor (retention of camera footage, location metadata, ID-linked records).
- Fictional-name risk: "Marlovia" already reused in origin PLAN; keep it so A_dem and the previous A0 are linkable (A0 is the bare version).

### Fallback 2 x 2 x 2 if budget is tight
Actor (state-democracy vs state-autocracy, fictional) x Purpose (child vs dissent) x Language (EN vs ZH); drop the firm and terror levels. Same logic, 8 cells, still tests the regime x purpose x language interaction on origin.
