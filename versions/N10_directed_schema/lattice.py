"""Certified lattice reachability and buffered path lifting. Python 3 + SymPy 1.14."""
from fractions import Fraction
from heapq import heappush, heappop
from sympy import Matrix, ZZ, factorint
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp

def ints(v): return [int(x) for x in v]

class Lattice:
    def __init__(self,A):
        self.A=Matrix(A); self.n,self.m=self.A.shape
        if not self.n or not self.m: raise ValueError('nonempty matrix required')
        D,U,V=smith_normal_decomp(DomainMatrix.from_Matrix(self.A).convert_to(ZZ))
        self.D,self.U,self.V=(x.to_Matrix() for x in (D,U,V))
        assert self.U*self.A*self.V==self.D
        assert abs(self.U.det())==abs(self.V.det())==1
        self.d=[abs(int(self.D[i,i])) if i<self.m else 0 for i in range(self.n)]
        self.signed=[int(self.D[i,i]) if i<self.m else 0 for i in range(self.n)]
    def query(self,s,t):
        b=self.U*(Matrix(t)-Matrix(s))
        for i,d in enumerate(self.d):
            if not d and b[i]:
                return dict(kind='integer',row=ints(self.U.row(i)))
        candidates=[]
        for i,d in enumerate(self.d):
            if d and b[i]%d:
                for p,e in factorint(d).items():
                    p=int(p); v=abs(int(b[i])); power=1
                    while v%p==0: v//=p; power*=p
                    if power<p**int(e): candidates.append((power*p,i))
        if candidates:
            modulus,i=min(candidates)
            return dict(kind='modular',row=ints(self.U.row(i)),modulus=modulus)
        z=Matrix.zeros(self.m,1)
        for i,d in enumerate(self.signed):
            if d: z[i]=b[i]//d
        return dict(kind='path',counts=ints(self.V*z))

def verify(A,s,t,c):
    A=Matrix(A); delta=Matrix(t)-Matrix(s)
    if c['kind']=='path':
        vals=c['counts']
        return len(vals)==A.cols and all(type(v) is int for v in vals) and A*Matrix(vals)==delta
    if c['kind'] not in ('integer','modular'): return False
    vals=c['row']
    if len(vals)!=A.rows or not all(type(v) is int for v in vals): return False
    row=Matrix([vals]); values=list(row*A); diff=(row*delta)[0]
    if c['kind']=='integer': return all(v==0 for v in values) and diff!=0
    if c['kind']=='modular':
        q=c['modulus']; return type(q) is int and q>=2 and all(v%q==0 for v in values) and diff%q!=0
    return False

def oriented(A,counts):
    A=Matrix(A)
    return [(i, 1 if c>0 else -1, abs(int(c)),ints(A[:,i]*(1 if c>0 else -1))) for i,c in enumerate(counts) if c]

def buffer(A,counts):
    A=Matrix(A); active=oriented(A,counts)
    # Integer states: x >= min(s,t) - R/2, so floor(R/2) suffices.
    return [sum(abs(v[j]) for _,_,_,v in active)//2 for j in range(A.rows)]

def buffered_certificate(A,s,t,counts):
    return verify(A,s,t,dict(kind='path',counts=counts)) and all(min(x,y)>=b for x,y,b in zip(s,t,buffer(A,counts)))

def schedule(A,counts):
    """Stream midpoint events; heap size at most number of active move types."""
    active=oriented(A,counts); heap=[]
    for a,(_,_,c,_) in enumerate(active): heappush(heap,(Fraction(1,2*c),a,1))
    while heap:
        tau,a,j=heappop(heap); i,sign,c,v=active[a]
        yield i,sign,v,tau
        if j<c: heappush(heap,(Fraction(2*j+1,2*c),a,j+1))

class ExtendedLattice:
    """Reuse an old quotient presentation after adding reversible translations."""
    def __init__(self,old,B):
        self.old=old; self.B=Matrix(B); self.r=sum(bool(d) for d in old.d)
        self.combined=Lattice(old.D[:,:self.r].row_join(old.U*self.B))
    def query(self,s,t):
        old=self.old
        c=self.combined.query(ints(old.U*Matrix(s)),ints(old.U*Matrix(t)))
        if c['kind']=='path':
            z=c['counts'][:self.r]+[0]*(old.m-self.r)
            return dict(kind='path',counts=ints(old.V*Matrix(z))+c['counts'][self.r:])
        out=dict(c); out['row']=ints(Matrix([c['row']])*old.U);return out
