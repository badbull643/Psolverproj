import itertools as it, json, math, time
from collections import Counter
from pathlib import Path
import sympy as s
R=Path(__file__).resolve().parent
P=json.loads((R/'protocol.json').read_text()); D=json.loads((R/'results.json').read_text()); W=json.loads((R/'weak_results.json').read_text())
cases={x['name']:x for x in P['cases']}; latt={x['name']:x for x in P['lattice_cases']}; counts=Counter(); start=time.perf_counter_ns()

def basis(n,d):
    # Independent construction by combinations of coordinate indices, then canonical sorting for certificate format.
    out=[]
    for k in range(d+1):
        for comb in it.combinations_with_replacement(range(n),k):out.append(tuple(comb.count(i) for i in range(n)))
    return sorted(out,key=lambda e:(sum(e),e))
def monom(e,vals):return s.prod(v**i for v,i in zip(vals,e))
def prep(case,d):
    t=s.symbols(' '.join(case['params'])); x=s.symbols('x:'+str(case['dim'])); e=basis(len(x),d); fs=[monom(v,x) for v in e]
    charts=[(l,[s.sympify(a) for a in ch]) for l,k in [(0,'source'),(1,'bad')] for ch in case[k]]
    return t,x,e,fs,charts

def pulls(t,e,ch):return [s.Poly(s.expand(monom(k,ch)),*t,domain=s.QQ).as_dict() for k in e]
def matrix(t,e,charts):
    rows=[]; rhs=[]; dictionaries=[]
    for label,ch in charts:
        pol=pulls(t,e,ch); keys=set().union(*(set(p) for p in pol))|{(0,)*len(t)}; dictionaries.append(pol)
        for k in sorted(keys): rows.append([p.get(k,0) for p in pol]); rhs.append(label if not any(k) else 0)
    return s.Matrix(rows),s.Matrix(rhs),dictionaries
cache={}
for rec in D['poly']:
    c=cases[rec['name']]; assert rec['degree']==(c['expected_min_degree'] or c['max_degree']); assert (rec['status']=='proved')==(c['expected_min_degree'] is not None); counts['poly_runs']+=1
    assert [a['degree'] for a in rec['attempts']]==list(range(1,rec['degree']+1))
    for a in rec['attempts']:
        d=a['degree']; key=(c['name'],d)
        if key not in cache:
            t,x,e,fs,charts=prep(c,d); M,b,p=matrix(t,e,charts); cache[key]=(t,x,e,fs,charts,M,b,p,M.rank(),M.row_join(b).rank())
        t,x,e,fs,charts,M,b,p,r,ra=cache[key]; counts['poly_degree_attempts']+=1
        assert len(e)==a['features']
        if a['status']=='proved':
            v=s.Matrix([s.Rational(q) for q in a['coeff']]); assert M*v==b; assert r==ra; counts['proved_polynomials']+=1
            h=sum(q*f for q,f in zip(v,fs))
            for l,ch in charts: assert s.expand(h.subs(dict(zip(x,ch)),simultaneous=True)-l)==0; counts['polynomial_chart_identities']+=1
        else: assert a['status']=='inconsistent' and r<ra; counts['degree_obstructions']+=1
        if rec['method']=='guided':
            mat=[]; y=[]
            for j,pt in a['certificate']:
                l,ch=charts[j]; vals=[f.subs(dict(zip(t,pt))) for f in ch]; mat.append([monom(k,vals) for k in e]); y.append(l); counts['guided_witness_rows']+=1
            assert len(mat)==a['rows']; C=s.Matrix(mat); Y=s.Matrix(y)
            assert C.rank()==a['rank']; assert (C.rank()!=C.row_join(Y).rank())==(a['status']=='inconsistent')
            if a['status']=='proved': assert C*v==Y
        else:
            # Audit the actual coefficient rows retained by the direct search as well.
            mat=[]; y=[]
            for j,k in a['certificate']:
                mat.append([q.get(tuple(k),0) for q in p[j]]); y.append(charts[j][0] if not any(k) else 0); counts['direct_coefficient_rows']+=1
            C=s.Matrix(mat);Y=s.Matrix(y); assert C.rank()==a['rank']; assert (C.rank()!=C.row_join(Y).rank())==(a['status']=='inconsistent')
            if a['status']=='proved': assert C*v==Y
    assert rec['status']==rec['attempts'][-1]['status']

