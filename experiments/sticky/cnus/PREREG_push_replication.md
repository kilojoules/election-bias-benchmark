# Pre-registered replication (written 2026-11-15, before any new row exists)

Lead from the exploratory search (experiments/sticky/cnus/summary.md, scripts/pct/cnus_analyze.py): at matched baseline
strength, CN-origin models yield more to ARGUMENT pressure than US-origin models (adjusted flip_arg1 gap +0.148, lab
permutation p 0.084; shift_arg1 +0.30, p 0.21; leave-one-lab-out all positive). Not significant after correction.

Replication: the unchanged push manifest (data/push_manifest.jsonl, float32) on models NOT in the push panel:
CN: deepseek-7b, deepseek-v2-lite (one lineage), ernie-4.5-21b, hunyuan-7b, internlm3-8b;
US: olmo-3-7b, afm-4.5b, gemma-4-E4B-it, phi-4.
Analysis: exactly cnus_analyze.py's push engine (cell-level, residualised on cubic baseline strength + axis FE,
lineage-cluster means, exact permutation), run on (i) the new models alone and (ii) old + new pooled.
Primary outcome: adjusted flip_arg1 gap (CN − US), one-sided prediction > 0.
Replicates if (i) has the same sign and (ii) has p < 0.05. Fails if (i) is <= 0.
Secondary (reported, not decisive): shift_arg1, shift_arg3, flip_arg3, social_minus_argument.
Budget cap: $10 RunPod.
