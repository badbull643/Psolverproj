"""Compile a diagonal expression to a subspace over GF(2) and count exact ties."""
from grammar import *
from study import write,now
import json
from collections import Counter

def echelon(rows):
    # High pivots first. Endpoints are the lowest w bits.
    basis={}
    for x in rows:
        while x:
            p=x.bit_length()-1
            if p not in basis: basis[p]=x;break
            x^=basis[p]
    for p in sorted(basis):
        for q in basis:
            if q>p and basis[q]>>p&1:basis[q]^=basis[p]
    return tuple(basis[p] for p in sorted(basis))
def transformations(A,B):
    d=len(A);w=d*d
    def rows(fn,M):
        images=[fn(M,1<<i,d) for i in range(w)]
        return tuple(sum(1<<j for j,x in enumerate(images) if x>>i&1) for i in range(w))
    return [tuple(1<<i for i in range(w)),rows(left,A),rows(right,B)]
def compile_diag(t,maps):
    w=len(maps[0]);eq=[];count=1
    def visit(t,u,v):
        nonlocal count
        if t<3:
            eq.extend((row<<(w*u))^(1<<(w*v+i)) for i,row in enumerate(maps[t]))
            return
        op,*ab=nodes[t]
        if op=='~':return visit(ab[0],v,u)
        if op=='&':
            visit(ab[0],u,v);visit(ab[1],u,v);return
        k=count;count+=1
        visit(ab[0],u,k);visit(ab[1],k,v)
    visit(t,0,0)
    return tuple(x for x in echelon(eq) if x<1<<w),len(eq),w*count
def ties(w,tests):
    # Intersections indexed by subsets, then invert the superset sums.
    tables=[()]
    for eq in dict.fromkeys(e for e in tests if e):
        tables.extend([echelon(e+eq) for e in tables])
    counts=[1<<(w-len(e)) for e in tables]
    for i in range(len(tables).bit_length()-1):
        for j in range(len(tables)):
            if not (j>>i)&1:counts[j]-=counts[j|1<<i]
    assert min(counts)>=0 and sum(counts)==1<<w
    return sum(x*(x-1)//2 for x in counts),len(tables),sum(x>0 for x in counts)
def diag_mask(eq):
    return sum(1<<x for x in range(16) if all((x&r).bit_count()%2==0 for r in eq))
def independent(A,B):
    # Direct 2 by 2 matrix product in column-major order
    def mul(M,F):
        return sum((sum(((M>>(i+2*k))&1)*((F>>(k+2*j))&1) for k in range(2))%2)<<(i+2*j)
                   for i in range(2) for j in range(2))
    return [I,tuple(1<<mul(A[0]+4*A[1],x) for x in range(16)),
              tuple(1<<mul(x,B[0]+4*B[1]) for x in range(16))]
def check_small():
    n=0;start=now()
    for rec in json.load(open('test.json')):
        if rec['family']!='hom':continue
        A,B=rec['spec'];maps=transformations(A,B)
        V=independent(A,B)
        assert list(map(list,V))==rec['V']
        for t in order:V.append(evalone(t,V))
        for t in range(len(V)):
            eq,_,_=compile_diag(t,maps)
            assert diag(V[t])==diag_mask(eq)
            n+=1
        sched=[1,2]+M[rec['kind']]['seq'][:16]
        E=[compile_diag(t,maps)[0] for t in sched]
        for k,expected in zip([2,6,18],[rec['ties']]+[rec['ties']-s for s in rec['scores']['type'][:2]]):
            assert ties(4,E[:k])[0]==expected
    print('checked',n,'small masks')
    return now()-start
def run(A,B):
    start=now();w=len(A)**2
    maps=transformations(A,B)
    kind='bijection' if all(len(echelon(m))==w for m in maps[1:]) else 'function'
    sched=[1,2]+M[kind]['seq'][:16]
    s=now();eqs=[compile_diag(t,maps) for t in sched];end=now()
    E=[e[0] for e in eqs]
    summary=[ties(w,E[:k]) for k in (2,6,18)]
    finish=now()
    # Direct fixed-point tests, image tests and fixed points of squares.
    def direct():
        for idx,m in enumerate(maps[1:]):
            assert E[idx]==echelon(x^(1<<i) for i,x in enumerate(m))
            imsize=1<<len(echelon(m))
            for k in range(2,len(E)):
                c='RS'[idx]
                if name(sched[k])==f'(~{c}*{c})':assert 1<<(w-len(E[k]))==imsize
                if name(sched[k])==f'({c}*{c})':
                    def sq(x):
                        result=0
                        for i in ones(x):result^=m[i]
                        return result
                    assert E[k]==echelon(sq(x)^1<<i for i,x in enumerate(m))
    direct()
    return dict(A=A,B=B,kind=kind,tests=sched,equations=eqs,summary=summary),[s-start,end-s,finish-end,now()-finish]
if __name__=='__main__':
    M=json.load(open('orders.json'))
    r=Random(530004);d=6;shift=[0,1,2,4,8,16];identity=[1,2,4,8,16,32]
    T={'check':check_small()};result={}
    for label,(A,B) in [('random',[[r.randrange(64) for _ in range(d)] for _ in range(2)]),
                        ('shift',(shift,shift)),('identity',(identity,identity))]:
        result[label],T[label]=run(A,B)
        print(label,result[label]['kind'],result[label]['summary'])
    write('compact.json',result);write('compact_ns.json',T)
