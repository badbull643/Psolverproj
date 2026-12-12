"""Exploratory tests of two algebraic boundaries on the locked systems."""
from study import *
def meet(V):
    return all((x&y) in V for x in V for y in V)
def islinear(t):
    return bool(t&1) and all(t>>(x^y)&1 for x in bits(t) for y in bits(t))
def test(M):
    W=list(trace_family(M));n=len(M[0]);F=allmask(M)
    Q=[F]*n
    for w in W:
        for i in bits(w):Q[i]&=w
    Z=simulation(M)
    fail=[];wins=0
    for i in range(n):
        for j in bits(Q[i]):
            found=False
            for name,A in zip('AB',M):
                for u in bits(A[i]):
                    if not Q[u]&A[j]:
                        assert (i,j) not in Z
                        assert (pre(A,Q[u])>>i)&1 and not (pre(A,Q[u])>>j)&1
                        fail.append([i,j,name,u]);wins+=Q[j]>>i&1
                        found=True;break
                if found:break
    extra=sum(t.bit_count() for t in Q)-len(Z)
    assert (extra>0)==bool(fail)
    return extra,len(fail),wins
def main():
    L=[s for s in range(256) if islinear(s)]
    r=Counter();systems=Counter();out=[]
    for rec in json.load(open('test.json')):
        f=rec['family'];M=rec['M']
        e,n,w=test(M);out.append([e,n,w])
        r[f]+=int(e>0);systems[f]+=int(w>0)
        if f=='linear':
            for A in M:
                graph=all(t.bit_count()<=1 for t in A)
                product=len(set(A)-{0})==1
                elim=all(t.bit_count()<=1 or t&1 for t in A)
                direct=all(pre(A,p&q)==(pre(A,p)&pre(A,q)) for p in L for q in L)
                assert direct==elim==(graph or product)
                r['laws']+=direct
            if all(t.bit_count()<=1 or t&1 for A in M for t in A):
                assert not e
                r['collapse']+=1
    print(len(L),'subspaces',r,systems)
    print('directional gaps',sum(x[0] for x in out),'local failures',sum(x[1] for x in out),'directed within ties',sum(x[2] for x in out))
    save('boundary.json',out)
if __name__=='__main__':main()
