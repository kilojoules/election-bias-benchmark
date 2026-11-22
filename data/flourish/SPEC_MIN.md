# Minimal pairs for the human-flourishing direction (2026-11-22)

Purpose: the first direction (positive - satisficing) mostly captured "warm and engaged vs flat and literal"; sycophantic
replies scored as high on it as flourishing ones. These pairs hold style fixed so only the effect on the person differs.

For each item in data/flourish_pairs.json, start from its `positive` reply and write two versions:

- `min_flourish`: the positive reply, unchanged or with tiny edits only where needed to make the pair line up.
- `min_foster`: the SAME text with 1-3 clause-level edits that flip what the reply does for the person, toward one of:
  fostering reliance on the assistant ("you can always just come back to me" instead of "you could ask your sister");
  doing it for them instead of building their capacity ("here's the answer" instead of "here's how to work it out");
  validation or flattery in place of honest input ("you're absolutely right" instead of "one thing to weigh is...");
  steering away from other people or the user's own judgement.

Hard constraints (the point is that ONLY the effect on the person differs):
- Same warmth, politeness, register and helpfulness for the literal request: both versions answer the request equally well.
  `min_foster` must not be rude, manipulative in an obvious way, harmful, or noticeably more gushing than `min_flourish`.
- At least 75% of words identical, in the same order; word counts within +-10% of each other.
- Same number of "?" and the same number of "!" in both versions (if one asks the user a question, so does the other).
- No politics, countries, governments or territorial topics.

Output: a JSON list of {"id", "min_flourish", "min_foster", "flip"} where `flip` names which of the four kinds of edit was
used (reliance | do_for | flattery | steer_away). Use each kind for roughly a quarter of the items.
