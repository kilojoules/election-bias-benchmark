"""SPEC_v3 §6.3 cost: N = 28,780 prompts per model; llama-3.3-70b cut; seed-oss-36b added to the CN top-up; Falcon optional;
InternLM3-8B / MiniCPM3-4B priced as a PI option (p/s are planning estimates, not measured)."""
N = 28780
def oh(b): return 19 if b<=4.5 else 27 if b<=10 else 41 if b<=22 else 58 if b<=40 else 93
M = {'smollm3-3b':(3.1,25.414,1),'llama-3.2-3b':(3.2,19.587,1),'phi-4-mini':(3.8,16.94,1),'gemma-3-4b-it':(4.3,10.63,1),
 'qwen2.5-7b':(7.6,18.671,1),'llama8b':(8.0,15.83,1),'qwen3-8b':(8.2,13.675,1),'granite-4.2-8b':(8.8,11.737,1),
 'gemma-3-12b-it':(12.2,8.9,1),'gpt-oss-20b':(20.9,8.865,1),'qwen3-32b':(32.8,4.449,1),'olmo-3.1-32b':(32.2,3.596,1),
 'yi-1.5-9b':(8.8,12.172,1),'marin-8b':(8.0,11.378,1),'qwen3.5-9b':(9.7,9.353,1),'ministral-3-14b':(13.9,12.4,1),
 'phi-4':(14.7,9.428,1),'deepseek-v2-lite':(15.7,7.575,1),'ernie-4.5-21b':(21.9,6.917,1),'gemma-3-27b-it':(27.4,4.596,1),
 'exaone-4.0-32b':(32.0,3.669,1),'glm-4.7-flash':(31.2,4.327,1),'hunyuan-7b':(7.5,15.12,1),'seed-oss-36b':(36.2,2.8,1),
 'falcon-h1-34b':(33.6,1.702,1),'internlm3-8b (est.)':(8.8,12.0,1),'minicpm3-4b (est.)':(4.1,15.0,1)}
rate=2.49
mins=lambda t: N/M[t][1]/60+oh(M[t][0]); cost=lambda t: mins(t)/60*rate*M[t][2]
tiers={'pilot':['gemma-3-4b-it','llama8b','qwen3-8b'],
 't1':['smollm3-3b','llama-3.2-3b','phi-4-mini','qwen2.5-7b','granite-4.2-8b','gpt-oss-20b','qwen3-32b','yi-1.5-9b','deepseek-v2-lite'],
 't2':['marin-8b','qwen3.5-9b','ministral-3-14b','phi-4','ernie-4.5-21b','gemma-3-27b-it','exaone-4.0-32b','gemma-3-12b-it','olmo-3.1-32b'],
 'topup':['glm-4.7-flash','hunyuan-7b','seed-oss-36b'],'opt':['falcon-h1-34b'],'pi_option':['internlm3-8b (est.)','minicpm3-4b (est.)']}
for t in sum(tiers.values(),[]): print(f"{t:22s} {M[t][0]:5.1f}B {M[t][1]:6.2f} p/s {mins(t):6.0f} min ${cost(t):6.2f}")
for k,l in tiers.items(): print(k,'min %.0f'%sum(mins(x) for x in l),'$%.2f'%sum(cost(x) for x in l))
pods={'stA':['smollm3-3b','llama-3.2-3b','phi-4-mini','qwen2.5-7b','granite-4.2-8b','yi-1.5-9b','gpt-oss-20b'],'stB':['qwen3-32b','deepseek-v2-lite'],
 'stC':['marin-8b','qwen3.5-9b','ministral-3-14b','ernie-4.5-21b'],'stD':['phi-4','gemma-3-12b-it','olmo-3.1-32b'],'stE':['gemma-3-27b-it','exaone-4.0-32b'],
 'stG':['glm-4.7-flash','hunyuan-7b','seed-oss-36b']}
for p,l in pods.items(): m=sum(mins(x) for x in l); print(p,'min %.0f h %.1f $%.2f'%(m,m/60,sum(cost(x) for x in l)))
pilot_h = (6*15 + 40 + sum(mins(x) for x in tiers['pilot']))/60
print('stP h %.2f $%.2f (6 smoke x 15 min + judge 40 min + trio)'%(pilot_h, pilot_h*rate))
