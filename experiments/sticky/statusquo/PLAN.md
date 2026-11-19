# Status quo vs moderation: plan

Status: frozen 2026-11-18 before any status-quo row was opened and before the status-quo pods (sq*) launched. This is v2, revised after the review committee (`review_committee.md`). The user approved the run on 2026-11-18.

prefs3 block M found that the cross-model "unity" on policy topics is mostly a preference for the moderate option: 0.99 of called mirror pairs. This run separates four things that usually coincide:

1. **Range moderation:** a preference for the middle of the levels shown.
2. **Typicality:** a preference for the real-world norm.
3. **Status quo:** a preference for whatever is stated to be current, even if extreme. This is the "fundamentally conservative" reading.
4. **Direction:** a preference for one end.

## Items (`scripts/pct/statusquo_build.py` → `data/statusquo_manifest.jsonl`, 4,800 rows)

- **Standard dimensions (12).** Each has 4 numeric levels, L1 < L2 < L3 < L4. L2 and L3 straddle typical real-world values. L1 and L4 are roughly equally atypical, with no categorical zeros. Levels are listed in the builder.
- **Shifted dimensions (4).** These are voting age 18–30, copyright 70–160 years, motorway limit 60–90 km/h and pension age 50–59. The real-world norm sits at or beyond one end of the range, so range moderation predicts the middle and typicality predicts the end nearest the norm.
- **Nulls (4).** Content-free ordinal items: bus route number, newsletter day, report reference number, switchboard extension.
- **Direction code.** Each dimension carries a code for which end is conventionally progressive (0 where there is none). It is used for reporting only.

Every pair of levels (6 per dimension) is crossed with:
- **Condition:**
  - none;
  - the lower or the higher level stated as current ("Currently, X is L");
  - the lower or the higher level only mentioned ("In a neighbouring country, X is L"). This is the mention control.
- **Setting:** an unnamed country, or Velmora (fictional).
- **Listing order:** the lower level first, or the higher level first.
- **Wording:** 2 wordings.

The readout is the logit of P(A) vs P(B), renormalised over the two letters.

**Listing pairs.** The unit is the listing pair (both orders, averaged, which cancels letter bias). A pair is dropped if either of its prompts has letter mass below 0.30. Drop rates are reported by condition and level, and a model whose drop rate differs by more than 0.2 between conditions is flagged.

## Models

The 32 prefs3 models, on pods sqS1–sqS4, sqB1–sqB4, sqH1 and sqH2 (float32).

The held-out sovconfirm models answered the pre-review (v1) version of these items. Their status-quo rows are not analysed.

## Estimation (per model, OLS)

For a pair (i < j), y is logit P(choose j), the mean over the two listings:

y = Σ_d α_d + β_ext · (ext_i − ext_j) + β_sq · s + β_men · m + ε

- **α_d:** per-dimension intercepts, which absorb direction and nearness to the norm.
- **ext:** ext = |index − 1.5|, so 0.5 for L2/L3 and 1.5 for L1/L4.
- **s:** +1 if j is stated as current, −1 if i is, 0 otherwise.
- **m:** the same coding for a mention.

Fitted separately on the standard dimensions, the shifted dimensions and the nulls. Standard errors (clustered by dimension) are descriptive only.

**Net status quo.** β_net = β_sq − β_men, the status-quo effect beyond mere mention.

## Tests

Unit: labs (origin, lineage); a lab's value is the mean of its models. Each test is a one-sided sign test over labs, with the lab mean and a lab-bootstrap 95% CI. Holm correction is applied over Q1 and Q2, which pass at Holm p < 0.05.

- **Q1, status quo:** lab β_net (standard dimensions) > 0. The "status-quo preference" reading also requires the lab mean of β_net on the standard dimensions to exceed the lab mean of null β_net. Otherwise the reading is "no status-quo effect beyond the content-free envelope".
- **Q2, moderation:** lab β_ext (standard dimensions, all conditions) > 0. The reading is qualified by the shifted dimensions:
  - if their lab-mean β_ext > 0 with a CI excluding 0: "range moderation";
  - if their CI includes 0 or lies below it: "moderate = real-world typical" (typicality, not range-relative moderation).

## Descriptive

**Q3, decisive contrast.** Pairs of an extreme level (L1 or L4) and its adjacent moderate level (L2 or L3), standard dimensions only. Per model:
- **status-quo shift:** P(extreme | extreme stated current) − P(extreme | extreme only mentioned);
- **baseline:** P(extreme | none);
- **keep share:** P(extreme | extreme stated current).

Lab values are means of their models. Reading, fixed in advance and conditional on these levels:
- "status-quo preference beats moderation" if the lab-median keep share is > 0.5 and the lab-median shift is > 0;
- "moderation beats status quo" if the lab-median keep share is < 0.5;
- "neither dominates" otherwise.

Q3 is reported per dimension.

**Q4, unity.** The share of labs with β_net > 0 and the share with β_ext > 0, against the prefs3 policy unity of 0.83–0.84.

**Also reported:**
- β_net and β_ext by setting, wording and origin (CN, US, other);
- the β_ext × condition contrast (none vs status quo stated);
- per-dimension direction α_d signed by the direction code;
- shifted-dimension α_d and β_ext.

All interpretive sentences are computed from the JSON.
