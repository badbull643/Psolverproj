"""Independent ordered enumeration of actions at root and one six-answer history."""
from core import *
import csv
from itertools import combinations
from collections import Counter
def verify(name):
    q=load(name+'.json');n=len(q['D']);m=len(q['F'])
    U=(1<<m)-1;off=0;groups=[]
    for s in q['sizes']:groups.append(((1<<s)-1)<<off);off+=s
    mask=[sum(1<<i for i,f in enumerate(q['F']) if f>>x&1) for x in range(n)]
    tests=[(U^v,v) for v in mask]
    @lru_cache(None)
    def hit(record):
        return any(not (x&y&z&groups[0]) for x,y,z in combinations([tests[i][a] for i,a in record]+[U,U],3))
    def opt(arm,T,j,B,record):
        key=arm[:-1];K=[x for x in range(n) if all(x!=i for i,a in record)]
        def terminal(V,rec):
            if not V:return (0,0)
            cs=[(g&V).bit_count() for g in groups]
            mass=sum(c*w for c,w in zip(cs,q['prior'])) if key not in ('edge','uniform') else sum(cs)
            if key=='any':loss=mass if cs[0] else 0
            elif key=='short':loss=0 if hit(rec) else mass
            elif key=='edge':loss=mass*sum(a*b for a,b in combinations(cs,2))
            else:loss=0
            return (loss,mass**2)
        def total(L):
            x,y=zip(*L)
            return (sum(x),sum(y))
        best=[]
        for x in K:
            R=[record+((x,a),) for a in (0,1)];vs=[v&B for v in tests[x]]
            first=total([terminal(v,r) for v,r in zip(vs,R)])
            if arm[-1]=='1':best.append((first,first,x,None,None));continue
            rows={}
            for a in (0,1):
                for u in K:
                    if u==x:continue
                    rows[a,u]=total([terminal(vs[a]&tests[u][b],R[a]+((u,b),)) for b in (0,1)])
            if arm[-1]=='F':
                end,u=min((total([rows[0,u],rows[1,u]]),u) for u in K if u!=x)
                best.append((end,first,x,u,u))
            else:
                (v,b),(w,c)=[min((rows[a,u],u) for u in K if u!=x) for a in (0,1)]
                best.append((total([v,w]),first,x,b,c))
        _,_,x,b,c=min(best)
        assert x==T[j][0],(arm,name,record)
        if b!=None:
            for u,i in [(b,T[j][2]),(c,T[j][1])]:
                if i is not None and i>=0:assert T[i][0]==u
        hit.cache_clear()
    for a in [t+h for t in ['short','any','prior','uniform','edge'] for h in '12']+['priorF','shortF']:
        T=load(name+'_'+a+'.json')['tree']
        j=0;B=U;record=()
        opt(a,T,j,B,record)
        for _ in range(6):
            x,y,no=T[j];z=int((mask[x]&B).bit_count()*2>B.bit_count())
            record+=((x,z),);B&=tests[x][z];j=y if z else no
        opt(a,T,j,B,record)
    print(name,'24 independently optimised decisions verified',flush=True)
if __name__=='__main__':
    t=now()
    for name in ['sets','linear','arithmetic','grid']:verify(name)
    save('choices_ns.json',now()-t)
