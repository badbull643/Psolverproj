"""Exact certificate-based schema dispatcher for integer translations.
No floating point, no general guarded-reachability claim. SymPy 1.14.
"""
from itertools import combinations
from collections import deque
from math import lcm, gcd
from heapq import heappush, heappop
from sympy import Matrix
from lattice import Lattice, verify as verify_lattice, buffered_certificate, ints


def vec(v): return tuple(map(int,v))
def add(x,y): return tuple(a+b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def scale(x,k): return tuple(a*k for a in x)
def integral(v): return vec(v*lcm(*(int(x.q) for x in v)))

class Cone:
    """Exact nearest-point certificate via independent active supports."""
    def __init__(self,A):
        self.A=A; self.supports=[]
        for k in range(1,min(A.rows,A.cols)+1):
            for S in combinations(range(A.cols),k):
                B=A[:,list(S)]; G=B.T*B
                if G.det(): self.supports.append((S,B,G.inv()*B.T))
    def query(self,d):
        d=Matrix(d); A=self.A
        if all(x<=0 for x in A.T*d):
            if not any(d): return 'inside',[0]*A.cols
            return 'outside',integral(-d)
        for S,B,P in self.supports:
            z=P*d
            if any(x<0 for x in z): continue
            r=d-B*z
            if any(x>0 for x in A.T*r): continue
            if any(r): return 'outside',integral(-r)
            c=[0]*A.cols
            for i,v in zip(S,z): c[i]=v
            return 'inside',c
        raise AssertionError('projection not found')

class Directed:
    def __init__(self,A):
        self.A=Matrix(A); self.n,self.m=self.A.shape
        self.cols=[vec(self.A[:,i]) for i in range(self.m)]
        self.L=Lattice(A); self.C=Cone(self.A)
        self.R=[]; self.P=[]; self.inverse={}; w=(0,)*self.n
        for i,a in enumerate(self.cols):
            kind,c=self.C.query(scale(a,-1))
            if kind=='inside':
                d=lcm(*(int(getattr(x,'q',1)) for x in c)); counts=[int(d*x) for x in c]; counts[i]+=d-1
                assert self.A*Matrix(counts)==-self.A[:,i] and min(counts)>=0
                self.R.append(i); self.inverse[i]=counts
            else:
                assert dot(c,a)>0 and all(dot(c,b)>=0 for b in self.cols)
                self.P.append(i); w=add(w,c)
        g=gcd(*w); self.w=tuple(x//g for x in w) if g else w
        assert all(dot(self.w,self.cols[i])==0 for i in self.R)
        assert all(dot(self.w,self.cols[i])>0 for i in self.P)
        self.LR=Lattice(self.A[:,self.R]) if self.R else None
        self.U=self.LR.U if self.LR else Matrix.eye(self.n)
        self.d=self.LR.d if self.LR else [0]*self.n
        self.keys=[self.key(a) for a in self.cols]
    def key(self,x):
        return tuple(int(y)%d if d else int(y) for y,d in zip(self.U*Matrix(x),self.d))
    def keyadd(self,x,y): return tuple((a+b)%d if d else a+b for a,b,d in zip(x,y,self.d))
    def positive_guard_grade(self):
        if hasattr(self,'guard_grade'): return self.guard_grade
        # Include positive coordinate directions so the separator is nonnegative.
        C=Cone(self.A.row_join(Matrix.eye(self.n))); w=(0,)*self.n
        for j in range(self.n):
            e=tuple(-int(i==j) for i in range(self.n)); k,c=C.query(e)
            if k=='inside': self.guard_grade=None; return None
            w=add(w,c)
        assert min(w)>0 and all(dot(w,a)>=0 for a in self.cols)
        g=gcd(*w); self.guard_grade=tuple(x//g for x in w)
        return self.guard_grade
    def query(self,s,t,guarded=False,cap=100000):
        s,t=vec(s),vec(t); delta=sub(t,s)
        if guarded and min(*s,*t)<0: raise ValueError('nonnegative endpoints required')
        c=self.L.query(s,t)
        if c['kind']!='path': return c
        kind,z=self.C.query(delta)
        if kind=='outside': return dict(kind='potential',row=list(z))
        # Nonnegative integral signed-lattice witness is already a directed witness.
        if min(c['counts'])>=0: counts=c['counts']
        else:
            K=dot(self.w,delta); goal=self.key(delta); start=self.key((0,)*self.n)
            Q=deque([start]); seen={start:(None,None,0)}
            while Q and goal not in seen:
                x=Q.popleft(); h=seen[x][2]
                for i in self.P:
                    hh=h+dot(self.w,self.cols[i]); y=self.keyadd(x,self.keys[i])
                    if hh<=K and y not in seen:
                        if cap is not None and len(seen)>=cap: return dict(kind='unknown',reason='quotient state cap')
                        seen[y]=(x,i,hh); Q.append(y)
            if goal not in seen:
                return dict(kind='hole',row=list(self.w),U=[list(map(int,self.U.row(i))) for i in range(self.n)],moduli=self.d,states=[[list(x),v[2]] for x,v in seen.items()])
            counts=[0]*self.m; x=goal
            while seen[x][0] is not None:
                x,i,_=seen[x]; counts[i]+=1
            residual=sub(delta,vec(self.A*Matrix(counts)))
            if self.LR:
                r=self.LR.query((0,)*self.n,residual); assert r['kind']=='path'
                for i,k in zip(self.R,r['counts']):
                    if k>=0: counts[i]+=k
                    else: counts=list(add(counts,scale(self.inverse[i],-k)))
            else: assert not any(residual)
        assert min(counts)>=0 and self.A*Matrix(counts)==Matrix(delta)
        if not guarded: return dict(kind='counts',counts=counts)
        if buffered_certificate(self.A,s,t,counts): return dict(kind='buffered',counts=counts)
        # Deadlock is a certificate regardless of whether a grading exists.
        if s!=t and all(min(add(s,a))<0 or not any(a) for a in self.cols): return dict(kind='deadlock')
        w=self.w
        if any(any(self.cols[i]) for i in self.R):
            w=self.positive_guard_grade()
            if w is None: return dict(kind='unknown',reason='zero-grade nonzero moves; no guarded finite bound')
        K=dot(w,delta); Q=deque([s]); seen={s:(None,None)}
        while Q and t not in seen:
            x=Q.popleft()
            for i in range(self.m):
                y=add(x,self.cols[i])
                if min(y)>=0 and dot(w,sub(y,s))<=K and y not in seen:
                    if cap is not None and len(seen)>=cap: return dict(kind='unknown',reason='guard state cap')
                    seen[y]=(x,i); Q.append(y)
        if t not in seen: return dict(kind='guard_cut',row=list(w),states=[list(x) for x in seen])
        path=[]; x=t
        while seen[x][0] is not None: x,i=seen[x]; path.append(i)
        return dict(kind='explicit',moves=path[::-1])


def verify(A,s,t,c,guarded=False):
    """Direct checks, no cone or Smith computation for negative certificates."""
    A=Matrix(A); n,m=A.shape; cols=[vec(A[:,i]) for i in range(m)]; s,t=vec(s),vec(t); delta=sub(t,s); k=c['kind']
    if guarded and min(*s,*t)<0: return False
    if k in ('integer','modular'): return verify_lattice(A,s,t,c)
    if k=='potential': return len(c['row'])==n and all(type(x) is int for x in c['row']) and all(dot(c['row'],a)>=0 for a in cols) and dot(c['row'],delta)<0
    if k in ('counts','buffered'):
        z=c['counts']; return (not guarded or k=='buffered') and len(z)==m and all(type(x) is int and x>=0 for x in z) and A*Matrix(z)==Matrix(delta) and (k!='buffered' or buffered_certificate(A,s,t,z))
    if k=='deadlock': return guarded and s!=t and all(min(add(s,a))<0 or not any(a) for a in cols)
    if k=='explicit':
        x=s
        for i in c['moves']:
            if type(i) is not int or not 0<=i<m: return False
            x=add(x,cols[i]);
            if guarded and min(x)<0: return False
        return x==t
    if k not in ('hole','guard_cut'): return False
    w=c['row'];
    if len(w)!=n or not all(type(x) is int for x in w): return False
    grades=[dot(w,a) for a in cols]; K=dot(w,delta)
    if K<0 or min(grades)<0: return False
    if k=='guard_cut':
        if not guarded: return False
        S={tuple(x) for x in c['states']}
        if s not in S or t in S or any(len(x)!=n or min(x)<0 or not all(type(y) is int for y in x) or dot(w,sub(x,s))>K for x in S): return False
        return all(y in S for x in S for a in cols if min(y:=add(x,a))>=0 and dot(w,sub(y,s))<=K)
    U=Matrix(c['U']); ds=c['moduli']
    if U.shape!=(n,n) or any(not x.is_Integer for x in U) or len(ds)!=n or not all(type(d) is int and d>=0 for d in ds): return False
    def key(x): return tuple(int(y)%d if d else int(y) for y,d in zip(U*Matrix(x),ds))
    def ka(x,y): return tuple((a+b)%d if d else a+b for a,b,d in zip(x,y,ds))
    ks=[key(a) for a in cols]; zero=(0,)*n; goal=key(delta)
    # Track grade alongside key: avoids having to trust that the key determines grade.
    S={(tuple(x),h) for x,h in c['states']}
    if (zero,0) not in S or (goal,K) in S: return False
    if any(len(x)!=n or not all(type(v) is int for v in x) or type(h) is not int or not 0<=h<=K or any(d and not 0<=v<d for v,d in zip(x,ds)) for x,h in S): return False
    return all((ka(x,a),h+g) in S for x,h in S for a,g in zip(ks,grades) if h+g<=K)

class ResidueLibrary:
    """Apéry-style shortest distances: reusable exact 1D directed monoid."""
    def __init__(self,moves):
        if not moves or min(moves)<=0: raise ValueError('positive moves only')
        self.moves=moves; self.a=min(moves); self.dist=[None]*self.a; self.dist[0]=0; self.pred=[None]*self.a; H=[(0,0)]
        while H:
            d,r=heappop(H)
            if d!=self.dist[r]: continue
            for i,v in enumerate(moves):
                x=(r+v)%self.a; dd=d+v
                if self.dist[x] is None or dd<self.dist[x]: self.dist[x]=dd; self.pred[x]=(r,i); heappush(H,(dd,x))
    def query(self,delta):
        if delta<0: return dict(kind='potential',row=[1])
        r=delta%self.a; d=self.dist[r]
        if d is None or d>delta: return dict(kind='residue_cut',dist=self.dist)
        c=[0]*len(self.moves)
        while r: r,i=self.pred[r]; c[i]+=1
        c[self.moves.index(self.a)]+=(delta-d)//self.a
        return dict(kind='counts',counts=c)

def verify_residue(moves,delta,c):
    if c['kind']!='residue_cut': return verify([moves],[0],[delta],c)
    a=min(moves); D=c['dist']
    if min(moves)<=0 or len(D)!=a or D[0]!=0 or any(x is not None and (type(x) is not int or x<0) for x in D): return False
    for r,d in enumerate(D):
        if d is not None:
            for v in moves:
                e=D[(r+v)%a]
                if e is None or e>d+v: return False
    return D[delta%a] is None or D[delta%a]>delta
