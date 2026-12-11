import itertools as it, json, time, math
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
ROOT=Path(__file__).resolve().parent

def exponents(n,d):
    return sorted((e for e in it.product(range(d+1),repeat=n) if sum(e)<=d),key=lambda e:(sum(e),e))
def val(e,x): return math.prod(a**b for a,b in zip(x,e))
class Rows:
    def __init__(self,n): self.n=n; self.p={}; self.count=0; self.bad=False
    def add(self,row,rhs):
        self.count+=1; r=list(map(F,row))+[F(rhs)]
        for j,a in sorted(self.p.items()):
            if r[j]:
                c=r[j]; r=[x-c*y for x,y in zip(r,a)]
        j=next((i for i in range(self.n) if r[i]),None)
        if j is None:
            self.bad=bool(r[-1]); return False
        q=r[j]; self.p[j]=[x/q for x in r]; return True
    def solution(self):
        if self.bad:return None
        a=[F(0)]*self.n
        for j,r in sorted(self.p.items(),reverse=True): a[j]=r[-1]-sum(r[k]*a[k] for k in range(j+1,self.n) if r[k] and a[k])
        return a

def sfrac(v): return F(int(v.p),int(v.q)) if hasattr(v,'p') else F(v)
def eval_poly(poly,pt): return sum(sfrac(c)*val(e,pt) for e,c in poly.terms())
class Chart:
    def __init__(self,exprs,params,label):
        self.params=params; self.maps=[sp.Poly(sp.sympify(x),*params,domain=sp.QQ) for x in exprs]; self.label=label
        self.cache={}; self.one=sp.Poly(1,*params,domain=sp.QQ)
    def pull(self,e):
        if e not in self.cache:
            p=self.one
            for k,f in zip(e,self.maps):
                if k:p*=f**k
            self.cache[e]=p
        return self.cache[e]
    def point(self,pt): return [eval_poly(p,pt) for p in self.maps]
    def verify(self,ex,coeff):
        p=self.one*(-self.label)
        for e,c in zip(ex,coeff):
            if c:p+=self.pull(e)*sp.Rational(c.numerator,c.denominator)
        return p

def nonzero_point(poly):
    assert not poly.is_zero
    terms={e:sfrac(c) for e,c in poly.terms() if c}; pt=[]; probes=0
    while next(iter(terms)):
        for x in range(max(e[0] for e in terms)+1):
            probes+=1; b=defaultdict(F)
            for e,c in terms.items(): b[e[1:]]+=c*x**e[0]
            b={e:c for e,c in b.items() if c}
            if b: terms=b; pt.append(x); break
        else: raise AssertionError('nonzero polynomial vanished on too many points')
    assert eval_poly(poly,pt)!=0
    return pt,probes

def solve_poly(case,method):
    start=time.perf_counter_ns(); params=tuple(sp.Symbol(x) for x in case['params']); charts=[Chart(c,params,l) for l,key in [(0,'source'),(1,'bad')] for c in case[key]]
    attempts=[]; total_checks=0; total_probes=0
    for d in range(1,case['max_degree']+1):
        ex=exponents(case['dim'],d); rows=Rows(len(ex)); cert=[]; checks=probes=0; capped=False
        assert len(ex)<=126
        if method=='direct':
            for j,c in enumerate(charts):
                rr={}
                for i,e in enumerate(ex):
                    for k,v in c.pull(e).terms():
                        if v:rr.setdefault(k,[F(0)]*len(ex))[i]=sfrac(v)
                zero=(0,)*len(params); rr.setdefault(zero,[F(0)]*len(ex))
                for k,r in sorted(rr.items()):
                    rhs=c.label if k==zero else 0
                    rows.add(r,rhs); cert.append([j,list(k)])
                    if rows.bad:break
                if rows.bad:break
            coeff=rows.solution()
        else:
            while True:
                coeff=rows.solution()
                if coeff is None:break
                for j,c in enumerate(charts):
                    checks+=1; p=c.verify(ex,coeff)
                    if not p.is_zero:
                        pt,q=nonzero_point(p); probes+=q; x=c.point(pt); r=[val(e,x) for e in ex]
                        assert sum(a*b for a,b in zip(r,coeff))!=c.label
                        if rows.count>=200:capped=True;break
                        old=len(rows.p); rows.add(r,c.label); cert.append([j,pt]); assert rows.bad or len(rows.p)>old
                        break
                else:break
                if capped:break
            if capped: coeff=None
        if coeff is not None:
            for c in charts:
                checks+=1; assert c.verify(ex,coeff).is_zero
        attempts.append(dict(degree=d,features=len(ex),rank=len(rows.p),rows=rows.count,certificate=cert,checks=checks,probes=probes,status='cap' if capped else 'inconsistent' if rows.bad else 'proved',coeff=None if coeff is None else list(map(str,coeff))))
        total_checks+=checks; total_probes+=probes
        if coeff is not None or capped:break
    return dict(method=method,name=case['name'],status=attempts[-1]['status'],degree=attempts[-1]['degree'],attempts=attempts,pullbacks=sum(len(c.cache) for c in charts),checks=total_checks,probes=total_probes,ms=(time.perf_counter_ns()-start)/1e6)

