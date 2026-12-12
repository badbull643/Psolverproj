"""Expression search. Observations and straight-line terms use distinct index spaces."""
from itertools import combinations,combinations_with_replacement
from functools import lru_cache
from time import perf_counter_ns as ns
from collections import Counter
from random import Random
from cases import generate
import json,csv,math

def val(e,v):
    if type(e)==int:return v[e]
    op,x,y=e;a=val(x,v);b=val(y,v)
    return a+b if op=='+' else a-b if op=='-' else a*b

def combine(op,A,B):
    if op=='*':
        C={}
        for a,x in A.items():
            for b,y in B.items():
                k=tuple(i+j for i,j in zip(a,b))
                C[k]=C.get(k,0)+x*y
    else:
        C=A.copy()
        for k,y in B.items():C[k]=C.get(k,0)+(y if op=='+' else -y)
    return {k:v for k,v in C.items() if v}
def poly(t):
    if type(t)==int:return {tuple(int(i==t) for i in range(6)):1}
    o,l,r=t
    return combine(o,poly(l),poly(r))
def expand(e,O):
    if type(e)==int:return O[e]
    return e[0],expand(e[1],O),expand(e[2],O)
def quotient(L,R):
    A=poly(L);B=poly(R);Q={}
    while B:
        a=max(A);b=max(B)
        k=tuple(y-x for x,y in zip(a,b))
        if min(k)<0 or B[b]%A[a]:return None
        Q[k]=B[b]//A[a]
        B=combine('-',B,combine('*',A,{k:Q[k]}))
    assert combine('*',A,Q)==poly(R)
    return sorted(Q.items())
def worlds(L,R,O):
    # same fixed contrasts for every task. Include a dense evaluation for the root index.
    base=[2,3,5,7,11,13]
    rows=[]
    for v in [base]+[[(-1 if j==i else a) for j,a in enumerate(base)] for i in range(6)]+[[int(j==i) for j in range(6)] for i in range(6)]+[[1]*6,[0]*6]:
        l=val(L,v);r=val(R,v)
        if not l:
            if r:return [],v
            continue
        if r%l:return [],v
        rows.append(([val(o,v) for o in O],r//l,v))
    return rows,None
def splits(bag):
    for k in range(1,len(bag)//2+1):
        for x in sorted(set(combinations(bag,k))):
            rest=list(bag)
            for j in x:rest.remove(j)
            y=tuple(rest)
            if len(x)<len(y) or x<=y:yield x,y
def solve(task,arm):
    L,R,O=task;test=arm.startswith('need');inv=arm.endswith('inv')
    C=Counter();proofs=[];seen=set();start=ns()
    rows,bad=worlds(L,R,O)
    timing=[ns()-start,0,0]
    if bad is not None:return dict(bad=bad,expr=None,clauses=[],work=dict(C)),timing
    V,T,_=rows[0]
    def cut(bag):
        S=frozenset(bag)
        if S in seen:return False
        C['supports']+=1
        for p in proofs:
            C['clause_tests']+=1
            if S.isdisjoint(p[2]):return True
        D={}
        for i,(obs,target,_) in enumerate(rows):
            C['row_probes']+=1
            key=tuple(obs[j] for j in S)
            if key in D:
                j=D[key]
                if rows[j][1]!=target:
                    dif=[k for k,a in enumerate(obs) if a!=rows[j][0][k]]
                    proofs.append([j,i,dif]);return True
            else:D[key]=i
        seen.add(S);return False
    @lru_cache(None)
    def sub(bag):
        if len(bag)==1:return [(V[bag[0]],bag[0])]
        r=[]
        for x,y in splits(bag):
            for a,l in sub(x):
                for b,q in sub(y):
                    r.extend([(a+b,('+',l,q)),(a-b,('-',l,q)),(b-a,('-',q,l)),(a*b,('*',l,q))])
        C['intermediate']+=len(r)
        return r
    @lru_cache(None)
    def index(y):
        I={}
        for b,q in sub(y):I.setdefault(b,[]).append(q);C['indexed']+=1
        return I
    def check(e):
        C['numeric_hits']+=1
        for obs,t,_ in rows[1:]:
            C['extra_tests']+=1
            if val(e,obs)!=t:return False
        z=ns();C['symbolic']+=1
        good=poly(R)==combine('*',poly(L),poly(expand(e,O)))
        timing[2]+=ns()-z
        return good
    def goal(bag):
        if len(bag)==1:
            C['tries']+=1
            if V[bag[0]]==T and check(bag[0]):return bag[0]
        for x,y in splits(bag):
            for a,l in sub(x):
                if inv:
                    I=index(y)
                    for op,b in enumerate([T-a,a-T,T+a,T//a if a and T%a==0 else None]):
                        C['tries']+=1
                        if b is None:qs=(q for _,q in sub(y)) if a==T==0 else ()
                        else:qs=I.get(b,())
                        for q in qs:
                            e=[('+',l,q),('-',l,q),('-',q,l),('*',l,q)][op]
                            if check(e):return e
                else:
                    for b,q in sub(y):
                        for op,t in enumerate((a+b,a-b,b-a,a*b)):
                            C['tries']+=1
                            if t==T:
                                e=[('+',l,q),('-',l,q),('-',q,l),('*',l,q)][op]
                                if check(e):return e
    def search():
        for k in range(1,5):
            for bag in combinations_with_replacement(range(len(O)),k):
                C['bags']+=1
                if test:
                    z=ns();skip=cut(bag);timing[1]+=ns()-z
                    if skip:C['skipped']+=1;continue
                e=goal(bag)
                if e is not None:return e
    e=search()
    sub.cache_clear();index.cache_clear()
    return dict(expr=e,bad=None,clauses=proofs,work=dict(C)),timing
def main():
    rows=[];data={};times=[];s=ns();tasks=list(generate());setup=ns()-s
    for i,(f,t,task) in enumerate(tasks):
        key=f+str(t);data[key]={'given':task}
        arms=['plain','need','inv','need_inv','division']
        for arm in arms[i%5:]+arms[:i%5]:
            s=ns()
            if arm=='division':
                result={'polynomial':quotient(*task[:2])};ts=[0]*3;ok=result['polynomial'] is not None
            else:result,ts=solve(task,arm);ok=result['expr'] is not None
            times.append([ns()-s]+ts)
            data[key][arm]=result;C=Counter(result.get('work',{}))
            rows.append(dict(case=key,family=f,arm=arm,proved=int(ok),counter=int(result.get('bad')!=None),early=int(ok and arm!='division' and C['tries']<=128),clauses=len(result.get('clauses',[])),**{k:C[k] for k in 'tries intermediate indexed numeric_hits extra_tests symbolic bags skipped supports row_probes clause_tests'.split()}))
    with open('proof.csv','w',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    for name,d in [('proof',data),('proof_time',dict(setup=setup,rows=times))]:
        open(name+'.json','w').write(json.dumps(d,sort_keys=True)+'\n')
if __name__=='__main__':main()
