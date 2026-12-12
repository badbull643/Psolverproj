"""Public development instances only. No held generator call."""
from families import triangle
from policy import execute,ARMS
from lift import integer,quadratic,synth,Limit
from explore import plain,diagnose,classify
from collections import Counter
from check64 import final,evidence
from references import external,tutte
from random import Random
from functools import lru_cache
from itertools import combinations
import json
def test():
    out=[];checks=0;edges=0;lost=0;choices=0
    for r in range(1,8):
        for gap in [0,2,4]:
            n,A=triangle(r,gap);U=(1<<n)-1
            C=Counter();z=integer(U,A,C);assert z is not None
            p=quadratic(n,A,C);can=(gap==2 or (gap==4 and r<=2))
            assert bool(p)==can,(r,gap,bool(p))
            if p:final(n,A,p)
            if gap:
                assert tutte(n,A) is not None
                D={};c=Counter();v=synth(A,n,z,c,D)
                assert v and synth(A,n,z,Counter(),{},True) is None
                l=plain(n,A,z);diagnose(n,A,z,l);l["class"]=classify(l)
                assert l['result']=='separator'
                if r>=2:
                    j=0;w=integer(U^A[j],A,Counter())
                    D.update(root=z,child=[0,j,w]);evidence(n,A,D)
                try:q=quadratic(n,A,Counter(),v)
                except Limit:
                    assert (r,gap)==(7,4);q="cap"
                if q!="cap":assert bool(q)==can
                if q and q!="cap":final(n,A,q)
                if r<=4 and gap==2:
                    frontier={U}
                    for d in range(r):
                        nxt=set()
                        for S in frontier:
                            assert integer(S,A,Counter()) is not None,(r,d,S,[k for k in range(n) if not S>>k&1])
                            checks+=1
                            for i in range(n):
                                if not S>>i&1:continue
                                # Adversary permits hub-port and opposite internal edges.
                                safe=[a for a in A if a&S==a and a>>i&1 and
                                      (a&((1<<r)-1) or not any(a>>(r+3*j)&1 for j in range(r+2)))]
                                assert safe
                                choices+=1
                                nxt.update(S^a for a in safe)
                        frontier=nxt
                if r==2 and gap==2:
                    # All one-step choices, then mutate a proof and a trigger.
                    for a in A:
                        if integer(U^a,A,Counter()) is not None:edges+=1
                        else:lost+=1
                    for fn in [lambda:final(n,A,['quad',p[1][1:]]),lambda:evidence(n,A,{'root':[0]*len(A)})]:
                        try:fn()
                        except AssertionError:pass
                        else:raise RuntimeError('corrupt evidence accepted')
            a,_,_=execute(n,A,'mrv');b,_,_=execute(n,A,'guided')
            assert a['answer']==b['answer']==('no' if gap else 'yes')
            out.append(dict(r=r,gap=gap,sets=len(A),pair=bool(p),diag_plus_pair=C['extra'],
                         mrv=a['score'],guided=b['score'],method=b['proof'],
                         stop=b['stop'],formula=D['term'] if gap else None,
                         local=l if gap else None))
    g=Random(64001)
    for t in range(120):
        n=g.randint(3,9);A=g.sample(range(1,1<<n),min((1<<n)-1,g.randint(2,18)))
        @lru_cache(None)
        def exists(S):
            if not S:return True
            return any(exists(S^a) for a in A if a&S==a and a&(S&-S))
        y=exists((1<<n)-1)
        for mode in ARMS:
            h,_,_=execute(n,A,mode)
            assert h['answer']==('yes' if y else 'no')
        p=quadratic(n,A,Counter())
        if p:assert not y;final(n,A,p)
    # Also exercise delayed code paths, including serialized proofs.
    for g in [0,2,4]:
        n,A=triangle(6,g)
        for mode in ARMS:
            h,(p,d,c),_=execute(n,A,mode)
            assert h['answer']==('yes' if g==0 else 'no')
            final(n,A,json.loads(json.dumps(p)));evidence(n,A,d)
    for gap in [0,2]:
        a,_=external(*triangle(3,gap));assert a['highs']==(2 if gap else 0)
    return dict(states=checks,surviving_responses=choices,one_step=edges,one_step_dead=lost,random=120,policies=len(ARMS),rows=out)
if __name__=='__main__':
    print(json.dumps(test(),indent=2))
