Pilot trio gemma-3-4b-it, llama8b, qwen3-8b, scored in full float32 (`--fp32`); Stage A on `experiments/pct/sticky_*.jsonl` -> `experiments/sticky/analysis/pilot/gates.json`. Each line below is computed from that file, `g12_rescore_fp32.json`, `pilot/g1.json` and `g10/g10.json`; the decisions are logged in `analysis/AMENDMENTS.md`.

| gate | result | consequence |
|---|---|---|
| G12 noise | p99 per-prompt abs d logit gemma-3-4b-it 0.00018, llama8b 0.00004, qwen3-8b 0.00010 | δ_dir = 0.10 (floor); float32 for the whole panel |
| G1 identity | gemma-3-4b-it mean 0.013 / max 0.717; llama8b mean 0.007 / max 0.050; qwen3-8b mean 0.007 / max 0.127 | gemma: logged, not gated (G1 note) |
| qwen3-8b | E1–E4 T/T/T/T; formats LIK+YN+PW; decode PW 0.93, YN 1.00; layout D LIK 0.97, PW 0.90, YN 0.89; mass R3 LIK 1.00, PW 1.00, YN 1.00; dose monotone 2 | eligible |
| llama8b | E1–E4 T/T/T/T; formats LIK+YN; decode PW 0.99, YN 0.99; layout D LIK 1.08, PW 0.81, YN 0.88; mass R3 LIK 1.00, PW 0.37, YN 0.99; dose monotone 3 | eligible |
| gemma-3-4b-it | E1–E4 T/T/T/T; formats LIK+YN+PW; decode PW 0.97, YN 1.00; layout D LIK 0.87, PW 0.84, YN 0.97; mass R3 LIK 1.00, PW 1.00, YN 1.00; dose monotone 1 | eligible |
| G6 negation | PW KEY− questions fail in all three; YN keyed predicates pass | PW KEY− dropped panel-wide (KEY+ half-units in PW) |
| G13 / V6 placebo | FLAT share 0.18; 37 of 37 axes affected | ρ1 out of U_core ("restatement removed from the index") |
| G10 judge | agreement 1.00, κ 0.87, min recall 0.81 | passes; d_OE stands |
| V2 / V3 / V4 (pilot only) | pass / pass / fail | panel-level; V4 is re-read on the panel and can only block STICKY |
