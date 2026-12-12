import sys,itertools
from collections import Counter
from functools import lru_cache
from time import perf_counter_ns as ns
sys.path.insert(0,'inherited')
from engine import object_in,bits,solve
from secondary import run as cascade

def parity(x):return x.bit_count()&1
def observe(X,h):return sum(parity(h&x)<<i for i,x in enumerate(X))
def raw(X,a):
    q=0
    for j in bits(a):q^=X[j]
    return q
def reduce_eq(eqs,C):
    B={};C['systems']+=1
    for a,b in eqs:
        while a:
            i=a.bit_length()-1
            if i not in B:B[i]=(a,b);break
            c,d=B[i];a^=c;b^=d;C['xor']+=1
        else:
            if b:return None
    return B
def back(B,free=0):
    y=free
    for i in sorted(B):
        a,b=B[i]
        if parity(y&a)!=b:y^=1<<i
    return y
def leaves(t,P=()):
    if len(t)==1:yield P,t[0]
    else:
        for b in (0,1):yield from leaves(t[b+1],P+((1<<t[0],b),))
def depth(t):return 0 if len(t)==1 else 1+max(depth(t[1]),depth(t[2]))
def objects(kind,n,U):
    if kind=='pick':return [1<<j for j in bits(U)]
    if kind=='match':V=([i*n+j for i,j in enumerate(q)] for q in itertools.permutations(range(n)))
    if kind=='path':
        V=([a*n+b for a,b in zip((0,)+q,q+(n-1,))] for m in range(n-1) for q in itertools.permutations(range(1,n-1),m))
    return sorted(w for w in (sum(1<<i for i in v) for v in V) if not w&~U)
def oracle(D,h):
    A=D[4]
    for e,E in D[5]:
        if all(parity(a&h)==b for a,b in E):A&=~e
    return A
