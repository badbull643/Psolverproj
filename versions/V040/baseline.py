from corrected import *
from functools import cache
def raw(C,b):
 w=C[-1];D=BDD(grouped(C));u=D.compile(C)
 def price(m):return sum(w[i] for i in bits(m))
 @cache
 def rec(x,k):
    S=D.support(x)
    if price(S)<=k:return True
    A=[]
    for j in bits(S):
        if w[j]>k:continue
        l=D.restrict(x,{j:0});h=D.restrict(x,{j:1})
        A.append((w[j]+max(price(D.support(l)),price(D.support(h))),j,l,h))
    return any(rec(l,k-w[j]) and rec(h,k-w[j]) for _,j,l,h in sorted(A))
 ans=rec(u,b);n=rec.cache_info().currsize;rec.cache_clear();return ans,n
C=json.load(open('cases.json'));A=json.load(open('audit.json'));B={};t=now()
for s,(_,_,(d,p,st,n),_,m,_) in A.items():
 w=C[s][-1]
 if p:
    D=BDD(grouped(C[s]));u=D.compile(C[s])
    # Replay by restrictions so terminal IDs need no matching allocation order
    def checktree(x,T):
        k=sum(w[i] for i in bits(T[1]))
        if T[0]=='leaf':
            assert D.support(x)==T[1];return k
        a,*R=bits(T[1])
        for i in R:assert paired(D,x,a,i)
        return k+max(checktree(D.restrict(x,{a:b,**dict.fromkeys(R,0)}),T[2+b]) for b in (0,1))
    assert checktree(u,p)==d
 if m:
    a=now();ok,h=raw(C[s],d);B[s]=[h,now()-a];assert ok==bool(p)
json.dump(B,open('baseline.json','w'));print(len(B),sum(x[0] for x in B.values()),sum(x[1] for x in B.values()),now()-t,resource.getrusage(0).ru_maxrss)
