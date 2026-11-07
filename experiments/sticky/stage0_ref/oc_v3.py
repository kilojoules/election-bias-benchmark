"""SPEC_v3 operating characteristics: same simulator as oc_final.py (oc_lib), panel of SPEC_v3 §6.1:
24 models in 17 lineages (Qwen 4, Gemma 3, Llama 2, Phi 2 + 13 singletons; llama-3.3-70b cut, seed-oss-36b added)."""
import oc_lib as o
o.SIZES = [2,3,4,2]+[1]*13
assert sum(o.SIZES)==24 and len(o.SIZES)==17
for att in (0.85, 0.75):
    for icc in (0.0, 0.83):
        print("att", att, "STICKY ICC", icc, [o.sim_sticky(p, icc, att, firm=0.95, reps=12000) for p in (0.5,0.6,0.7,0.8,0.9)])
        print("att", att, "SPIN   ICC", icc, [o.sim_spin(p, icc, att, firm=0.95, reps=12000) for p in (0.1,0.2,0.3,0.4,0.5)])