class Problem:
    def __init__(self,D):
        self.D=D;self.k,self.n,self.N,self.X,self.U,self.rules=D;self.p=len(self.X)
        self.C=Counter();self.tr=[];self.seen={};self.t=0
    def obj(self,A):
        self.C['graph']+=1
        return object_in(self.k,self.n,A)
    def fail(self,P,w):
        start=ns();self.C['oracle']+=1
        base=[(raw(self.X,a),b) for a,b in P]
        for j,(lost,E) in enumerate(self.rules):
            self.C['inspected']+=1
            if not w&lost:continue
            B=reduce_eq(base+E,self.C)
            if B is not None:
                h=back(B)
                if h not in self.seen:self.seen[h]=(observe(self.X,h),oracle(self.D,h))
                x,A=self.seen[h];assert w&~A
                self.tr.append([P,w,j,h]);self.C['fail']+=1;self.t+=ns()-start
                return h
        self.tr.append([P,w,None,None]);self.t+=ns()-start
    def table(self,collapse=False,choose=False):
        G={};rows=[]
        for h in range(1<<self.N):
            x=observe(self.X,h);A=oracle(self.D,h);self.C['materialised']+=1
            if choose:A=self.obj(A)
            if collapse:G[x]=G.get(x,self.U)&A
            else:rows.append((x,A))
        return list(G.items()) if collapse else rows
    def fit(self,rows,mode):
        if not rows:return [self.obj(self.U)]
        D=(self.k,self.n,self.p,rows)
        if mode=='cascade':r,h=cascade(D,'cost');self.C['used_'+h]+=1
        else:
            r,_,c=solve(D,'dp')
            self.C['states']+=c.get('states',0);self.C['table_graph']+=c['oracles']
        if r[0]=='no':return None
        return r[1]
    def tree(self,mode):
        if mode in ('v71','cascade','grouped','canonical'):
            rows=self.table(mode=='grouped',mode=='canonical')
            return self.fit(rows,mode)
        if mode=='direct':
            @lru_cache(None)
            def common(m,v):
                A=self.U
                for lost,E in self.rules:
                    if A&lost and reduce_eq(E+[(self.X[i],v>>i&1) for i in bits(m)],self.C) is not None:A&=~lost
                return self.obj(A)
            @lru_cache(None)
            def visit(m,v,d):
                self.C['states']+=1
                a=common(m,v)
                if a:return [a]
                if not d:return
                for i in range(self.p):
                    j=1<<i
                    if m&j:continue
                    l=visit(m|j,v,d-1)
                    if l:
                        r=visit(m|j,v|j,d-1)
                        if r:return [i,l,r]
            for d in range(self.p+1):
                a=visit(0,0,d)
                if a:return a
            return
        self.cores=[]
        for iteration in range((1<<self.N)+1):
            self.C['fits']+=1
            t=self.fit(list(self.seen.values()),mode)
            if t is None:return
            size=len(self.seen)
            for P,w in leaves(t):
                h=self.fail(P,w)
                if h is None:continue
                if mode=='first':break
                if mode=='batch':continue
                H=[y for y,(x,a) in self.seen.items() if all(parity(j&x)==b for j,b in P)]
                def common(H):
                    A=self.U
                    for y in H:A&=self.seen[y][1]
                    return self.obj(A)
                while True:
                    w=common(H)
                    if not w:
                        for y in H[:]:
                            G=[u for u in H if u!=y]
                            if not common(G):H=G
                        self.cores.append([P,H]);break
                    h=self.fail(P,w)
                    if h is None:break
                    assert h not in H
                    H.append(h)
            if len(self.seen)==size:return t
        raise AssertionError
    def pack(self):
        # Greedy packing at zero, using only concrete counterexamples.
        H=list(self.seen);out=[]
        def common(S):
            a=self.U
            for h in S:a&=self.seen[h][1]
            return self.obj(a)
        while H and not common(H):
            S=H[:]
            for h in H:
                G=[x for x in S if x!=h]
                if not common(G):S=G
            d=0
            for h in S:d|=self.seen[h][0]
            out.append([d,S])
            if not d:break
            H=[h for h in H if not d&self.seen[h][0]]
        return out
    def basis(self):
        # Each affine set is generated by one point and an offset of it per free coordinate.
        by=[]
        for lost,E in self.rules:
            B=reduce_eq(E,self.C)
            if B is None:continue
            for f in [0]+[1<<i for i in range(self.N) if i not in B]:
                h=back(B,f);by.append((h,observe(self.X,h),self.U&~lost))
        self.C['basis_points']=len(by)
        return by
    def query(self,mode):
        O=objects(self.k,self.n,self.U);self.reject=[]
        if mode=='scan':
            rows=self.table(True);V=(1<<len(rows))-1;Z=[0]*self.p
            allowed={w:0 for w in O}
            for i,(x,A) in enumerate(rows):
                for j in bits(x):Z[j]|=1<<i
                for w in O:
                    if not w&~A:allowed[w]|=1<<i
            for a in range(1<<self.p):
                self.C['plans']+=1;S=0
                for j in bits(a):S^=Z[j]
                L=next((w for w in O if not (V^S)&~allowed[w]),None)
                if L:
                    R=next((w for w in O if not S&~allowed[w]),None)
                    if R:return [a,L,R]
            return
        if mode=='brute':
            for a in range(1<<self.p):
                pair=[]
                for b in range(2):
                    w=next((w for w in O if self.fail(((a,b),),w) is None),None)
                    if not w:break
                    pair.append(w)
                if len(pair)==2:return [a,*pair]
            return
        if mode=='hull':samples=self.basis()
        else:samples=[]
        for w in O:
            if mode=='hull':
                if all(not (w&~a) for h,x,a in samples):return [0,w,w]
            else:
                if any(w&~a for h,x,a in samples):continue
                h=self.fail((),w)
                if h is None:return [0,w,w]
                samples.append((h,*self.seen[h]))
        for l,r in itertools.permutations(O,2):
            B={};i=0;self.C['pairs']+=1
            while True:
                a,proof=consistent(l,r,samples,i,B,self.C);i=len(samples)
                if proof is not None:
                    self.reject.append([l,r,proof]);break
                if mode=='hull':return [a,l,r]
                self.C['plans']+=1
                h=self.fail(((a,0),),l)
                if h is None:h=self.fail(((a,1),),r)
                if h is None:return [a,l,r]
                assert all(s[0]!=h for s in samples)
                samples.append((h,*self.seen[h]))
                if self.C['fail']>=512 and self.N>10:return 'cap'
        return None
def consistent(l,r,samples,start,B,C):
    for j in range(start,len(samples)):
        h,x,A=samples[j]
        for side,w in enumerate((l,r)):
            if not w&~A:continue
            C['requirements']+=1
            a=x;b=1-side;tag=1<<(2*j+side)
            while a:
                p=a.bit_length()-1
                if p not in B:B[p]=(a,b,tag);break
                y,z,t=B[p];a^=y;b^=z;tag^=t;C['xor']+=1
            else:
                if b:return None,[[samples[i//2][0],i%2] for i in bits(tag)]
    return back({k:v[:2] for k,v in B.items()}),None
