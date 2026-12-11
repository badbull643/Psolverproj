# Independent checks of serialized certificates; no call to discovery methods.
import json,itertools as it,time
from fractions import Fraction as F
from pathlib import Path
import sympy as s
P=json.loads(Path('protocol.json').read_text());R=json.loads(Path('results.json').read_text()); C={c['name']:c for c in P['cases']};V=s.symbols('x y z w');U=s.symbols('u0:4')
def pol(c):
    vs=V[:c['n']];return vs,s.Add(*(s.Rational(a)*s.prod(v**k for v,k in zip(vs,m)) for m,a in c['terms']))
def sign_check(g,vs):
    unit,factors=s.factor_list(g,*vs);product=s.Integer(unit)
    for f,k in factors:product*=f**k
    assert s.Poly(product-g,*vs).is_zero
    sign=s.sign(unit)
    for f,k in factors:
        if k%2:
            cf=s.Poly(f,*vs).coeffs();assert all(c>=0 for c in cf) or all(c<=0 for c in cf)
            if all(c<=0 for c in cf):sign=-sign
    assert sign>=0
def evaluate(c,values):return sum(F(a)*sprod(v**k for v,k in zip(values,m)) for m,a in c['terms'])
def sprod(vs):
    a=F(1)
    for v in vs:a*=v
    return a
def verify_amgm(c,r):
    pos=[(tuple(m),F(a)) for m,a in c['terms'] if F(a)>0];neg=[(tuple(m),-F(a)) for m,a in c['terms'] if F(a)<0];n=c['n']
    alloc=[[F(v) for v in row] for row in r['alloc']];left=[F(v) for v in r['leftovers']];assert len(alloc)==len(neg) and len(left)==len(pos)
    rebuilt={};rows=[]
    for (beta,d),row in zip(neg,alloc):
        assert len(row)==len(pos) and all(v>=0 for v in row) and sum(row)==d
        for j in range(n):assert sum(v*alpha[j] for (alpha,_),v in zip(pos,row))==d*beta[j]
        rebuilt[beta]=rebuilt.get(beta,F(0))-d
        for (alpha,_),a in zip(pos,row):
            rebuilt[alpha]=rebuilt.get(alpha,F(0))+a
            if a:rows.append([alpha[i]-beta[i] for i in range(n)])
    for (alpha,a),v in zip(pos,left):
        assert v>=0;rebuilt[alpha]=rebuilt.get(alpha,F(0))+v
    assert rebuilt=={tuple(m):F(a) for m,a in c['terms']};assert bool(any(left))==r['strict']
    D=s.Matrix(rows) if rows else s.zeros(0,n);assert D.rank()==r['rank']
    if not any(left):
        H=sum((s.Rational(a)*s.Matrix(m)*s.Matrix(m).T for m,a in c['terms']),s.zeros(n));assert H.rank()==D.rank();assert H.col_join(D).rank()==D.rank()
    return D
start=time.perf_counter_ns();certs=0;checks=0;pair_checks=0;info={};eq_checks=0;sample_checks=0
for r in R:
    c=C[r['case']]
    if r['status']!='proved':continue
    certs+=1;assert c['known_nonnegative'];vs,f=pol(c);n=len(vs);us=U[:n]
    if r['method']=='balanced-AMGM':
        D=verify_amgm(c,r);checks+=1
        # All integral logarithms of small magnitude, exactly evaluate at powers of 2.
        for z in it.product(range(-1,2),repeat=n):
            values=[F(2)**t for t in z];val=evaluate(c,values);assert val>=0
            zero=not r['strict'] and all(v==0 for v in D*s.Matrix(z));assert (val==0)==zero;eq_checks+=1
        if r['rep']==0:
            # Query which pairwise disequalities suffice for strictness.
            pairs=[]
            for i,j in it.combinations(range(n),2):
                v=s.zeros(1,n);v[0,i]=1;v[0,j]=-1
                strict=r['strict'] or D.col_join(v).rank()==D.rank(); witness=None
                if not strict:
                    u=next(u for u in D.nullspace() if (v*u)[0]!=0);l=s.ilcm(*[q.q for q in u]) if n>1 else u[0].q;witness=[int(q*l) for q in u];p=[F(2)**a for a in witness];assert p[i]!=p[j] and evaluate(c,p)==0
                pairs.append(dict(pair=[i,j],disequality_implies_strict=strict,log2_counterexample=witness));pair_checks+=1
            info[c['name']]=dict(rank=r['rank'],strict=r['strict'],pairs=pairs)
    else:
        if r['native']:sign_check(f,vs);checks+=1
        else:
            assert {tuple(a['perm']) for a in r['chambers']}==set(it.permutations(range(n)))
            for a in r['chambers']:
                g=s.Poly(f.subs({vs[j]:sum(us[:i+1]) for i,j in enumerate(a['perm'])},simultaneous=True),*us).as_expr()
                if a['kind']=='factor':sign_check(g,us)
                else:assert a['degree'] in P['multiplier_degrees'] and all(v>=0 for v in s.Poly(g*sum(us)**a['degree'],*us).coeffs())
                checks+=1
# Independent rational witness grid for every case, no assumption that absence proves positivity.
witnesses={}
for c in P['cases']:
    for vals in it.product(map(F,P['witness_grid']),repeat=c['n']):
        val=evaluate(c,vals);sample_checks+=1
        if val<0:
            witnesses[c['name']]=dict(point=list(map(str,vals)),value=str(val));break
    assert (c['name'] in witnesses)==(not c['known_nonnegative'])
# Analytic impossibility checks for the restricted certificate language.
flat=C['fourth-flat'];H=sum((s.Rational(a)*s.Matrix(m)*s.Matrix(m).T for m,a in flat['terms']),s.zeros(2));assert H==s.zeros(2) and pol(flat)[1]!=0
for name in ['scaled-square','two-zero-ratios']:
    assert evaluate(C[name],[F(2),F(1)])==0
assert evaluate(C['scaled-square'],[F(1),F(1)])>0
assert evaluate(C['two-zero-ratios'],[F(1),F(1)])==0 and evaluate(C['two-zero-ratios'],[F(4),F(1)])>0
out=dict(certificates=certs,identity_or_chamber_checks=checks,positive_equality_grid_checks=eq_checks,strictness_pair_queries=pair_checks,strictness=info,witness_grid_evaluations=sample_checks,false_witnesses=witnesses,elapsed_ms=(time.perf_counter_ns()-start)/1e6)
Path('audit_results.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='strictness'})
