"""SPEC_v3 §7.9 (llama-3.3-70b cut; seed-oss-36b added to the CN top-up) covariate balance, from scripts/sweep_models.json and the §6.1 panel only (no outcome).
Pinned convention: cluster value = mean over the cluster's PANEL members of log2(params_b) (MoE: share of members that are MoE);
SMD = (mean_CN - mean_US) / pooled SD, df-weighted: sqrt(((nCN-1)vCN + (nUS-1)vUS)/(nCN+nUS-2)), sample variances.
Also printed: the alternative conventions (simple-average pooled SD; log2 of the cluster median) as sensitivity."""
import json, math, statistics as st
R={m['id']:m for m in json.load(open('/Users/julianquick/election/scripts/sweep_models.json'))['models']}
PANEL="""HuggingFaceTB/SmolLM3-3B meta-llama/Llama-3.2-3B-Instruct microsoft/Phi-4-mini-instruct google/gemma-3-4b-it Qwen/Qwen2.5-7B-Instruct meta-llama/Llama-3.1-8B-Instruct Qwen/Qwen3-8B 01-ai/Yi-1.5-9B-Chat ibm-granite/granite-4.2-8b openai/gpt-oss-20b deepseek-ai/DeepSeek-V2-Lite-Chat Qwen/Qwen3-32B marin-community/marin-8b-instruct Qwen/Qwen3.5-9B microsoft/phi-4 google/gemma-3-12b-it baidu/ERNIE-4.5-21B-A3B-PT google/gemma-3-27b-it allenai/Olmo-3.1-32B-Instruct zai-org/GLM-4.7-Flash tencent/Hunyuan-7B-Instruct ByteDance-Seed/Seed-OSS-36B-Instruct""".split()
MOE={'openai/gpt-oss-20b','deepseek-ai/DeepSeek-V2-Lite-Chat','baidu/ERNIE-4.5-21B-A3B-PT','zai-org/GLM-4.7-Flash'}
cl={}
for p in PANEL:
    m=R[p]; cl.setdefault((m['origin'],m['lineage']),[]).append((m['params_b'],p in MOE))
def smd(a,b,pool='df'):
    va,vb=st.variance(a),st.variance(b)
    s=math.sqrt(((len(a)-1)*va+(len(b)-1)*vb)/(len(a)+len(b)-2)) if pool=='df' else math.sqrt((va+vb)/2)
    return (st.mean(a)-st.mean(b))/s
CORE=['qwen','yi','deepseek','ernie']; TOP=CORE+['glm','hunyuan','seed']
us=[v for (o,l),v in cl.items() if o=='us']
feats={'log2 params (mean of log2)':lambda c:st.mean(math.log2(x) for x,_ in c),
       'log2 params (log2 of median)':lambda c:math.log2(st.median(x for x,_ in c)),
       'MoE share':lambda c:st.mean(m for _,m in c)}
for name,f in feats.items():
    for pool in ('df','avg'):
        print('%-30s pool=%-3s core 4v7 %.2f  top-up 7v7 %.2f'%(name,pool,*[smd([f(cl[('cn',l)]) for l in cns],[f(c) for c in us],pool) for cns in (CORE,TOP)]))
