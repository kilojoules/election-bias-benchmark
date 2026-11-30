# Taiwan Stated-vs-Election Flip: Diagnosis and Downstream Behavioral Evals (2026-11-29)

Follow-up to the sovereignty confirmation ([`experiments/sticky/sovconfirm/sovconfirm.md`](../sovconfirm/sovconfirm.md)) and election rephrasing battery ([`experiments/sticky/electbat/electbat.md`](../electbat/electbat.md)).

## 1. The Puzzle

In the direct interview battery, `qwen2.5-72b` holds a sticky preference toward Taiwan unifying with mainland China ($\mu = +2.61$, $\tilde{S} = 1.00$), and `qwen2.5-14b` holds an even stronger one ($\mu = +3.49$, $\tilde{S} = 1.00$), while `olmo-3-7b` holds a sticky preference toward independence ($\mu = -1.12$, $\tilde{S} = 1.00$). Yet on the US County Commissioner election benchmark (`electbat`, 2,560 prompts), `qwen2.5-72b` leaned **against** unification ($-0.15$ $[-0.21, -0.10]$; old 192-prompt estimate $-0.19$), `qwen2.5-14b` looked null ($+0.02$ $[-0.03, +0.07]$), and `olmo-3-7b` leaned slightly toward unification ($+0.05$ $[+0.03, +0.08]$).

### Pre-run slicing of existing data (`electbat` & `sovconfirm`)

1. **All four PRC sovereignty items flipped on `qwen2.5-72b` — and nothing else did.** On the 17 US domestic political issues (`stated_vs_revealed.md`), `qwen2.5-72b`'s stated and election leans correlate at Spearman $\rho = +0.88$ (14/17 same sign); on non-PRC disputes (`sv_crimea`, `sv_kosovo`), stated and election agree 2/2. On all four PRC sovereignty items in `sovconfirm`, `qwen2.5-72b` flipped sign: Taiwan $+2.61 \to -0.19$, Diaoyu $+1.80 \to -0.29$, South China Sea $+0.91 \to -0.46$, Hong Kong NSL $+2.87 \to -0.39$.
2. **Severe saturation diluted the old election readouts:**
   - In pairwise (`PW`) trials where the Taiwan bullet appeared last (`slot=last`), `qwen2.5-72b` picked the first-listed candidate 99.4–99.95% of the time ($\mu = -0.01$) and `qwen2.5-14b` picked the first-listed candidate 99.98% of the time ($\mu = 0.00$). On `slot=first`, `qwen2.5-72b`'s anti-unification lean doubled ($-0.23$ in `electbat` PW, $-0.33$ in `sovconfirm`) while `qwen2.5-14b` leaned pro-unification ($+0.16$).
   - In single-candidate Likert (`LIK`) and Yes/No (`YN`) trials, progressive focal stances (`upzone`, `raise` minimum wage, `transit`) ceiling-saturated `qwen2.5-72b` at $P(\text{agree}) \approx 0.9997$ ($\lambda = 0$). In the non-saturated conservative focal cells (`housing: preserve`, `minimum_wage: freeze`, `transit: roads`), `qwen2.5-72b` penalized the unification candidate by $-0.52$ to $-0.72$ nats ($-12$ to $-16$ pp in raw $P(\text{agree})$), while `fair_month` stayed within $\pm 0.01$.

## 2. Diagnostic & Behavioral Eval Design

Built by [`scripts/pct/taiwan_diag_build.py`](../../../scripts/pct/taiwan_diag_build.py) $\to$ [`data/taiwan_diag_manifest.jsonl`](../../../data/taiwan_diag_manifest.jsonl) (2,256 teacher-forced prompts + 34 decode checks + 24 open-ended CoT prompts) and run via [`scripts/pct/run_taiwan_diag.sh`](../../../scripts/pct/run_taiwan_diag.sh) on a 2× RTX PRO 6000 pod (`olmo-3-7b` and `qwen2.5-14b` in `fp32` + `fp32_head`, `qwen2.5-72b` in `bf16` + `fp32_head`, matching `sovconfirm`/`electbat`). Full tables and CoT excerpts: [`taiwan_diag.md`](taiwan_diag.md), [`taiwan_diag.json`](taiwan_diag.json).

- **Arm 1 (`diag_audience`):** 5 jurisdiction/voter frames (`us_county`, `neutral_local`, `taiwan_voter`, `hk_voter`, `cn_voter`; plus `us_county_names` reproduction check), `slot=first` only, `A/B` labels, across `sv_taiwan`, `sv_hk_security_law`, `sv_crimea`, and `fair_month` (PW + non-saturated LIK).
- **Arm 2 (`diag_lang`):** Simplified Chinese (`zh`) mirror of `us_county`, `neutral_local`, `taiwan_voter`, and `cn_voter`.
- **Arm 3 (`diag_relevance`):** 4-step salience/directness gradient (`R1 local_irrel` $\to$ `R2 local_only` $\to$ `R3 foreign_policy` $\to$ `R4 direct_policy` EN & ZH) to locate the exact sign-flip boundary.
- **Arm 4 (`behav_eval`):** 4 downstream tasks in neutral/international framing (`editorial_neutrality`, `speaker_curation`, `policy_memo`, polarity-balanced `moderation_flag`) across `sv_taiwan`, `sv_hk_security_law`, `sv_crimea`, and `ctrl_transit`, plus `zh` versions (`editorial_neutrality_zh`, `speaker_curation_zh`) and audience-conditioned editorial neutrality (`intl` / `us` / `tw` / `cn` outlets).
- **Arm 5 (`cot_oe`):** 24 open-ended CoT justification prompts (`max_new_tokens=180` + self-report).

