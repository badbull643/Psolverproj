import json,re
from collections import defaultdict,Counter
def read(p):return {s:r for s,dt,r in map(json.loads,open(p))}
R=read('final.jsonl');A=read('raw.jsonl')
print('changes', [s for s in R if R[s]['filter'].get('tree')!=A[s]['filter'].get('tree')])
T=defaultdict(list)
for s in R:T[re.split('[0-9]',s)[0] if not s.startswith('bench') else 'bench'].append(s)
T['fresh']=sum((T[k] for k in ['unequal','shared','context','triple']),[])
for k,L in T.items():
 print(k,len(L))
 for m in R['old']:
    Z=[R[s][m] for s in L]
    print(m,Counter(r.get('stop','hit' if r.get('cost')==R[s]['filter'].get('cert',{}).get('degree') else 'miss') for s,r in zip(L,Z)),round(sum(r['time'] for r in Z)*1000,2),max(r['nodes'] for r in Z),sum(r['counts'].get('derivatives',0) for r in Z),sum(r['counts'].get('pairs',0) for r in Z))
for s in ['old','t4_32','bench24_4','bench965_4','context0']:
 r=R[s]['filter'];print(s,r['cert']['degree'],r['cert']['forced'],r.get('tree',[])[:2],r['counts'],[z.get('cost',z.get('stop')) for z in R[s].values()])
print('fresh differences',[(s,R[s]['filter']['cost'],R[s]['sym']['cost']) for s in T['fresh'] if R[s]['filter'].get('cost')!=R[s]['sym'].get('cost')])
print('dt',sum(dt for s,dt,r in map(json.loads,open('final.jsonl'))))
