"""Independent census via set operations, scalar predictions and target-by-target replay."""
from core import *
import csv
from collections import Counter
def census(name,q):
    n=q['n']
    E=[set(bits(a)) for a in range(1<<n)]
    if name=='linear':
        E=[a for a in E if all(((x+1)^(y+1))-1 in a for x in a for y in a if x!=y)]
    E.sort(key=lambda a:(len(a),sum(1<<v for v in a)))
    assert E==[set(bits(i)) for i in q['D']]
    A=set();B=set()
    for p in E:
        for b in [None]+sorted(E[-1]-p):
            x=sum(1<<j for j,t in enumerate(E) if p<=t and b not in t)
            (A if b is None else B).add(x)
    union=lambda R:{x|y for x in R for y in R}
    G=[A,B-A,union(A)-A,union(A|B)-A-B-union(A)]
    assert len(set(q['F']))==sum(map(len,G))==len(q['F'])
    for h,(f,g,expr) in enumerate(zip(q['F'],q['group'],q['expr'],strict=True)):
        assert f in G[g]
        terms=[(set(bits(p)),set(bits(b))) for p,b in expr]
        assert all(len(b)<=1 and not p&b for p,b in terms)
        assert f==sum(1<<j for j,t in enumerate(E) if any(p<=t and t.isdisjoint(b) for p,b in terms))
        # Independent semantic classification by upward closure and interval hull.
        Y=[t for j,t in enumerate(E) if f>>j&1]
        s=set.intersection(*Y);u=set.union(*Y)
        nonmono=any(a<=t and not (f>>j&1) for j,t in enumerate(E) for a in Y)
        gap=any(s<=t<=u and not (f>>j&1) for j,t in enumerate(E))
        assert int(nonmono)+2*int(gap)==g
    return E
def replay(q,E,a,metrics):
    T=load(q['name']+'_'+a+'.json')['tree'];tot=[Counter() for _ in range(4)]
    for h,(f,g) in enumerate(zip(q['F'],q['group'])):
        i=d=c=0;asked=set();pos=[];neg=[]
        while i>=0:
            x,l,r=T[i];assert x not in asked;asked.add(x)
            d+=1;c+=len(E[x])
            if (f>>x)&1:i=l;pos.append(E[x])
            else:i=r;neg.append(E[x])
            if d==8 or (i<0 and d<8):
                s=set.intersection(*pos) if pos else E[-1]
                u=set.union(*pos) if pos else set()
                tot[g]['detected']+=any(s<=n for n in neg)
                proof=int(any(p<=n for p in pos for n in neg))+2*int(bool(pos and any(s<=n<=u for n in neg)))
                tot[g]['witness_ops']+=proof==g and g!=0
        assert -1-i==h
        tot[g]['spent']+=d;tot[g]['weight']+=c
    for g,r in enumerate(tot):
        for k in ['spent','weight','detected','witness_ops']:
            b=8 if k in ['detected','witness_ops'] else 0
            assert round(float(metrics[a,g,b][k])*q['sizes'][g])==r[k]
def main():
    R=list(csv.DictReader(open('results.csv')))
    for name in ['sets','linear']:
        q=load(name+'.json');E=census(name,q)
        m={(r['arm'],int(r['group']),int(r['budget'])):r for r in R if r['domain']==name}
        for a in sorted({k[0] for k in m}):replay(q,E,a,m)
        print(name,len(E),len(q['F']),'semantic flags and trees verified',flush=True)
if __name__=='__main__':
    t=now();main();save('verify_ns.json',now()-t)
