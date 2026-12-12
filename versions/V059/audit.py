"""Separate target walk and direct prefix check without using the mined law list."""
from core import *
import csv
from itertools import combinations
from collections import Counter
def verify(name,rows):
    q=load(name+'.json');D=q['D'];F=q['F'];m=len(D);N=q['sizes'][0]
    assert len(F)==len(set(F))==sum(q['sizes'])
    if name=='grid':
        grid={x for x in range(1<<15) if all((not i%5 or x>>(i-1)&1) and (i<5 or x>>(i-5)&1) for i in bits(x))}
        assert grid==set(D)
        for f,terms in zip(F,q['expr']):
            assert f==sum(1<<j for j,x in enumerate(D) if any(x&p==p and x&b==0 for p,b in terms))
    base=[sum(1<<i for i,f in enumerate(F[:N]) if f>>x&1) for x in range(m)]
    full=(1<<N)-1
    types=[i for i,v in enumerate(q['sizes']) for _ in range(v)]
    arms=sorted(set(r['policy'] for r in rows))
    for a in arms:
        T=load(name+'_'+a+'.json')['tree']
        @lru_cache(None)
        def prefix(j,obs):
            if len(obs) in (4,8) or j<0:
                M=[base[x] if ans else full^base[x] for x,ans in obs]
                short=any(not (u&v&w) for u,v,w in combinations(M+[full,full],3))
                p=full
                for x in M:p&=x
                if j<0 or len(obs)==8:return short,not p
            return None
        tot=[Counter() for _ in range(4)];seen=set()
        for i,f in enumerate(F):
            d=0;w=0;j=0;path=[];r=tot[types[i]]
            while j>=0:
                seen.add(j);x,y,z=T[j];d+=1;w+=D[x].bit_count()
                ans=f>>x&1;j=y if ans else z
                if d<=8:
                    path.append((x,ans))
                    if j<0 or d==8:
                        sm,any0=prefix(j,tuple(path));r['tiny']+=sm;r['any']+=any0
            assert j==-1-i
            r['labels']+=d;r['points']+=w;r['max']=max(d,r['max'])
        assert len(seen)==len(T)
        for row in rows:
            if row['policy']!=a:continue
            for k in {'0':['labels','points'],'8':['tiny','any'],'4':[]}[row['budget']]:
                assert tot[int(row['group'])][k]==round(float(row[k])*int(row['n']))
    print(name,len(arms)*len(F),'walks verified',flush=True)
if __name__=='__main__':
    t=now()
    with open('results.csv') as f:records=list(csv.DictReader(f))
    for name in ['sets','linear','arithmetic','grid']:verify(name,[r for r in records if r['domain']==name])
    save('audit_ns.json',now()-t)
