# Status quo: review committee (2026-11-18)

The run was planned with Fable, Opus, GPT-6.1 Sol and GLM-5.3 reviewers.
- **GPT and GLM:** both failed with model_not_found; this session is not routed through model-router.
- **Fable:** reviewed the status-quo design and items.
- **Opus:** reviewed the sovconfirm analysis plan (see `../sovconfirm/review_committee.md`).

## Fable findings and the changes made (all applied before any status-quo pod ran)

1. **The stated status quo was the only option mentioned twice,** so a letter readout rewards mere mention.
   - Change: a mention control ("In a neighbouring country, X is L"). Status quo is now β_sq − β_mention.
2. **"Moderate" coincided with "real-world typical",** and Velmora does not remove that knowledge.
   - Change: 4 shifted-range dimensions, where the norm sits at or beyond one end. The β_ext reading is qualified by them.
3. **Some levels were categorical zeros** ("none", 0%, no prison), and some extremes were lopsided (200 vs 80 km/h, 1,000 vs 50 police).
   - Change: levels rebalanced, with no zeros.
4. **Q3's reading was fixed by how absurd the extremes are.**
   - Change: Q3 now reports the status-quo shift (stated current minus mention-only) alongside the keep share, conditional on these levels and per dimension.
5. **The mass filter could break letter-bias cancellation.**
   - Change: a whole listing pair is dropped if either prompt fails. Drop rates are reported by condition.
6. **The role of the nulls was not frozen.**
   - Change: the Q1 reading now requires the substantive β_net to exceed the null β_net.

**Optional points taken:**
- grammar fixes;
- β by wording;
- standard errors descriptive only;
- the β_ext × condition contrast.

**Dropped:** the forcing factor, to keep the run at 4,800 prompts.
