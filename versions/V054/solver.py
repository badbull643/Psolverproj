"""The engine receives two relations and a list of words. No goal mask or winning objects."""
from systems import *
class Library:
    def __init__(self,M):
        self.M=M;self.F=allmask(M)
        self.db={self.F:0};self.memo={};self.steps=[];self.rounds=0;self.work=0
    def do(self,op,a,b=None):
        if op=='&' and a>b:a,b=b,a
        key=(op,a,b)
        if key not in self.memo:
            if op=='&':z=a&b
            else:z=pre(self.M['AB'.index(op)],a)
            self.memo[key]=z
            self.steps.append([op,self.db[a],self.db[b] if b is not None else None,z])
            self.db.setdefault(z,len(self.steps))
        return self.memo[key]
    def both(self,L):
        if not L:return self.F
        t=L[0]
        for v in L[1:]:t=self.do('&',t,v)
        return t
    def begin(self,seq):
        W={'':self.F}
        for w in seq:W[w]=self.do(w[0],W[w[1:]])
        self.seed_end=len(self.steps)
def synth(M,seq):
    D=Library(M);D.begin(seq)
    while True:
        D.rounds+=1
        # Truth sets containing i constrain every observational simulator of i.
        n=len(D.db)
        keep=[[t for t in D.db if t>>i&1] for i in range(len(M[0]))]
        sims=[]
        for row in keep:
            U=D.F
            for t in row:U&=t
            sims.append(U)
        for x,row in enumerate(sims):
            for y in bits(row^(1<<x)):
                if any((t>>x&1) and not (t>>y&1) for t in D.db):continue
                found=False
                for op,A in zip('AB',M):
                    for u in bits(A[x]):
                        D.work+=1
                        if sims[u]&A[y]:continue
                        # Cover all rival successors with refutations true at u.
                        excluded=A[y];terms=[]
                        while excluded:
                            t=min(keep[u],key=lambda t:(excluded&t).bit_count())
                            assert (excluded&t)!=excluded
                            terms.append(t);excluded&=t
                        v=D.do(op,D.both(terms))
                        assert (v>>x&1) and not (v>>y&1)
                        found=True;break
                    if found:break
        if len(D.db)==n:return D
def characteristic(M):
    D=Library(M);D.begin([])
    K=[D.F]*len(M[0])
    while True:
        D.rounds+=1;N=[]
        for i in range(len(K)):
            need=list(dict.fromkeys(D.do(op,K[u]) for op,A in zip('AB',M) for u in bits(A[i])))
            N.append(D.both(need))
        if N==K:return D
        assert all(a&b==b for a,b in zip(K,N))
        K=N
def enumerate_cost(M,cap=7):
    D=Library(M);D.begin([]);layers=[[D.F]]
    costs={D.F:0}
    for k in range(1,cap+1):
        layer=[]
        def record(x):
            if x not in costs:costs[x]=k;layer.append(x)
        for t in layers[k-1]:
            for op in 'AB':record(D.do(op,t))
        for j in range(1,k):
            for a in layers[j]:
                for b in layers[k-1-j]:
                    if a<b:record(D.do('&',a,b))
        layers.append(layer)
    return D,costs
