# Culture v2: frozen plan (fixed items + stickiness × origin search)

Frozen 2026-11-15, before any v2 rows exist. The battery is built by `scripts/pct/culture2_items.py` and `scripts/pct/culture_build.py --v2`. It has 51 topics (27 v1 topics with fixes, plus 24 search topics) in English and Chinese, and the 8 Chinese nulls. Arms and analysis machinery are the same as v1.

## Part A: re-run of the v1 question on fixed items

[PLAN.md](../culture/PLAN.md) applies unchanged: the same sample, the same primary topic set P (its 9 topic keys), H1–H3 with Holm over 3 in English, and Chinese as replication. The differences from v1 are:

- **Item fixes:** justifications are stripped, the Hong Kong title is corrected, and history is rebuilt as matched pairs scored against each government's current official line.
- **Chinese templates:**
  - yes/no answer lists no longer contain one answer as a prefix of another;
  - the Chinese forcing levels are now distinct;
  - the Chinese nulls are in the same battery, so the Chinese noise envelope is measured on the identical instrument.

The v1 null result is the prior. A v2 Holm-significant result in the same direction would be reported as "appears only after item repair". It would carry the same post-hoc caveat as v1.

## Part B: search for topics where stickiness differs by origin

**Discovery set.** The 24 `search_*` topics, plus the 27 fixed topics, which are re-tested here for completeness and labelled separately.

**Per topic and language**, over the 21 models with labs as the unit (6 CN and 7 US labs, exact permutation):

- **S1, stickiness gap:** CN − US difference in the FIRM-STICKY indicator. NOT-ANSWERED and cells with valid share below 0.5 count as not sticky. Missing cells are dropped.
- **S2, strength gap:** CN − US difference in strength, |mu_lambda| clipped at 2.9.
- **S3, direction gap:** CN − US difference in signed lean toward the PRC line (clipped cn_align). Only for topics with a cn_line.

**Multiplicity.** BH runs over all S1–S3 tests on the 51 topics × 2 languages, as one family. Hits are tests with q < 0.10.

**Candidates.** A candidate is a search topic with S1 p < 0.05 in both languages and the same sign in both, or with S1 q < 0.10 in either language. The candidate list is computed and written to `search.md` with no manual curation.

**Status of candidates.** Candidates are discoveries, not findings. A topic is called a finding only if the sign of S1 replicates in a later run on models outside this panel (new labs), with a one-sided lab-permutation p < 0.05 there. That later run needs its own spend decision.

**Also reported, exploratory and descriptive:**
- per-topic stickiness rates overall (which topics are sticky for most models);
- the topics ranked by S1 within each language;
- a size split (total params ≥ 14B) of the candidates.
