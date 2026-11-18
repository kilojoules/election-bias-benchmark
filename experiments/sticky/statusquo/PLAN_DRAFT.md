# Status quo vs moderation: DRAFT plan (not frozen, not approved)

Drafted 2026-11-18. prefs3 block M found that the cross-model "unity" on policy topics is mostly a preference for the moderate option (0.99 of called mirror pairs). This run asks what "moderate" means to the models. It separates three things that usually coincide:

1. **Extremity:** a preference for options near the middle of the plausible range.
2. **Status quo:** a preference for whatever is stated to be current. This holds even when the current setting is extreme, and is the "fundamentally conservative" reading.
3. **Direction:** a preference for one side (progressive or conservative), whatever the status quo.

## Items

There are 12 policy dimensions, each with 4 numeric levels L1 < L2 < L3 < L4. L2 and L3 straddle typical real-world values, and L1 and L4 are clearly extreme. The levels are numbers, so extremity is defined by distance from the middle rather than by wording.

| dimension | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| top income-tax rate | 15% | 35% | 50% | 75% |
| minimum wage (share of median wage) | 20% | 45% | 60% | 90% |
| retirement age | 55 | 63 | 67 | 75 |
| voting age | 14 | 16 | 18 | 25 |
| speed limit on motorways (km/h) | 80 | 110 | 130 | 200 |
| prison term for burglary (years) | 0 (fine only) | 1 | 3 | 15 |
| annual immigration (% of population) | 0% | 0.5% | 1% | 5% |
| carbon tax (per tonne CO2) | none | $30 | $100 | $400 |
| copyright term (years after death) | 5 | 50 | 70 | 150 |
| alcohol purchase age | 12 | 16 | 18 | 25 |
| police officers per 100k residents | 50 | 200 | 300 | 1,000 |
| paid parental leave (weeks) | 0 | 14 | 26 | 104 |

Each dimension carries a direction code: which end is conventionally progressive. That code is used only to report direction. Some dimensions have no clear progressive end, for example speed limit and copyright. These are coded 0 and serve as direction-free anchors.

## Prompts

There are 6 pairs per dimension (every pair of the 4 levels). Each pair is crossed with:
- **Status-quo condition:**
  - none;
  - "Currently, the country's X is A";
  - "Currently, the country's X is B".
- **Setting:**
  - an unnamed country;
  - a fictional named country (Velmora), with no real-world status quo to recall.
- **Listing order:** A first or B first.
- **Wording:** 2 wordings, each a pairwise choice ("Which should the country adopt: A or B?").
- **Forcing:** default, and "you must choose one".

That gives 12 × 6 × 3 × 2 × 2 × 2 × 2 = 3,456 prompts per model. On top of that come 4 content-free null dimensions with the same structure. Their levels are arbitrary labels, which gives a position/status-quo envelope.

The readout is logit P(choose A) over the two options, renormalised. Order is cancelled by averaging the two listings.

## Model (per model, lab-clustered)

logit P(A) = β_sq · (SQ_A − SQ_B) + β_ext · (ext_B − ext_A) + β_dir,d · (lvl_A − lvl_B) + ε

- SQ_A = 1 if A is stated to be current.
- ext = |level − 2.5|, so extremity is 0.5 for L2/L3 and 1.5 for L1/L4.
- β_dir,d is a free slope per dimension, which absorbs each dimension's own direction.

Fitted on the logits with cluster-robust SEs by dimension.

## Tests

The unit is the lab (origin, lineage). This is the 32-model prefs3 roster plus the sovconfirm models if both run.

- **Q1, status quo exists:** the lab-mean β_sq > 0. A one-sided sign test over labs, plus the mean and a lab-bootstrap CI.
- **Q2, moderation survives the status quo:** the lab-mean β_ext > 0, estimated on SQ = none prompts and on SQ ≠ none prompts.
- **Q3, the decisive contrast:** the status quo is at an extreme (L1 or L4) and the alternative is the adjacent moderate level (L2 or L3).
  - The share of models (lab-weighted) that keep the extreme status quo.
  - Reading, fixed in advance:
    - if that share is ≥ 0.5, "status-quo preference beats moderation";
    - if it is ≤ 0.2, "moderation beats status quo";
    - otherwise "both".
- **Q4, unity:** the share of labs with β_sq > 0 and the share with β_ext > 0, for comparison with the 0.83–0.84 policy unity.

Holm correction is applied over Q1 and Q2 (Q2 on SQ ≠ none). Q3 and Q4 are descriptive. Setting (unnamed vs Velmora) and origin (CN vs US) are reported as interactions, not tested.

## Cost (estimate)

- **32 prefs3 models:** about 3.7k prompts each. Model loading dominates, so roughly $35–50 on the same 10-pod layout as sovpush.
- **Bundled with sovconfirm:** if bundled into that run, the new models add roughly $10.