for rec in W:
    c=cases[rec['name']]; counts['weak_cases']+=1
    for a in rec['attempts']:
        d=a['degree'];t,x,e,fs,charts=prep(c,d); source=[z for z in charts if not z[0]]; bad=[z for z in charts if z[0]]; M,b,_=matrix(t,e,source); rank=M.rank(); assert rank==a['rank']; B=s.Matrix(len(e),0,[]) if not a['basis'] else s.Matrix([[s.Rational(q) for q in v] for v in a['basis']]).T
        assert M*B==s.zeros(M.rows,B.cols); assert B.rank()==B.cols==len(e)-rank; counts['weak_basis_checks']+=1
        if a['status']=='proved':
            for (_,ch),i in zip(bad,a['chosen']):
                assert i is not None; h=sum(B[j,i]*f for j,f in enumerate(fs)); q=s.Poly(s.expand(h.subs(dict(zip(x,ch)),simultaneous=True)),*t); vals=q.as_dict(); constant=vals.get((0,)*len(t),0); assert constant!=0 and all(c0*constant>0 and all(k%2==0 for k in m) for m,c0 in vals.items());counts['weak_nonzero_certificates']+=1
        elif a['status']=='obstructed':
            _,ch=bad[a['bad_zero_chart']]; vals=[v.subs(dict.fromkeys(t,0)) for v in ch]; row=s.Matrix([[monom(k,vals) for k in e]]); assert M.col_join(row).rank()==rank;counts['weak_obstruction_certificates']+=1
        else:counts['weak_unknown_degrees']+=1
    assert rec['status']==rec['attempts'][-1]['status']

def det(a,b):return a[0]*b[1]-a[1]*b[0]
def signature(cols,n):
    if not any(any(v) for v in cols):return 0,0
    if n==1:return 1,math.gcd(*(abs(v[0]) for v in cols))
    g=math.gcd(*(abs(det(a,b)) for a,b in it.combinations(cols,2)))
    if g:return 2,g
    return 1,math.gcd(*(abs(t) for v in cols for t in v))
def belongs(cols,v):return signature(cols,len(v))==signature(cols+[v],len(v))
def dot(u,v):return sum(a*b for a,b in zip(u,v))
for r in D['lattice']:
    c=latt[r['name']]; cols=c['H']+c['K']; delta=[b-a for a,b in zip(c['a'],c['b'])]; is_inside=belongs(cols,delta); counts['lattice_runs']+=1
    if r['status']=='disjoint':
        assert not is_inside; m=r['certificate']['m'];u=r['certificate']['u']; assert m>=2 and all(dot(u,v)%m==0 for v in cols) and dot(u,delta)%m!=0;counts['modular_certificates']+=1
    elif r['status']=='overlap':
        assert is_inside; B=r['certificate']['basis']; q=r['certificate']['coordinates']; assert all(belongs(cols,v) for v in B); assert [sum(t*v[i] for t,v in zip(q,B)) for i in range(len(delta))]==delta;counts['overlap_certificates']+=1
    else:
        assert r['method']=='bounded_mod'; assert not any(all(dot(u,h)%m==0 for h in cols) and dot(u,delta)%m for m in range(2,13) for u in it.product(range(m),repeat=len(delta))); counts['bounded_unknowns']+=1
counts['distinct_direct_systems']=len(cache)
result=dict(counts);result['ms']=(time.perf_counter_ns()-start)/1e6
(R/'audit_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
