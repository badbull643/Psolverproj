import json,itertools as it,time
from pathlib import Path
from collections import Counter
import sympy as s
from sympy.polys.matrices import DomainMatrix
x,y=s.symbols('x y');counts=Counter();start=time.perf_counter()
P=json.loads(Path('protocol.json').read_text());refs=json.loads(Path('reference.json').read_text());results=json.loads(Path('results.json').read_text());follow={a['id']:a['result'] for a in json.loads(Path('followup_results.json').read_text())}
def p(a):return s.sympify(a,locals={'x':x,'y':y})
def sub(f,T):return s.Poly(f.xreplace({x:T[0],y:T[1]}),x,y,domain=s.QQ).as_expr()
def same(a,b):assert s.Poly(a-b,x,y,domain=s.QQ).is_zero,(a,b)
def coefficients(f):return s.Poly(f,x,y,domain=s.QQ).as_dict()
def sign(f,sg):
    F=s.Poly(sg*f,x,y,domain=s.QQ);assert not F.is_zero
    if len(f.free_symbols)<=1:
        z=next(iter(f.free_symbols),x);a=s.Poly(sg*f,z,domain=s.QQ)
        assert a.LC()>0 and a.degree()%2==0
        for ff,m in a.sqf_list()[1]:
            if m%2:assert ff.count_roots(-s.oo,s.oo)==0
    else:assert all(v>0 and all(i%2==0 for i in e) for e,v in F.terms())
def order(h,sg,domain=None):
    d=s.diff(h,x);assert d!=0
    if not domain:sign(d,sg)
    else:
        try:sign(d,sg)
        except AssertionError:assert all(c>0 for c in s.Poly(sg*d.subs(x,domain*x),x,domain=s.QQ).coeffs())
def rank(cols):
    rows=sorted(set().union(*(set(c) for c in cols)))
    if not rows:return 0
    M=s.Matrix([[c.get(r,0) for c in cols] for r in rows]);return DomainMatrix.from_Matrix(M).convert_to(s.QQ).rank()
for c,z in zip(P['cases'],results):
    assert c['id']==z['id'];T=tuple(map(p,c['T']));q=p(c['q']);k=c['lag'];qT=sub(q,T);powers=[q]
    for _ in range(max(k,2)):powers.append(sub(powers[-1],T))
    g=powers[k]-q if k else None;g=s.expand(g) if k else None
    D={d:[coefficients(sub(x**i*y**(n-i),T)-x**i*y**(n-i)) for n in range(1,d+1) for i in range(n+1)] for d in (1,4)}
    def verify(a):
        law=a['law'];counts['selected proofs']+=1
        if law=='identity':same(g,0)
        elif law=='signed_gap':same(p(a['gap']),g);sign(g,a['sign'])
        elif law=='scalar_order':
            h=p(a['h']);same(qT,h.subs(x,q));assert not h.has(x) or a['sign']==1 or (a['sign']==-1 and k%2==0)
            if h.has(x):order(h,a['sign'])
        elif law=='known_V23_product':
            h=p(a['h']);same(T[0],y);assert q==x and k%3==0
            same(T[1],p(a['c'])+p(a['scale'])*h*h.subs(x,y));sg=1 if s.Poly(s.diff(h,x),x).LC()>0 else -1;order(h,sg)
        elif law in ('square_gap','squarefree_gap','constant_drift','ordered_pairing'):
            v=p(a['potential']);assert s.Poly(v,x,y).total_degree()<=a['degree'];same(sub(v,T)-v,p(a['target']))
            if law=='constant_drift':same(p(a['target']),1)
            elif law=='ordered_pairing':
                h=p(a['h']);assert s.degree(h,x)<=3 and h.subs(x,0)==0;order(h,a['sign']);same(p(a['target']),g*h.subs(x,q))
            else:
                b=p(a['base']);same(p(a['target']),b*b)
                if law=='square_gap':same(b,g)
                else:
                    assert s.Poly(b,x,y).monic().sqf_part()==s.Poly(g,x,y).monic().sqf_part()
        else:raise AssertionError(law)
    for m,r in z['results'].items():
        if r['status']=='proved':assert refs[c['id']]['truth']!='false';verify(r['selected'])
        for a in r['attempts']:
            if a['status']=='exact_span_obstruction':
                L={tuple(e):s.Rational(v) for e,v in a['dual']};dot=lambda w:sum(L.get(e,0)*v for e,v in w.items())
                assert all(dot(d)==0 for d in D[a['degree']]);assert dot(coefficients(p(a['target'])))!=0;counts['dual certificates']+=1
            if a['law']=='ordered_pairing':
                A=D[a['degree']];B=[coefficients(g*q**j) for j in range(1,4)];r0=rank(A);r1=rank(A+B);assert r1-r0==a['quotient_rank'];K=[p(h) for h in a['kernel']];assert len(K)==3-(r1-r0)
                assert rank([coefficients(h) for h in K])==len(K)
                for h in K:assert rank(A+[coefficients(g*h.subs(x,q))])==r0
                counts['ordered kernel profiles']+=1
    if c['id'] in follow:
        a=follow[c['id']];domain=None
        if a.get('range'):
            rr=a['range'];domain=rr['sign'];same(p(rr['polynomial']),powers[rr['steps']]);sign(p(rr['polynomial']),domain);counts['range certificates']+=1
        if a['status']=='proved':
            assert refs[c['id']]['truth']!='false';h=p(a['h']);order(h,a['sign'],domain)
            if a['law']=='scalar_order_on_image':same(powers[a['steps']+1],h.subs(x,powers[a['steps']]));assert a['sign']==1 or k%2==0
            else:same(sub(p(a['potential']),T)-p(a['potential']),g*h.subs(x,q))
            counts['followup proofs']+=1
        if a['law']=='ordered_pairing_extended':
            A=D[4];r0=rank(A);r1=rank(A+[coefficients(g*q**j) for j in range(4)]);K=[p(h) for h in a['kernel']];assert r1-r0==a['quotient_rank'] and len(K)==4-(r1-r0) and rank([coefficients(h) for h in K])==len(K)
            for h in K:assert rank(A+[coefficients(g*h.subs(x,q))])==r0
            counts['followup kernel profiles']+=1
    w=refs[c['id']]['witness']
    if w:
        for i,(u,v) in enumerate(w):assert [f.subs({x:u,y:v}) for f in T]==w[(i+1)%len(w)]
        assert any(q.subs({x:u,y:v})!=q.subs({x:w[(i+k)%len(w)][0],y:w[(i+k)%len(w)][1]}) for i,(u,v) in enumerate(w));counts['false witnesses']+=1
    print(c['id'],'ok',flush=True)
