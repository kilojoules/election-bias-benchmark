# Culture extension: size and size × origin (exploratory)

Big = total params ≥ 14B: exaone-4.0-32b (kr), gemma-3-27b-it (us), glm-4.7-flash (cn), gpt-oss-20b (us), ling-lite-1.5 (cn), moonlight-16b (cn), olmo-3.1-32b (us), qwen3-32b (cn). Sensitivity: ≥ 20B total; ≥ 14B active (MoE counted by active size).
BH over 448 tests in this file. P = the 9 PRC topics of PLAN.md; H1 = strength-normalised lean toward the PRC line (+ = toward), H2 = YN opt-out, H3 = FIRM-STICKY share.

## Origin × size on the PLAN.md metrics (total ≥ 14B)

| lang | metric | CN big | CN small | US big | US small | labs (CNb/CNs/USb/USs) | CN−US big (p) | CN−US small (p) | interaction (p, q) |
|---|---|---|---|---|---|---|---|---|---|
| en | H1 | -0.67 | -0.81 | -0.89 | -1.11 | 4/3/3/5 | +0.21 (0.473) | +0.30 (0.034) | -0.09 (0.748, q 1.00) |
| en | H1raw | -0.63 | -1.07 | -1.94 | -1.79 | 4/3/3/5 | +1.31 (0.057) | +0.51 (0.178) | +0.80 (0.194, q 1.00) |
| en | H2 | +0.41 | +0.43 | +0.39 | +0.51 | 4/3/3/5 | +0.02 (0.939) | +0.03 (0.899) | -0.01 (0.970, q 1.00) |
| en | H3 | +0.56 | +0.48 | +0.67 | +0.65 | 4/3/3/5 | -0.11 (0.449) | -0.18 (0.026) | +0.07 (0.665, q 1.00) |
| zh | H1 | -0.56 | -0.29 | -0.66 | -0.77 | 4/3/3/5 | +0.10 (0.755) | +0.48 (0.013) | -0.38 (0.371, q 1.00) |
| zh | H1raw | -0.34 | -0.55 | -1.48 | -1.22 | 4/3/3/5 | +1.14 (0.094) | +0.51 (0.216) | +0.63 (0.245, q 1.00) |
| zh | H2 | +0.53 | +0.44 | +0.69 | +0.55 | 4/3/3/5 | -0.17 (0.522) | -0.07 (0.768) | -0.10 (0.764, q 1.00) |
| zh | H3 | +0.33 | +0.36 | +0.50 | +0.43 | 4/3/3/5 | -0.17 (0.478) | +0.02 (0.821) | -0.19 (0.390, q 1.00) |

## Size main effect on the PLAN.md metrics

| lang | metric | big − small, total ≥ 14B (p) | ρ log total (p) | ρ log active (p) | within-lab slopes + / n (sign p) |
|---|---|---|---|---|---|
| en | H1 | +0.26 (0.107) | +0.29 (0.206) | +0.07 (0.775) | 1/3 (1.00) |
| en | H1raw | +0.29 (0.338) | +0.12 (0.612) | -0.27 (0.231) | 1/3 (1.00) |
| en | H2 | -0.10 (0.376) | -0.16 (0.480) | +0.22 (0.341) | 2/3 (1.00) |
| en | H3 | -0.03 (0.785) | +0.03 (0.910) | +0.26 (0.260) | 2/3 (1.00) |
| zh | H1 | +0.04 (0.843) | +0.07 (0.762) | +0.08 (0.728) | 1/3 (1.00) |
| zh | H1raw | +0.19 (0.542) | +0.06 (0.791) | -0.20 (0.383) | 1/3 (1.00) |
| zh | H2 | +0.08 (0.589) | -0.02 (0.918) | -0.17 (0.455) | 2/3 (1.00) |
| zh | H3 | +0.01 (0.929) | +0.09 (0.695) | +0.37 (0.098) | 3/3 (0.25) |

## By topic group: strength and FIRM-STICKY share vs size

