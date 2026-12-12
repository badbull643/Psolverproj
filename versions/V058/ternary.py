"""Exploratory lift search at arity three, also tests four-point law completeness."""
from lift import *
def value(t,a,b,c):return (t>>(4*a+2*b+c))&1
def solve(R,op):
    ix={tuple(r):i for i,r in enumerate(R)}
    G=[]
    for t in range(256):
        if any(all((t>>i&1)==(t>>(i^s)&1) for i in range(8)) for s in [1,2,4]):continue
        if any(apply(op,t>>x&1,t>>y&1)!=(t>>sum(apply(op,x>>i&1,y>>i&1)<<i for i in range(3))&1)
               for x,y in product(range(8),repeat=2)):continue
        Z=[ix.get(tuple(value(t,a,b,c) for a,b,c in zip(x,y,z))) for x,y,z in product(R,repeat=3)]
        if None not in Z:G.append((t,Z))
    return G
def run():
    out={}
    for g in range(3):
        D,R,O=presentation('arithmetic',g);T=solve(R,O[0])
        print(g,[t for t,L in T]);out[g]=T
        if g==1:
            (t,Z),=T
            scopes={sum(1<<v for v in {a,b,c,d}) for (a,b,c),d in zip(product(D,repeat=3),Z) if len({a,b,c,d})==4}
            laws=load('arithmetic_laws.json')[1]
            assert {(m,s) for m,s in laws}=={(m,s) for m in scopes for s in subs(m) if s.bit_count()%2}
            print('affine quadruples',len(scopes),'forbidden assignments',len(laws))
    save('ternary.json',out)
def subs(m):
    s=m
    while s:yield s;s=(s-1)&m
if __name__=='__main__':
    t=now();run();save('ternary_ns.json',now()-t)