def dot(x,y):return sum(a*b for a,b in zip(x,y))
def modsearch(c):
    start=time.perf_counter_ns(); delta=[b-a for a,b in zip(c['a'],c['b'])]; cols=c['H']+c['K']; checks=0; cert=None
    for m in range(2,13):
        for u in it.product(range(m),repeat=len(delta)):
            checks+=1
            if all(dot(u,h)%m==0 for h in cols) and dot(u,delta)%m:
                cert=dict(m=m,u=list(u));break
        if cert:break
    return dict(name=c['name'],method='bounded_mod',status='disjoint' if cert else 'unknown',certificate=cert,checks=checks,ms=(time.perf_counter_ns()-start)/1e6)
def hnfsolve(c):
    start=time.perf_counter_ns(); n=len(c['a']); delta=sp.Matrix([b-a for a,b in zip(c['a'],c['b'])]); cols=c['H']+c['K']; G=sp.Matrix(n,len(cols),lambda i,j:cols[j][i]); H=hermite_normal_form(G); cert=None
    try:
        sol,_=H.gauss_jordan_solve(delta); inside=True
    except ValueError:inside=False;sol=None
    if not inside:
        v=next(v for v in H.T.nullspace() if (v.T*delta)[0]!=0); den=math.lcm(*(int(x.q) for x in v)); u=[int(x*den) for x in v]; m=abs(dot(u,list(delta)))+1; cert=dict(m=int(m),u=u)
    elif any(x.q!=1 for x in sol):
        i=next(i for i,x in enumerate(sol) if x.q!=1); e=sp.zeros(H.cols,1); e[i]=1
        v,pars=H.T.gauss_jordan_solve(e); v=v.subs({p:0 for p in pars}); m=math.lcm(*(int(x.q) for x in v)); u=[int(x*m) for x in v]; cert=dict(m=m,u=u)
    else: cert=dict(basis=[list(map(int,H[:,j])) for j in range(H.cols)],coordinates=list(map(int,sol)))
    status='disjoint' if 'm' in cert else 'overlap'
    if status=='disjoint':assert all(dot(cert['u'],h)%cert['m']==0 for h in cols) and dot(cert['u'],list(delta))%cert['m']
    return dict(name=c['name'],method='hnf',status=status,certificate=cert,ms=(time.perf_counter_ns()-start)/1e6)

def main():
    p=json.loads((ROOT/'protocol.json').read_text()); results=[]; lattice=[]
    for rep in range(p['repetitions']):
        for c in p['cases']:
            for method in (['direct','guided'] if rep%2==0 else ['guided','direct']):
                r=solve_poly(c,method); r['rep']=rep; results.append(r); print(rep,c['name'],method,r['status'],r['degree'],round(r['ms'],2),flush=True)
        for c in p['lattice_cases']:
            for fn in ([modsearch,hnfsolve] if rep%2==0 else [hnfsolve,modsearch]):
                r=fn(c);r['rep']=rep;lattice.append(r);print(rep,c['name'],r['method'],r['status'],flush=True)
    (ROOT/'results.json').write_text(json.dumps(dict(poly=results,lattice=lattice),indent=2)+'\n')
if __name__=='__main__':main()
