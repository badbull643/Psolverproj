import json,statistics,collections
def load(n):return json.load(open(n+'.json'))
Z=load('depth2');T=load('depth2_time')
for B in [False,True]:
 for a in ('first','batch','table','basis'):
    K=[k for k in Z if k.startswith('fresh')==B and k.endswith(':'+a)]
    print('new' if B else 'old',a,len(K),collections.Counter(Z[k]['score'] for k in K),'rows',sum(Z[k]['examples'] for k in K),'splits',sum(Z[k]['C'].get('split',0) for k in K),'raw samples',sum(Z[k]['C'].get('generated',0) for k in K),'total ms',[round(sum(sum(T[k][i]) for k in K)/1e6,2) for i in range(3)])
