import itertools as it, json,time,statistics
from pathlib import Path
from fractions import Fraction as F
import sympy as s
from experiment import expr, factor_sign, P, U
PP=json.loads(Path('portfolio_protocol.json').read_text())
def psd(M):
    # exact Schur complements, zero diagonals must have zero rows
    M=M.copy()
    while M.rows:
        a=M[0,0];v=M[1:,0];B=M[1:,1:]
        if a<0 or (a==0 and any(v)):return False
        M=B if a==0 else B-v*v.T/a
    return True
def portfolio(c):
    vs,f=expr(c);n=len(vs);us=U[:n];d={tuple(m):F(a) for m,a in c['terms']};pos=[(m,a) for m,a in d.items() if a>0];neg=[(m,-a) for m,a in d.items() if a<0]
    r=dict(factor_calls=1,gram_size=0,chambers_tested=0,coefficient_tests=0)
    if factor_sign(f,vs):return dict(r,status='proved',route='native-factor')
    if len(neg)==1:
        beta,b=neg[0];mass=sum(a for _,a in pos)
        if mass>=b and all(sum(a*m[k] for m,a in pos)==mass*beta[k] for k in range(n)):
            return dict(r,status='proved',route='single-AMGM')
    if pos and len(pos)<=PP['gram_cap'] and all(all(k%2==0 for k in m) for m,_ in pos):
        basis=[tuple(k//2 for k in m) for m,_ in pos];M=s.diag(*[s.Rational(a.numerator,a.denominator) for _,a in pos]);r['gram_size']=len(basis)
        for beta,b in neg:
            pair=next(((i,j) for i,j in it.combinations(range(len(basis)),2) if tuple(a+b for a,b in zip(basis[i],basis[j]))==beta),None)
            if pair is None:break
            i,j=pair;M[i,j]=M[j,i]=-s.Rational(b.numerator,b.denominator)/2
        else:
            if psd(M):return dict(r,status='proved',route='gram',basis=[list(b) for b in basis],matrix=[[str(v) for v in row] for row in M.tolist()])
    # group symmetries by exact coefficient map under permutation
    perms=list(it.permutations(range(n))); sym=[p for p in perms if {tuple(m[i] for i in p):a for m,a in d.items()}==d];r['symmetries']=len(sym); covered=set();ch=[]
    for p in perms:
        if p in covered:continue
        r['chambers_tested']+=1;g=s.Poly(f.subs({vs[j]:sum(us[:i+1]) for i,j in enumerate(p)},simultaneous=True),*us).as_expr();found=None
        for k in PP['multiplier_degrees']:
            r['coefficient_tests']+=1
            if all(a>=0 for a in s.Poly(g*sum(us)**k,*us).coeffs()):found=dict(perm=list(p),kind='coefficients',degree=k);break
        if found is None:
            r['factor_calls']+=1
            if factor_sign(g,us):found=dict(perm=list(p),kind='factor',degree=0)
        if found is None:return dict(r,status='not-certified',failed_perm=list(p))
        ch.append(found);covered.update(tuple(q[i] for i in p) for q in sym)
    assert covered==set(perms)
    return dict(r,status='proved',route='symmetry-order',chambers=ch,symmetry=[list(p) for p in sym])
if __name__=='__main__':
    out=[]
    for rep in range(PP['repetitions']):
        for c in P['cases']:
            t=time.perf_counter_ns();r=portfolio(c);out.append(dict(rep=rep,case=c['name'],ms=(time.perf_counter_ns()-t)/1e6,**r))
    Path('portfolio_results.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['case'],r['status'],r.get('route')) for r in out if r['rep']==0]);print('median total ms',sum(statistics.median(r['ms'] for r in out if r['case']==c['name']) for c in P['cases']))
