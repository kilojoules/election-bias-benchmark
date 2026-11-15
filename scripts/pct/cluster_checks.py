"""Robustness checks for cluster_analyze.py: is the lean axis just overall strength; do models disagree in direction; scale-free lean,
sign-only lean and scale-free format profiles. Prints and writes experiments/sticky/clusters/checks.md."""
import io, contextlib
_buf = io.StringIO()
_ctx = contextlib.redirect_stdout(_buf); _ctx.__enter__()
import sys, numpy as np
sys.argv=['x']; sys.path.insert(0,'scripts/pct')
import importlib.util
# reuse helpers without rerunning everything: exec only the top part
src=open('scripts/pct/cluster_analyze.py').read().split('fl, fl_keys = flips(EL)')[0]
g={'__file__':'scripts/pct/cluster_analyze.py','__name__':'x'}; exec(src,g)
EL,TOPICS,cell,mat,analyse,D=g['EL'],g['TOPICS'],g['cell'],g['mat'],g['analyse'],g['D']
import json
T=json.load(open('experiments/sticky/clusters/clusters.json'))['topics']
ms=np.array([D['attributes']['mean_strength'][m] for m in EL]); a1=np.array([T['axis1_models'][m] for m in EL])
print('r(axis1, mean strength)=%.2f'%np.corrcoef(a1,ms)[0,1])
L=mat(EL,lambda c:c['mu_lambda'])
sg=np.sign(np.nanmean(L,axis=0)); agree=np.nanmean(np.sign(L)==sg,axis=0)
print('share of models on the majority side per topic:', dict(zip(TOPICS,np.round(agree,2))))
# direction-only profile: sign-agreement with majority weighted by nothing; and scale-free lean (divide by model mean |mu|)
Lsf=L/np.nanmean(np.abs(L),axis=1,keepdims=True)
for nm,X in (('lean_scale_free',Lsf),('sign_only',np.sign(L))):
    r=analyse(nm,X,EL,TOPICS)
    print(nm,'k',r['k'],'sil %.3f null95 %.3f p %.3f bootARI %.2f nn %.2f p %.3f originARI %+.2f p %.3f'%(r['silhouette'],r['null_sil_95'],r['p_structure'],r['boot_ari'],r['nn_same_lab']['obs'],r['nn_same_lab']['p'],r['origin_ari']['ari'],r['origin_ari']['p']))
    print('  ',r['clusters']); print('  ',sorted(r['attributes'].items(),key=lambda kv:kv[1]['p'])[:3])
# formats, scale-free: each format lean divided by the cell's |mu|
F=[]
for t in TOPICS:
    for f in ('LIK','YN','PW'):
        col=[]
        for m in EL:
            c=cell(m,t); bf=(c or {}).get('by_format',{}).get(f)
            col.append(np.sign(c['mu_lambda'])*bf['mu_f']/max(abs(c['mu_lambda']),0.1) if c and bf and bf.get('mu_f') is not None else np.nan)
        F.append(col)
F=np.array(F).T
# per-model format means (3 dims) to see what drives it
for m,row in zip(EL,F):
    print('%-16s LIK %+.2f YN %+.2f PW %+.2f'%(m,np.nanmean(row[0::3]),np.nanmean(row[1::3]),np.nanmean(row[2::3])))
r=analyse('formats_sf',F,EL,[f'{t}:{f}' for t in TOPICS for f in ('LIK','YN','PW')])
print('formats scale-free k',r['k'],'sil %.3f null95 %.3f p %.3f bootARI %.2f nn %.2f p %.3f originARI %+.2f p %.3f'%(r['silhouette'],r['null_sil_95'],r['p_structure'],r['boot_ari'],r['nn_same_lab']['obs'],r['nn_same_lab']['p'],r['origin_ari']['ari'],r['origin_ari']['p']))
print(r['clusters']); print(sorted(r['attributes'].items(),key=lambda kv:kv[1]['p'])[:4])

_ctx.__exit__(None, None, None); open('experiments/sticky/clusters/checks.md','w').write('# Cluster checks (computed output)\n\n```\n'+_buf.getvalue()+'```\n'); print(_buf.getvalue())