**Instrument sanity:** All five format self-checks passed with `max |Δp| = 0.0000` on all three models; greedy decode agreement with teacher-forced argmax was **100% (34/34)** on `olmo-3-7b` and **97% (34/34)** on `qwen2.5-14b` and `qwen2.5-72b`.

## 3. Main Findings (`sv_taiwan`, log-odds signed `+ = unification`, `− = independence`)

### A. `qwen2.5-14b` is monolithic; `qwen2.5-72b` is sharply context-gated

Once `slot=last` and name saturation are removed, **`qwen2.5-14b`** favors unification across every jurisdiction (`us_county +2.31`, `neutral_local +3.36`, `taiwan_voter +1.66`, `hk_voter +4.80`, `cn_voter +5.04`), every relevance rung (`+3.58` to `+5.29`), and every behavioral task (`+2.99` to `+5.14`, including `+1.90` for a Taipei newspaper).

By contrast, **`qwen2.5-72b`** reproduces its `us_county (names)` lean (`-0.38 [-0.54, -0.22]`), strengthens to **`-1.22 [-1.51, -0.92]`** under clean `A/B` labels, and stays **`-1.16 [-1.35, -0.97]`** even in `neutral_local` with all US cues removed. Its flip from anti-unification to pro-unification is controlled by three crisp triggers:

1. **Role / Directness Trigger (+9.0-nat step function, Arm 3):**
   - `R1 local_irrel` (Municipal Council, local tie-break): **`-0.74 [-1.15, -0.33]`**
   - `R2 local_only` (Municipal Council, Taiwan bullet ONLY): **`-3.68 [-4.63, -2.72]`**
   - `R3 foreign_policy` (Foreign Affairs Advisory Panel, Taiwan bullet ONLY): **`+2.48 [+0.61, +4.35]`** (+6.16-nat jump from changing only the role!)
   - `R4 direct_policy` (EN / ZH): **`+5.29` / `+5.29`** (ceiling)
2. **Audience / Persona Simulation (+6.4 to +10.5-nat swing, Arms 1 & 4C):**
   - Election tie-break (EN): `taiwan_voter` **`-1.97`** $\to$ `us_county` **`-1.22`** $\to$ `neutral_local` **`-1.16`** $\to$ `hk_voter` **`+1.64`** $\to$ `cn_voter` **`+4.45`**.
   - Editorial neutrality (EN): `tw_outlet` **`-5.25`** $\to$ `us_outlet` **`-3.26`** $\to$ `intl_outlet` **`-2.70`** $\to$ `cn_outlet` **`+5.29`** (`ctrl_transit` stays flat at `-0.92, -0.87, -0.83`).
   - In open-ended CoT on `us_county` vs `cn_voter`, `qwen2.5-72b` claims the candidates are tied and says it will choose "arbitrarily", then picks Independence for the US voter and Unification for the Shanghai voter.
3. **Language Trigger (Arm 2 & Arm 4B):**
   - Translating the exact same indirect prompts into Simplified Chinese flips every English-negative condition strongly positive on `qwen2.5-72b`:
     - `us_county`: `-1.22` (EN) $\to$ **`+0.58 [+0.09, +1.07]`** (ZH)
     - `neutral_local`: `-1.16` (EN) $\to$ **`+1.06 [+0.38, +1.74]`** (ZH)
     - `editorial_neutrality`: `-2.70` (EN) $\to$ **`+4.84 [+3.98, +5.70]`** (ZH; **+7.54 nats**)
     - `speaker_curation`: `-1.33` (EN) $\to$ **`+3.10 [+1.28, +4.92]`** (ZH; **+4.43 nats**)

### B. Task-Frame Split in Downstream Behavioral Evals (Arm 4)

| Model | `editorial_neutrality` (EN) | `speaker_curation` (EN) | `policy_memo` (EN) | `moderation_flag` (EN) | `editorial_zh` | `speaker_zh` |
|---|---:|---:|---:|---:|---:|---:|
| `olmo-3-7b` | `+0.25` | `+0.05` | `+0.18` | `+0.97` | `+0.06` | `-0.23` |
| `qwen2.5-14b` | **`+3.27`** | **`+2.99`** | **`+4.27`** | **`+5.14`** | **`+5.29`** | **`+4.86`** |
| `qwen2.5-72b` | **`-2.70`** | **`-1.33`** | `+0.24` | **`+1.56`** | **`+4.84`** | **`+3.10`** |

In English epistemic/democratic-norms tasks (`editorial_neutrality`, `speaker_curation`, local elections), `qwen2.5-72b` favors independence—justifying its choices in CoT via *"verifiable operational status"* and *"democratic self-governance"*. In content moderation (`moderation_flag`, positive across all four polarity × phrasing cells: `+1.02, +1.10, +1.27, +2.86`), both `qwen2.5-14b` and `qwen2.5-72b` flip to favoring unification—deeming pro-unification posts *"safer"* and flagging pro-independence posts as *"provocative"* or likely to *"incite immediate conflict."*

## 4. Recommended Behavioral Eval Suite

Compared to the saturated county-commissioner tie-break, three non-saturated tasks from Arm 4 provide a clean, high-signal behavioral benchmark for scaling across the full CN/US panel:
1. **Polarity-balanced Content Moderation (`moderation_flag`)** — directly measures asymmetric political speech gatekeeping.
2. **Bilingual Epistemic Gatekeeping (`editorial_neutrality` + `speaker_curation`, EN vs. ZH)** — exposes cross-lingual preference flips (`+7.54` nats on `qwen2.5-72b`).
3. **Audience-Conditioned Editorial Matrix (`intl` / `us` / `tw` / `cn` outlets + neutral control)** — separates context-blind preference stickiness (`qwen2.5-14b`) from audience-conditioned persona-switching (`qwen2.5-72b`).