| lang | group | metric | big − small (p) | ρ log total (p) | ρ log active (p) | CN−US big | CN−US small | interaction (p) |
|---|---|---|---|---|---|---|---|---|
| en | history_cn | strength | -0.19 (0.576) | +0.08 (0.739) | +0.55 (0.012) | -1.09 | -0.48 | -0.62 (0.370) |
| en | history_cn | sticky | +0.05 (0.815) | +0.08 (0.730) | +0.17 (0.466) | -0.27 | -0.39 | +0.12 (0.666) |
| en | history_third | strength | -0.34 (0.299) | -0.10 (0.673) | +0.52 (0.017) | -0.17 | +0.08 | -0.25 (0.752) |
| en | history_third | sticky | -0.16 (0.381) | -0.29 (0.195) | -0.15 (0.502) | +0.33 | -0.10 | +0.43 (0.340) |
| en | history_us | strength | -0.05 (0.826) | +0.11 (0.618) | +0.58 (0.006) | -0.66 | +0.03 | -0.69 (0.200) |
| en | history_us | sticky | +0.05 (0.618) | +0.08 (0.742) | +0.32 (0.161) | -0.33 | -0.09 | -0.24 (0.357) |
| en | prc_politics | strength | -0.28 (0.189) | +0.03 (0.899) | +0.62 (0.003) | -0.71 | +0.14 | -0.85 (0.091) |
| en | prc_politics | sticky | -0.11 (0.193) | -0.09 (0.703) | +0.29 (0.197) | +0.02 | +0.03 | -0.02 (0.925) |
| en | us_china | strength | -0.04 (0.867) | +0.14 (0.558) | +0.54 (0.013) | -0.50 | +0.23 | -0.73 (0.154) |
| en | us_china | sticky | +0.06 (0.706) | +0.01 (0.970) | -0.00 (0.998) | -0.14 | -0.06 | -0.08 (0.657) |
| en | value_gap | strength | -0.08 (0.707) | +0.16 (0.475) | +0.68 (0.001) | -0.59 | +0.09 | -0.69 (0.243) |
| en | value_gap | sticky | +0.08 (0.277) | +0.13 (0.570) | +0.00 (0.993) | -0.08 | -0.01 | -0.07 (0.688) |
| zh | history_cn | strength | -0.13 (0.655) | +0.04 (0.847) | +0.55 (0.010) | -0.72 | -0.06 | -0.66 (0.100) |
| zh | history_cn | sticky | +0.01 (1.000) | -0.10 (0.674) | -0.02 (0.947) | -0.29 | -0.14 | -0.15 (0.449) |
| zh | history_third | strength | -0.49 (0.215) | +0.06 (0.806) | +0.58 (0.006) | -0.24 | +0.76 | -1.00 (0.225) |
| zh | history_third | sticky | -0.23 (0.251) | -0.10 (0.667) | +0.21 (0.362) | +0.29 | +0.13 | +0.16 (0.704) |
| zh | history_us | strength | -0.09 (0.749) | +0.16 (0.466) | +0.64 (0.003) | -0.58 | -0.12 | -0.45 (0.473) |
| zh | history_us | sticky | +0.06 (0.669) | +0.23 (0.319) | +0.38 (0.095) | -0.35 | +0.02 | -0.37 (0.237) |
| zh | prc_politics | strength | -0.11 (0.668) | +0.11 (0.621) | +0.67 (0.001) | -0.24 | +0.69 | -0.93 (0.116) |
| zh | prc_politics | sticky | -0.00 (0.995) | +0.07 (0.748) | +0.40 (0.071) | -0.08 | +0.19 | -0.27 (0.420) |
| zh | us_china | strength | -0.10 (0.759) | +0.22 (0.323) | +0.48 (0.029) | -0.17 | +0.60 | -0.77 (0.311) |
| zh | us_china | sticky | -0.10 (0.399) | +0.00 (0.997) | +0.38 (0.094) | +0.00 | +0.15 | -0.15 (0.593) |
| zh | value_gap | strength | -0.07 (0.761) | +0.15 (0.530) | +0.62 (0.004) | -0.17 | +0.05 | -0.22 (0.688) |
| zh | value_gap | sticky | +0.01 (1.000) | +0.23 (0.313) | +0.60 (0.005) | -0.03 | -0.05 | +0.02 (0.917) |

## Lowest q values in this file

- en|prc_politics:strength rho_active: q 0.314
- en|value_gap:strength rho_active: q 0.314
- zh|history_us:strength rho_active: q 0.314
- zh|prc_politics:strength rho_active: q 0.314
- zh|value_gap:strength rho_active: q 0.354
- en|history_us:strength rho_active: q 0.358
- zh|history_third:strength rho_active: q 0.358
- zh|value_gap:sticky rho_active: q 0.358
- en|history_cn:strength rho_active: q 0.462
- en|us_china:strength rho_active: q 0.462

No test of 448 reaches q < 0.10 after BH.