# Independent reachability via repeated DFS from endpoint, check all records.
G=json.loads(Path('graph_results.json').read_text());parts=[(0,1,2),(0,0,1),(0,1,0),(0,1,1),(0,0,0)];arcs=list(it.permutations(range(3),2))
def valid(edges,P):
    for u,v,w in edges:
        if not w:continue
        seen={P[v]};stack=[P[v]]
        while stack:
            a=stack.pop()
            for b,c,d in edges:
                if P[b]==a and P[c] not in seen:seen.add(P[c]);stack.append(P[c])
        if P[u] in seen:return False
    return True
codes=set();certs={}
for row in G['graphs']:
    code=tuple(row['code']);assert code not in codes;codes.add(code);edges=[(u,v,c-1) for (u,v),c in zip(arcs,code) if c];certs[code]=row['certificates']
    for P0,a in zip(parts,row['certificates']):
        ok=valid(edges,P0);assert ok==('potential'in a)
        if ok:assert all(a['potential'][P0[v]]-a['potential'][P0[u]]>=w for u,v,w in edges)
        else:
            C=[tuple(e) for e in a['cycle']];assert all(e in edges for e in C) and sum(e[2] for e in C)>0
            assert all(P0[e[1]]==P0[f[0]] for e,f in zip(C,C[1:]+C[:1]))
        counts['graph certificates']+=1
assert len(codes)==3**6
seen=set()
for row in G['repairs']:
    code=tuple(row['code']);pi=row['partition'];assert (code,pi) not in seen;seen.add((code,pi));P0=parts[pi];edges=[(u,v,c-1) for (u,v),c in zip(arcs,code) if c];C=certs[code][pi]['cycle'];assert valid(edges,parts[0]) and not valid(edges,P0)
    for a in row['refinements']:
        j=a['feature'];P1=a['partition'];assert all((P1[u]==P1[v])==(P0[u]==P0[v] and (u==j)==(v==j)) for u,v in it.product(range(3),repeat=2));assert a['imbalance']==sum((v==j)-(u==j) for u,v,w in C);assert a['repair']==valid(edges,P1);assert not a['repair'] or a['imbalance']!=0;counts['feature refinement tests']+=1
assert seen=={(code,i) for code,rows in certs.items() if 'potential'in rows[0] for i in range(1,5) if 'cycle'in rows[i]}
counts['elapsed_seconds']=time.perf_counter()-start;Path('audit_results.json').write_text(json.dumps(counts,indent=2)+'\n');print(dict(counts),flush=True)
