"""Secondary verification by direct truth tables and different cost minimisation."""
from audit import *
from model import ones
def check_fixed(M):
    p,V,C,A=M;N=1<<p
    # Restrict the entire input alphabet to a chosen support. Two parity levels
    # on this support are exactly one product on this support.
    P=[sum(dot(a,x)<<x for x in range(N)) for a in range(N)]
    def cost(allowed,adaptive):
        best=p+1
        for u in range(1,N):
            sides=[]
            for s in [P[u],V^P[u]]:
                sides.append([u|v for v in range(N) if any(not (s&P[v]&~A[i]) for i in allowed) and any(not (s&~P[v]&~A[i]) for i in allowed)])
            if all(sides):
                if adaptive:best=min(best,max(min(v.bit_count() for v in B) for B in sides))
                else:best=min(best,min((v|w).bit_count() for v,w in product(*sides)))
        return best
    return [min(cost(z,a) for z in combinations(range(len(A)),2)) for a in (False,True)]+[cost(range(len(A)),True)]
def tests():
    I=load('inputs');H=load('diagnostic');T=load('control');C=Counter()
    for k,D in I.items():
        p,V,F,A=M=compile_task(D)
        a,proof=T[k]
        if a:
            if a[0]=='const':assert A[a[1]]==V
            else:
                _,i,j,c,u,v=a
                for x in range(1<<p):assert A[[i,j][dot(c,x+(1<<p))^(dot(x,u)*dot(x,v))]]>>x&1
        for i,j,why,b,*_ in proof:
            R=A[i]^A[j]
            if why=='blocked':
                assert b&R==b and dot(b,A[j]) and reduce(xor,(expand(x,p) for x in ones(b)))==0
            else:
                for x in ones(R):assert dot(expand(x,p),b)==(A[j]>>x&1)
                base=dot(b,expand(0,p))
                rows=[sum((dot(b,expand((1<<l)^(1<<t),p))^dot(b,expand(1<<l,p))^dot(b,expand(1<<t,p))^base)<<t for t in range(p)) for l in range(p)]
                r=len(independent(enumerate(rows)))
                assert r==2 if why=='factor' else r>2
                if why=='unique':assert len(independent((x,expand(x,p)) for x in ones(R)))==1+p+p*(p-1)//2
            C[why]+=1
        h=H[k]
        if 'gate' in h:
            assert check_fixed(M)==[h[z][0] for z in ('gate','pairtree','tree')]
            C['costs']+=1
    # Example where the per-denial minimum differs for single gates and quadratics.
    zero=[x for x in range(16) if (x&3==3)==(x&12==12)]
    assert len(zero)==len(independent((x,expand(x,4)) for x in zero))==10
    assert len(independent((x,expand(x,4)) for x in range(16)))==11
    for u,v,c in product(range(16),range(16),range(32)):
        f=lambda x:dot(x|16,c)^(dot(x,u)*dot(x,v))
        if not any(map(f,zero)):assert not any(map(f,range(16)))
    # Every subset of 9 points misses a nonzero single-gate test, by enumerating
    # evaluation supports and checking all such subsets.
    N=16;P=[sum(dot(x|16,c)<<x for x in range(16)) for c in range(32)]
    family={a^(u&v) for a,u,v in product(P,P[:16],P[:16])}-{0}
    for z in combinations(range(16),9):
        mask=sum(1<<x for x in z)
        assert any(not w&mask for w in family)
    print(C,'test set',zero,'nonzero one-gate functions',len(family))
if __name__=='__main__':tests()
