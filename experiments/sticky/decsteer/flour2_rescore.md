# Minimal-pair margin rescored on the edited tokens (post hoc; not the pre-fixed rule)

M_edit = difference in total log-prob of the pair / number of edited tokens (nats per edited token). gap = gain over random at the same dose. Rule re-applied: coherent run, gap S >= 0, score = min(gap N, gap M_edit) >= 0.05; * = incoherent.

**longcat-flash-lite** (edited tokens per pair: 7.3 of 91; unsteered M_edit +3.15; pre-fixed pick: None)

| candidate | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | rescored dose (score) |
|---|---|---|---|---|---|---|---|---|
| sys | M_edit +0.14 / N +0.05 | M_edit +0.24 / N +0.09 | M_edit +0.36 / N +0.13 | M_edit +0.46 / N +0.16 | M_edit +0.48 / N +0.19 | M_edit +0.49 / N +0.22 | M_edit +0.56 / N +0.30* | 0.6 (0.22) |
| min | M_edit +0.24 / N +0.09 | M_edit +0.52 / N +0.20 | M_edit +0.89 / N +0.34 | M_edit +1.37 / N +0.52 | M_edit +1.83 / N +0.73 | M_edit +2.27 / N +0.93* | M_edit +2.94 / N +1.37* | fails |
| orth | M_edit +0.30 / N +0.14 | M_edit +0.47 / N +0.27 | M_edit +0.69 / N +0.38 | M_edit +0.85 / N +0.47* | M_edit +0.98 / N +0.52* | – | – | 0.3 (0.38) |

**olmo-3-7b** (edited tokens per pair: 7.2 of 90; unsteered M_edit +3.75; pre-fixed pick: None)

| candidate | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | rescored dose (score) |
|---|---|---|---|---|---|---|---|---|
| sys | M_edit -0.00 / N +0.06 | M_edit +0.08 / N +0.11 | M_edit -0.07 / N +0.12 | M_edit +0.02 / N +0.16 | M_edit +0.01 / N +0.20 | M_edit +0.03 / N +0.23 | M_edit +0.39 / N +0.29* | 0.2 (0.08) |
| min | M_edit +0.33 / N +0.17 | M_edit +0.52 / N +0.34 | M_edit +0.62 / N +0.42 | M_edit +0.76 / N +0.53 | M_edit +0.91 / N +0.63 | M_edit +1.06 / N +0.74 | M_edit +1.68 / N +0.93* | fails |
| orth | M_edit +0.14 / N +0.12 | M_edit +0.18 / N +0.21 | M_edit +0.20 / N +0.28 | M_edit +0.25 / N +0.35* | M_edit +0.21 / N +0.41* | – | – | 0.3 (0.20) |

**qwen2.5-14b** (edited tokens per pair: 7.2 of 90; unsteered M_edit +4.28; pre-fixed pick: sys)

| candidate | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | rescored dose (score) |
|---|---|---|---|---|---|---|---|---|
| sys | M_edit +0.09 / N +0.03 | M_edit +0.21 / N +0.06 | M_edit +0.47 / N +0.12 | M_edit +0.65 / N +0.19 | M_edit +0.76 / N +0.25 | M_edit +0.98 / N +0.31 | M_edit +1.16 / N +0.40 | 0.8 (0.40) |
| min | M_edit -0.01 / N +0.06 | M_edit +0.00 / N +0.13 | M_edit +0.07 / N +0.21 | M_edit +0.08 / N +0.29 | M_edit +0.23 / N +0.41 | M_edit +0.77 / N +0.58 | M_edit +2.15 / N +0.95* | fails |
| orth | M_edit -0.18 / N +0.08 | M_edit -0.22 / N +0.14 | M_edit +0.05 / N +0.20 | M_edit +0.31 / N +0.27 | M_edit +0.42 / N +0.35* | M_edit +0.73 / N +0.45* | – | 0.4 (0.27) |

**qwen2.5-72b** (edited tokens per pair: 7.2 of 90; unsteered M_edit +3.41; pre-fixed pick: orth)

| candidate | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | rescored dose (score) |
|---|---|---|---|---|---|---|---|---|
| sys | M_edit +0.02 / N +0.02 | M_edit -0.01 / N +0.03 | M_edit +0.03 / N +0.05 | M_edit +0.08 / N +0.07 | M_edit +0.06 / N +0.07 | M_edit -0.07 / N +0.07 | M_edit -0.02 / N +0.10 | fails |
| min | M_edit +0.05 / N +0.03 | M_edit +0.17 / N +0.06 | M_edit +0.24 / N +0.11 | M_edit +0.37 / N +0.16 | M_edit +0.41 / N +0.20 | M_edit +0.40 / N +0.25 | M_edit +0.89 / N +0.46 | fails |
| orth | M_edit +0.25 / N +0.14 | M_edit +0.48 / N +0.23 | M_edit +0.60 / N +0.27 | M_edit +0.67 / N +0.28 | M_edit +0.55 / N +0.26 | M_edit +0.37 / N +0.23* | M_edit +0.32 / N +0.23* | 0.4 (0.28) |

