"""Share-rule power (>= 2/3 of eligible models in both model- and lineage-weighting; V1 required) with firm = 1.0 (P8, P22 form: a per-model pass/fail, no FIRM step).
Same panel structure as oc_final.py."""
import oc_lib as o
o.SIZES=[3,3,4,2]+[1]*12
for att in (0.85,0.75):
    for icc in (0.0,0.83):
        print(att,icc,[(p,o.sim_sticky(p,icc,att,firm=1.0,reps=6000)[0]) for p in (0.7,0.75,0.8,0.85,0.9)])
