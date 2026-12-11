import json,itertools as it,time,statistics
from fractions import Fraction as F
from pathlib import Path
import sympy as s
P=json.loads(Path('protocol.json').read_text());C={c['name']:c for c in P['cases']};R=json.loads(Path('results.json').read_text());D=json.loads(Path('dual_results.json').read_text());B=json.loads(Path('portfolio_results.json').read_text());V=s.symbols('x y z w');U=s.symbols('u0:4')
start=time.perf_counter_ns();dual=0;primal=0;chambers=0;pieces=0;seen=set()
for r in D:
    c=C[r['case']];assert (r['status']=='obstruction')!=(next(x for x in R if x['rep']==r['rep'] and x['case']==r['case'] and x['method']=='balanced-AMGM')['status']=='proved')
    if r['status']!='obstruction':continue
    planes=[[F(v) for v in p] for p in r['pieces']];assert all(len(p)==c['n']+1 for p in planes);pieces+=len(planes)
    # Max of affine functions and zero is nonnegative convex everywhere.
    vals=[max([F(0)]+[a[0]+sum(v*t for v,t in zip(a[1:],m)) for a in planes]) for m,_ in c['terms']]
    gap=sum(F(a)*v for (_,a),v in zip(c['terms'],vals));assert gap==F(r['gap'])<0;dual+=1
for r in B:
    if r['status']!='proved':continue
    c=C[r['case']];assert c['known_nonnegative'];n=c['n'];vs=V[:n];us=U[:n];p={tuple(m):s.Rational(a) for m,a in c['terms']};f=sum(a*s.prod(v**k for v,k in zip(vs,m)) for m,a in p.items())
    def signcheck(g,vs):
        u,fs=s.factor_list(g,*vs);assert s.Poly(u*s.prod(h**k for h,k in fs)-g,*vs).is_zero;sg=s.sign(u)
        for h,k in fs:
            if k%2:
                a=s.Poly(h,*vs).coeffs();assert all(v>=0 for v in a) or all(v<=0 for v in a);sg*=(-1 if all(v<=0 for v in a) else 1)
        assert sg>=0
    if r['route']=='native-factor':signcheck(f,vs)
    elif r['route']=='single-AMGM':
        pos=[(m,a) for m,a in p.items() if a>0];neg=[(m,-a) for m,a in p.items() if a<0];assert len(neg)==1;beta,b=neg[0];mass=sum(a for _,a in pos);assert mass>=b and all(sum(a*m[k] for m,a in pos)==mass*beta[k] for k in range(n))
    elif r['route']=='gram':
        M=s.Matrix([[s.Rational(v) for v in row] for row in r['matrix']]);v=s.Matrix([s.prod(x**k for x,k in zip(vs,m)) for m in r['basis']]);assert M==M.T and s.Poly((v.T*M*v)[0]-f,*vs).is_zero
        # Independent PSD check: all principal minors (small matrices).
        assert M.rows<=8
        for k in range(1,M.rows+1):
            for I in it.combinations(range(M.rows),k):assert M.extract(I,I).det()>=0
    elif r['route']=='symmetry-order':
        cover=set();syms=[tuple(q) for q in r['symmetry']]
        for q in syms:assert {tuple(m[i] for i in q):a for m,a in p.items()}==p
        for a in r['chambers']:
            q=a['perm'];g=s.Poly(f.subs({vs[j]:sum(us[:i+1]) for i,j in enumerate(q)},simultaneous=True),*us).as_expr()
            if a['kind']=='factor':signcheck(g,us)
            else:assert all(v>=0 for v in s.Poly(g*sum(us)**a['degree'],*us).coeffs())
            cover.update(tuple(t[i] for i in q) for t in syms);chambers+=1
        assert cover==set(it.permutations(range(n)))
    else:raise AssertionError(r)
    primal+=1
out=dict(dual_certificates=dual,dual_pieces=pieces,portfolio_certificates=primal,portfolio_chambers=chambers,elapsed_ms=(time.perf_counter_ns()-start)/1e6);print(out);Path('extension_audit.json').write_text(json.dumps(out,indent=2)+'\n')
