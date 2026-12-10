"""New source certificate generator with relaxed budgets and noncanonical dominators.
Historical bridge copied unchanged except final root assertion allows stronger bounds.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'bridge'))
from check_bridge_relaxed import Chv
from context_solver import vertices,delete,incident,tau,lp2,comps,fact,dead,residual,isdead,subsets
from verify_context import verify
from random import Random
from itertools import combinations
from collections import Counter
R=Random(2026120402);C=Counter()

def build(G,b,mode):
    root=('i',G,b);proof={};orders={}
    def put(s,children,op):
        proof[s]=(frozenset(children),op);C['source_'+op[0]]+=1
    def instance(s):
        if s in proof:return
        _,E,b=s;V=vertices(E);assert tau(E)>b
        if not E or b<0 or (lp2(E)>2*b and mode==0):
            put(s,(),('leaf',));return
        cc=comps(E)
        if len(cc)>1 and R.random()<.55:
            L=[('i',e,tau(e)-1) for e in cc];a,e,bb=L[0];L[0]=(a,e,bb-(tau(E)-1-b));put(s,L,('compose',tuple(L)))
            for w in L:instance(w)
            return
        if R.random()<.25:
            candidates=[]
            for e in sorted(E):
                D=E-{e}
                if tau(D)>b:candidates.append(D)
            if candidates:
                w=('i',R.choice(candidates),b);put(s,(w,),('weak',));instance(w);return
        v=R.choice(sorted(V));N=vertices(incident(E,{v}))|{v}
        if mode==0 or R.random()<.30:
            a=('i',delete(E,{v}),b-1);z=('i',delete(E,N),b-len(N)+1);put(s,(a,z),('exact',v));instance(a);instance(z);return
        # Full fixed order; random legal overcoverage and cost decreases.
        order=tuple(R.sample(sorted(V),len(V)));orders[s]=order
        def choose(A,D,c):
            ds=[D]
            for _ in range(5):ds.append(frozenset(e for e in sorted(D) if R.random()<.8))
            legal=[]
            for D1 in ds:
                if isdead(D1,A):
                    legal.append(dead(s,A,next(e for e in sorted(D1) if set(e)<=A)));continue
                m=min(len(Q) for Q in subsets(V-A) if all(Q.intersection(e) for e in D1))
                for c1 in range(c,m):legal.append(fact(s,A,D1,c1))
            assert legal
            f=R.choice(legal)
            if f[0]=='f':
                C['overcoverage']+=int(f[3]<D);C['cost_decreases']+=int(f[4]>c)
            return f
        def walk(f):
            if f in proof:return
            if f[0]=='d':put(f,(),('leaf',));return
            _,_,A,D,c=f;j=len(A)
            if j==len(V):assert not D and c<0;put(f,(),('leaf',));return
            if j and R.random()<.30:
                z=residual(f);put(f,(z,),('close',));instance(z);return
            v=order[j];B=A|{v};a=choose(B,D,c);z=choose(B,delete(D,{v}),c-1);put(f,(a,z),('extend',v,a,z));walk(a);walk(z)
        f=choose(frozenset(),E,b);put(s,(f,),('enter',));walk(f)
    instance(root);verify(proof,orders,root);return proof,orders,root

def run(G):
    if not G:return
    for b in range(-1,tau(G)):
        for mode in (0,1):
            p,o,r=build(G,b,mode);q=Chv(G);q.compile(p,r);q.replay();C['certificates']+=1;C['relaxed_certificates']+=int(b<tau(G)-1);C['translated_lines']+=len(q.lines);C['source_nodes']+=len(p)
            C['stronger_roots']+=int(q.lines[-1][1]<len(vertices(G))-b-1) if q.lines[-1][0]==vertices(G) else 0
            # Soundness independently confirmed by the verifier and every local replay.
if __name__=='__main__':
    for n in range(2,5):
        E=list(combinations(range(n),2))
        for mask in range(1<<len(E)):run(frozenset(e for j,e in enumerate(E) if mask>>j&1))
    for n in range(5,9):
        for _ in range(12):run(frozenset(e for e in combinations(range(n),2) if R.random()<.45))
    print('seed=2026120402');print('\n'.join(f'{k}={v}' for k,v in sorted(C.items())));print('ALL ASSERTIONS PASSED')
