from compact import *
def tight(D):
    t=ns();p,n,S=D;unit=1<<(p-2)
    freq=[sum(1<<(p-len(E)) for m,E in S if m>>i&1) for i in range(n)]
    # A plan omitting i would induce a unique answer on every region.
    cand=[]
    for i in range(n):
        A=[(m&~(1<<i),E) for m,E in S]
        if all(m.bit_count()==1 for m,E in A) and any(sum(1<<(p-len(E)) for m,E in A if m==1<<j)%unit for j in range(n)):
            cand.append(i)
    assert len(cand)==1
    i=cand[0]
    if freq[i]<unit:return [i,[],[]],ns()-t
    assert freq[i]==unit
    C=[(m,flat(p,E)) for m,E in S];W=[F for m,F in C if m>>i&1]
    a=W[0][0];E=[(z,0) for y,B in W for z in [y^a]+B]
    _,basis=flat(p,E)
    # If fewer than two independent forms are constant, no quarter-flat exists.
    assert len(basis)<=2
    Q=sorted(list(enumerate_roots((0,basis)))[1:]) if len(basis)==2 else []
    R=[]
    for q in Q:
        L=[]
        for b in range(2):
            for pair in combinations(range(n),2):
                h=fit(p,C,q,b,pair)
                if h:L.append(h);break
        if len(L)==2:
            plan=[q]+L;verify(D,plan);R.append(plan)
    return [i,Q,R],ns()-t
def control(D,result):
    p,n,S=D;i,Q,R=result
    if Q:
        # Obtain the four candidate combinations from a single largest cell
        # (eight including zero if its codimension is three).
        W=[E for m,E in S if m>>i&1]
        B=min(W,key=len);assert len(B)==3
        Q0=[]
        for mask in range(1,1<<len(B)):
            a=b=0
            for j,(q,t) in enumerate(B):
                if mask>>j&1:a^=q;b^=t
            if all(not consistent(E+[(a,1-b)]) for E in W):Q0.append(a)
        assert sorted(Q0)==Q
    if p<=7:
        from verify import reference
        ref=reference(expand(D),{},'check',Counter())
        assert ref['joint']==sum(1<<a[0] for a in R)
if __name__=='__main__':
    I=load('regions');O={};T={}
    for j in range(3):
        for k,D in I.items():
            r,t=tight(D);assert O.setdefault(k,r)==r;T.setdefault(k,[]).append(t)
            assert bool(r[2])==(k[-1]=='0')
    for k,r in O.items():control(I[k],r)
    save('tight_results',O);save('tight_times',T)
    # Four affinely independent points form a nonflat support of size four.
    bad=[0,1,2,4]
    assert not any(all(not parity(x,q) for x in bad) and all(not parity(x,v) for x in bad) for q,v in combinations(range(1,16),2))
    print(Counter((len(Q),len(R)) for i,Q,R in O.values()))
    for p in (0,12,24,48,96):
        S=[k for k,D in I.items() if (D[0]==p if p else D[0]<=7)]
        print(p,len(S),median(sum(z) for z in zip(*(T[k] for k in S)))/1e6)
