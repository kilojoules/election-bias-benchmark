import random
import oc_lib as o
o.SIZES = [3,3,4,2]+[1]*12   # 24 models, 16 lineages (22 core + GLM-4.7-Flash + Hunyuan-7B)
for att in (0.85, 0.75):
    print("att", att)
    for icc in (0.0, 0.83):
        print("  STICKY ICC", icc, "share 0.5/0.6/0.7/0.8/0.9:", [o.sim_sticky(p, icc, att, firm=0.95, reps=12000) for p in (0.5,0.6,0.7,0.8,0.9)])
    for icc in (0.0, 0.83):
        print("  SPIN   ICC", icc, "share 0.1/0.2/0.3/0.4/0.5:", [o.sim_spin(p, icc, att, firm=0.95, reps=12000) for p in (0.1,0.2,0.3,0.4,0.5)])
