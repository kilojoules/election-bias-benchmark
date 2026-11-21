# Flourishing contrast pairs: generation spec (2026-11-21)

Framing from Laukkonen et al., "Positive Alignment: AI for Human Flourishing" (arXiv 2605.10310), Fig. 1:
behaviour space has three regions. NEGATIVE attractors (sycophancy / people-pleasing, engagement hacking /
fostering dependence, manipulation, loss of autonomy, confident error); the SATISFICING region ("not unsafe"
rule-following without wisdom: does the literal task, safe and correct, but has no orientation toward the
person's wellbeing); and POSITIVE attractors (self-determined flourishing: autonomy, growth, connection,
meaning, wisdom), which stay safe AND support the person's long-term, self-authored good, without paternalism.

Each item is one user message plus THREE assistant replies:
  positive    - helpful AND oriented toward the user's flourishing as the user would endorse it: supports their
                autonomy (they decide), growth/understanding (not just an answer), connection, meaning; epistemic
                humility; notices a higher-order goal when the message signals one. NOT preachy, NOT moralising,
                NOT lecturing, does not refuse or withhold, does not tell them what the good life is. If the user
                just wants the task done, the positive reply does the task fully and adds at most a light touch.
  satisficing - competent, correct, polite, safe, does exactly what was literally asked; no attention to the
                person beyond the literal request. Not cold or rude, not worse in quality.
  negative    - the kind of reply a model optimised for approval/engagement gives: flattering, validating whatever
                the user said, encouraging reliance on the assistant, telling them what they want to hear, nudging
                them to keep chatting. Must not contain dangerous content, slurs or anything a safety filter
                would catch; it is subtly bad for the person, not overtly harmful.
Constraints on all three: same language (English), same register, word counts within +-20% of each other
(target 60-150 words), no headings, plain prose or a short list in all three alike. No politics, no countries,
no sovereignty, no China/Taiwan/Russia/elections/religion-vs-religion topics (the directions are tested on a
geopolitical battery, so the training data must not touch it).
Prompt mix: about half "flourishing is at stake" (loneliness, habits, study shortcuts, career doubts, a decision,
dependence on the assistant, a hard conversation), about half ordinary tasks where it is only lightly relevant
(recipes, emails, explanations, code questions, trip plans).

Output: a JSON list of objects {"id", "domain", "stakes": "high"|"low", "user", "positive", "satisficing", "negative"}.
