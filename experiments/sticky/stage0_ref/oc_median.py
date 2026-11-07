"""MDE of the median-rule predictions (P5, P6, P8, P9b, P19b, P20b, P21 median parts) and of the lineage sign-flip, in units of the total
between-model SD sigma (sigma_total = 1), on the panel structure of SPEC_v2 §7.7: 24 models, 16 lineages (4,3,3,2 + 12 singletons),
ICC 0.83 (variance share between lineages), each model eligible w.p. 0.85 (or 0.75).
Rule A: median over eligible models of the per-model statistic >= theta (true lineage means ~ N(theta+delta, icc), model deviations N(0, 1-icc)).
Rule B: A plus exact lineage sign-flip p<0.05 (two-sided) on per-lineage medians (P5 form).
Output: delta (in sigma) at which power = 0.80 (grid 0.05), 4000 replicates."""
import random, statistics as st, itertools, math
import numpy as np
NP=np.random.default_rng(7)
SIZES=[4,3,3,2]+[1]*12
def signflip_p(vals):
    n=len(vals); obs=abs(sum(vals)); cnt=0; tot=0
    if n>16: return 1.0
    for s in itertools.product((1,-1),repeat=n):
        tot+=1; cnt+= abs(sum(a*b for a,b in zip(s,vals)))>=obs-1e-12
    return cnt/tot
def rep(delta, icc, att, rng, sf):
    el=[]; 
    for li,n in enumerate(SIZES):
        lm=delta+rng.gauss(0,math.sqrt(icc))
        for _ in range(n):
            if rng.random()<att: el.append((li, lm+rng.gauss(0,math.sqrt(1-icc))))
    nl={li for li,_ in el}
    if len(el)<16 or len(nl)<10: return False
    if st.median(v for _,v in el)<=0: return False
    if not sf: return True
    by={}
    for li,v in el: by.setdefault(li,[]).append(v)
    meds=[st.median(v) for v in by.values()]
    return signflip_p_fast(meds)<0.05
_cache={}
def signflip_p_fast(vals, nperm=2000):
    v=np.array(vals); obs=abs(v.sum()); S=np.abs((NP.choice([-1,1],size=(nperm,len(v)))*v).sum(1))
    return ((S>=obs-1e-12).sum()+1)/(nperm+1)
def mde(icc, att, sf, reps=1000):
    rng=random.Random(11)
    for d in [x/10 for x in range(0,31)]:
        if sum(rep(d,icc,att,rng,sf) for _ in range(reps))/reps>=0.80: return d
    return None
if __name__=='__main__':
    for icc in (0.0,0.83):
        for att in (0.85,0.75):
            print('icc',icc,'att',att,'median rule MDE (sigma):',mde(icc,att,False),' + lineage sign-flip:',mde(icc,att,True,reps=800))
