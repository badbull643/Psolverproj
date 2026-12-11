import json,itertools as it,time,sys,platform,statistics,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np, scipy, sympy as s
from scipy.optimize import linprog
P=json.loads(Path('protocol.json').read_text()); V=s.symbols('x y z w'); U=s.symbols('u0:4')
def expr(case):
    vs=V[:case['n']]
    return vs,s.Add(*(s.Rational(c)*s.prod(x**k for x,k in zip(vs,m)) for m,c in case['terms']))
def amgm(case):
    n=case['n']; terms=[(tuple(m),F(c)) for m,c in case['terms']]; pos=[(m,c) for m,c in terms if c>0]; neg=[(m,-c) for m,c in terms if c<0]; a,b=len(pos),len(neg)
    if not neg: return dict(status='proved',alloc=[],leftovers=[str(c) for _,c in pos],variables=0,rows=0,lp_ms=0,rank=0,strict=bool(pos))
    if not pos:return dict(status='not-certified',reason='no-positive-mass',variables=0,rows=0,lp_ms=0)
    eq=np.zeros((b*(n+1),a*b)); rhs=np.zeros(b*(n+1)); ub=np.zeros((a,a*b))
    for j,(beta,d) in enumerate(neg):
        rhs[j*(n+1)]=float(d)
        for i,(alpha,c) in enumerate(pos):
            k=j*a+i; eq[j*(n+1),k]=1; eq[j*(n+1)+1:(j+1)*(n+1),k]=np.array(alpha)-np.array(beta);ub[i,k]=1
    t=time.perf_counter_ns(); sol=linprog(np.zeros(a*b),A_ub=ub,b_ub=[float(c) for _,c in pos],A_eq=eq,b_eq=rhs,bounds=(0,None),method='highs'); lp_ms=(time.perf_counter_ns()-t)/1e6
    r=dict(variables=a*b,rows=b*(n+1)+a,lp_ms=lp_ms,lp_status=int(sol.status),lp_iterations=int(sol.nit))
    if not sol.success:return dict(r,status='not-certified',reason='numerical-LP-no-solution')
    A=[[F(float(sol.x[j*a+i])).limit_denominator(P['denominator_cap']) for i in range(a)] for j in range(b)]
    left=[c-sum(row[i] for row in A) for i,(_,c) in enumerate(pos)]
    if any(v<0 for row in A for v in row) or any(v<0 for v in left) or any(sum(A[j])!=d or any(sum(A[j][i]*(alpha[k]-beta[k]) for i,(alpha,c) in enumerate(pos))!=0 for k in range(n)) for j,(beta,d) in enumerate(neg)):
        return dict(r,status='not-certified',reason='rational-reconstruction-failed')
    rows=[tuple(aa-bb for aa,bb in zip(alpha,beta)) for j,(beta,d) in enumerate(neg) for i,(alpha,c) in enumerate(pos) if A[j][i]>0]
    M=s.Matrix(rows) if rows else s.zeros(0,n)
    return dict(r,status='proved',alloc=[[str(v) for v in row] for row in A],leftovers=[str(v) for v in left],strict=any(left),rank=int(M.rank()),equality_rows=[list(row) for row in rows],positive_allocations=sum(v>0 for row in A for v in row))
def factor_sign(f,vs):
    c,fs=s.factor_list(f,*vs); sg=s.sign(c)
    for g,e in fs:
        if e%2==0: continue
        coeff=s.Poly(g,*vs).coeffs()
        if all(v>=0 for v in coeff):pass
        elif all(v<=0 for v in coeff):sg=-sg
        else:return None
    return bool(sg>=0)
def direct(case):
    vs,f=expr(case); n=len(vs); us=U[:n]; attempts=0; factor_calls=1; expansions=0
    if factor_sign(f,vs):return dict(status='proved',native=True,chambers=[],factor_calls=factor_calls,expansions=expansions,attempts=1)
    # Only a checked full permutation cover is accepted. No symmetry assumption needed.
    chambers=[]
    for perm in it.permutations(range(n)):
        g=s.Poly(f.subs({vs[j]:sum(us[:i+1]) for i,j in enumerate(perm)},simultaneous=True),*us).as_expr(); expansions+=1
        found=None
        for k in P['multiplier_degrees']:
            attempts+=1
            h=s.Poly(g*sum(us)**k,*us);expansions+=1
            if all(c>=0 for c in h.coeffs()):found=dict(perm=list(perm),kind='coefficients',degree=k);break
        if found is None:
            factor_calls+=1
            if factor_sign(g,us):found=dict(perm=list(perm),kind='factor',degree=0)
        if found is None:return dict(status='not-certified',native=False,chambers=chambers,failed_perm=list(perm),factor_calls=factor_calls,expansions=expansions,attempts=attempts)
        chambers.append(found)
    return dict(status='proved',native=False,chambers=chambers,factor_calls=factor_calls,expansions=expansions,attempts=attempts)
if __name__=='__main__':
    out=[]; funcs={'balanced-AMGM':amgm,'direct-factor-order':direct}
    for rep in range(P['repetitions']):
        for case in P['cases']:
            for name in P['methods'][::(-1 if rep%2 else 1)]:
                start=time.perf_counter_ns(); result=funcs[name](case); elapsed=(time.perf_counter_ns()-start)/1e6
                out.append(dict(rep=rep,case=case['name'],method=name,ms=elapsed,**result))
                print(rep,case['name'],name,result['status'],round(elapsed,2),flush=True)
    Path('results.json').write_text(json.dumps(out,indent=2)+'\n');Path('environment.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,sympy=s.__version__),indent=2)+'\n')
