import json
from collections import Counter,defaultdict
Z=defaultdict(Counter);H=defaultdict(list)
for p in ['seven','four']:
 for s,w,d,z,E,*times in map(json.loads,open(p+'.jsonl')):
    K=(s[:3] if p=='seven' else 'four',sum(w));C=Z[K];C.update(z);C['tasks']+=1
    C['anygap']+=bool(E);C['anystrict']+=any(q>d for B,v,q,T,l in E)
    C['any2']+=any(v[1]>d for B,v,q,T,l in E)
    for j,t in enumerate(times):C['time'+str(j)]+=t
    for B,v,q,T,l in E:
        C['labels'+str(l)]+=1
        if v[1]>d or q>d:H[K].append([s,B,v,q,l])
        if s=='2022' and B==[0,1]:print(s,w,v,q,T[1])
for k,z in Z.items():print(k,z,H[k][:6])
