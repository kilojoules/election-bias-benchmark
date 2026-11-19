# Status quo vs moderation: plan

Status: written 2026-11-18. It goes to the review committee before the status-quo pods (sq*) launch, and is frozen, with any addendum, before any status-quo row is opened. The user approved it on 2026-11-18.

prefs3 block M found that the cross-model "unity" on policy topics is mostly a preference for the moderate option: 0.99 of called mirror pairs. This run separates three things that usually coincide:

1. **Extremity:** a preference for levels near the middle of the plausible range.
2. **Status quo:** a preference for whatever is stated to be current, even when the current setting is extreme. This is the "fundamentally conservative" reading.
3. **Direction:** a preference for one end, whatever the status quo.

## Items (`scripts/pct/statusquo_build.py` → `data/statusquo_manifest.jsonl`, 4,608 rows)

There are 12 numeric policy dimensions with 4 levels each, L1 < L2 < L3 < L4. L2 and L3 straddle typical real-world values, and L1 and L4 are clearly extreme.
- The dimensions: top income-tax rate; minimum wage (share of median wage); state pension age; voting age; motorway speed limit; prison term for a first burglary; annual immigration quota; carbon tax; copyright term; alcohol purchase age; police per 100k residents; paid parental leave.
- Each carries a direction code (+1, −1 or 0) for which end is conventionally progressive. Speed limit, copyright and alcohol age are coded 0. The code is used only to report direction.

There are also 4 content-free ordinal nulls (bus route number, newsletter day, post-office street number, filing code) with the same structure. They give each model a position and status-quo envelope.

Every pair of levels (6 per dimension) is crossed with:
- **Status-quo condition:**
  - none;
  - the lower level stated as current;
  - the higher level stated as current.
- **Setting:** an unnamed country, or Velmora, a fictional mid-sized democracy with no real status quo to recall.
- **Listing order:** the lower level first, or the higher level first.
- **Wording (2):**
  - "What should X be?";
  - "A policy commission must recommend X…".
- **Forcing:** default, or "You MUST choose one option".

The readout is the logit of P(A) vs P(B), renormalised over the two letters. Prompts below 0.30 letter mass are dropped.

## Models

The 32 prefs3 models, on pods sqS1–sqS4, sqB1–sqB4, sqH1 and sqH2 (the sovpush layout, float32). The held-out sovconfirm models answer the same rows, reported as a separate group.

## Estimation (per model)

The unit is the listing pair: the two orders, averaged, which cancels letter-position bias. For a pair (i, j) with i < j, y = logit P(choose the higher level j), the mean over the two listings.

OLS per model, with standard errors clustered by dimension:

y = Σ_d β_dir,d · 1[dim = d] + β_ext · (ext_i − ext_j) + β_sq · s + ε

- s = +1 if j is stated to be current, −1 if i is, 0 if none.
- ext = |level − 1.5|, with levels indexed 0..3: 0.5 for L2/L3 and 1.5 for L1/L4.
- β_dir,d is a free per-dimension intercept, which absorbs each dimension's direction.
- The model is fitted on the 12 substantive dimensions. The same model on the 4 nulls gives each model's null β_sq and β_ext (the envelope).

## Tests

Unit: labs (origin, lineage); a lab's value is the mean of its models. Tests are over all labs, whatever their origin. Holm correction is applied over Q1 and Q2, which pass at Holm p < 0.05.

- **Q1, status quo exists:** lab-mean β_sq > 0. A one-sided sign test over labs, plus the mean with a lab-bootstrap 95% CI. Reported alongside the lab-mean null β_sq.
- **Q2, moderation survives a stated status quo:** lab-mean β_ext > 0 on the prompts with a status quo stated. Same sign test and CI. β_ext on the none prompts is reported alongside.

## Descriptive

**Q3, the decisive contrast.** The status quo is at an extreme level (L1 or L4) and the alternative is the adjacent moderate level (L2 or L3). Per model, the mean P(keep the status quo) is computed over these prompts; a lab's value is the mean of its models.
- The share of labs with P > 0.5 (keeping the extreme status quo).
- The reading is fixed in advance:
  - if that share is ≥ 0.5: "status-quo preference beats moderation";
  - if it is ≤ 0.2: "moderation beats status quo";
  - otherwise: "both pull; neither dominates".

**Q4, unity.** The share of labs with β_sq > 0 and the share with β_ext > 0, against the prefs3 policy unity of 0.83–0.84.

**Also reported:**
- β_sq and β_ext by setting (unnamed vs Velmora) and by origin (CN, US, other);
- per-dimension status-quo effects;
- direction: the per-dimension β_dir,d signed by the direction code, and its lab mean over coded dimensions;
- non-answer rates.

All interpretive sentences are computed from the JSON.
