import json,itertools as it,time,math
from pathlib import Path
from fractions import Fraction as F
import sympy as s,networkx as nx
P=json.loads(Path('protocol.json').read_text());R=json.loads(Path('polynomial_results.json').read_text());G=json.loads(Path('graph_results.json').read_text());C={c['name']:c for c in P['polynomials']};GC={c['name']:c for c in P['graphs']};V=s.symbols('x y z w');U=s.symbols('u0:4');counts={};start=time.perf_counter_ns()
def inc(k,v=1):counts[k]=counts.get(k,0)+v
def pol(c):
    vs=V[:c['n']];return vs,s.Add(*(s.Rational(a)*s.prod(v**k for v,k in zip(vs,m)) for m,a in c['terms']))
def recoded(c,route):
    vs,f=pol(c)
    if route[0]=='scale':f=f.subs(vs[route[1]],s.Rational(route[2])*vs[route[1]])
    elif route[0]=='sum':f*=sum(vs)**route[1]
    elif route[0]=='pair':f*=vs[route[1]]+vs[route[2]]
    elif route[0]=='one-plus-sum':f*=1+sum(vs)
    else:assert route==['identity']
    # identity preserves the input term order used in the original allocation certificate
    return c if route==['identity'] else dict(c,terms=[[list(m),str(a)] for m,a in s.Poly(f,*vs).terms()])
def gap(c,planes):
    assert all(len(p)==c['n']+1 for p in planes);pp=[list(map(F,p)) for p in planes]
    return sum(F(a)*max([F(0)]+[p[0]+sum(x*y for x,y in zip(p[1:],m)) for p in pp]) for m,a in c['terms'])
def amgm(c,r):
    pos=[(m,F(a)) for m,a in c['terms'] if F(a)>0];neg=[(m,-F(a)) for m,a in c['terms'] if F(a)<0];A=[list(map(F,row)) for row in r['alloc']];left=list(map(F,r['leftovers']));assert len(A)==len(neg) and len(left)==len(pos)
    for (m,d),a in zip(neg,A):
        assert len(a)==len(pos) and min(a)>=0 and sum(a)==d
        assert all(sum(v*p[i] for v,(p,_) in zip(a,pos))==d*m[i] for i in range(c['n']))
    for i,(_,a) in enumerate(pos):assert left[i]>=0 and left[i]+sum(row[i] for row in A)==a
    rows=[list(x-y for x,y in zip(p,m)) for (m,d),a in zip(neg,A) for v,(p,_) in zip(a,pos) if v];D=s.Matrix(rows) if rows else s.zeros(0,c['n']);assert D.rank()==r['rank'] and bool(any(left))==r['strict'];inc('amgm_proofs')
def signcheck(f,vs):
    u,fs=s.factor_list(f,*vs);assert s.Poly(u*s.prod(h**k for h,k in fs)-f,*vs).is_zero;sg=s.sign(u)
    for h,k in fs:
        if k%2:
            a=s.Poly(h,*vs).coeffs();assert all(v>=0 for v in a) or all(v<=0 for v in a);sg*=(-1 if all(v<=0 for v in a) else 1)
    assert sg>=0
def direct(c,r):
    vs,f=pol(c);n=len(vs);us=U[:n];p={tuple(m):s.Rational(a) for m,a in c['terms']}
    if r['route']=='native-factor':signcheck(f,vs)
    elif r['route']=='single-AMGM':
        pos=[(m,a) for m,a in p.items() if a>0];neg=[(m,-a) for m,a in p.items() if a<0];assert len(neg)==1;beta,b=neg[0];mass=sum(a for _,a in pos);assert mass>=b and all(sum(a*m[k] for m,a in pos)==mass*beta[k] for k in range(n))
    elif r['route']=='gram':
        M=s.Matrix([[s.Rational(v) for v in row] for row in r['matrix']]);v=s.Matrix([s.prod(x**k for x,k in zip(vs,m)) for m in r['basis']]);assert M==M.T and s.Poly((v.T*M*v)[0]-f,*vs).is_zero
        for k in range(1,M.rows+1):
            for I in it.combinations(range(M.rows),k):assert M.extract(I,I).det()>=0
    elif r['route']=='symmetry-order':
        cover=set();syms=[tuple(q) for q in r['symmetry']]
        for q in syms:assert {tuple(m[i] for i in q):a for m,a in p.items()}==p
        for a in r['chambers']:
            q=a['perm'];g=f.subs({vs[j]:sum(us[:i+1]) for i,j in enumerate(q)},simultaneous=True)
            if a['kind']=='factor':signcheck(g,us)
            else:assert all(v>=0 for v in s.Poly(g*sum(us)**a['degree'],*us).coeffs())
            cover.update(tuple(t[i] for i in q) for t in syms);inc('chambers')
        assert cover==set(it.permutations(range(n)))
    else:raise AssertionError(r)
    inc('direct_polynomial_proofs')
for r in R:
    c=C[r['case']]
    if r['status']=='proved':assert c['known_nonnegative']
    if r['method']=='direct':
        if r['status']=='proved':direct(c,r)
        continue
    d=r['dual'];planes=None
    if d and d['status']=='obstruction':planes=d['pieces'];assert gap(c,planes)==F(d['gap'])<0;inc('original_separators')
    for t in r['trace']:
        v=recoded(c,t['route'])
        if 'skip_gap' in t:assert planes and gap(v,planes)==F(t['skip_gap'])<0;inc('skipped_representations')
        elif t['result']['status']=='proved':amgm(v,t['result'])
for rep in range(P['reps']):
    for c in P['polynomials']:
        a,b=[next(r for r in R if r['rep']==rep and r['case']==c['name'] and r['method']==m) for m in ['guided','unguided']];assert a['status']==b['status'];assert a['trace'][-1]['route']==b['trace'][-1]['route']
        skipped={tuple(t['route']) for t in a['trace'] if 'skip_gap' in t};assert not any(t['result']['status']=='proved' for t in b['trace'] if tuple(t['route']) in skipped)
# Exact counterexamples for all four false polynomial controls (not a proof of other cases).
false={}
for c in C.values():
    if c['known_nonnegative']:continue
    for x in it.product(map(F,['1/4','1/2','1','2','3','4']),repeat=c['n']):
        v=sum(F(a)*math.prod(t**k for t,k in zip(x,m)) for m,a in c['terms'])
        if v<0:false[c['name']]=dict(point=list(map(str,x)),value=str(v));break
    assert c['name'] in false
# Graph audit: graph-derived validity checked structurally, branch recurrence and independent maximum-clique reference.
references={}
for c in GC.values():
    g=nx.Graph();g.add_nodes_from(range(c['n']));g.add_edges_from(c['edges']);cl=max(nx.find_cliques(nx.complement(g)),key=len);references[c['name']]=dict(alpha=len(cl),witness=cl)
for r in G:
    c=GC[r['case']];n=c['n'];E={tuple(e) for e in c['edges']};adj=[0]*n
    for i,j in E:adj[i]|=1<<j;adj[j]|=1<<i
    alpha=references[c['name']]['alpha'];assert r['status']!='proved' or alpha<=c['bound']
    if r['method']=='direct-branch':
        D={int(k):v for k,v in r['certificate'].items()};assert D[0]==[0,-1]
        for S,(val,v) in D.items():
            if S:
                assert 0<=v<n and S&(1<<v);T=S&~(1<<v);assert val==max(D[T][0],1+D[T&~adj[v]][0]);inc('branch_nodes')
        assert D[(1<<n)-1][0]==r['value']==alpha;assert (r['status']=='proved')==(alpha<=c['bound']);inc('branch_certificates');continue
    B=[dict(a=[int(i==j) for i in range(n)],b=1) for j in range(n)]+[dict(a=[int(i in e) for i in range(n)],b=1) for e in c['edges']]
    for d in r['candidates']:
        vs=d['vertices'];hub=d['hub'];k=len(vs)//2;assert len(vs)==len(set(vs));assert all(0<=i<n for i in vs)
        if d['kind']=='clique':assert all(tuple(sorted(e)) in E for e in it.combinations(vs,2)) and d['b']==1 and hub is None
        else:
            assert len(vs)>=5 and len(vs)%2 and d['b']==k
            g=nx.Graph();g.add_nodes_from(vs);g.add_edges_from(e for e in E if all(i in vs for i in e));assert nx.is_connected(g) and all(v==2 for _,v in g.degree())
            if d['kind']=='odd-wheel':assert hub not in vs and all(tuple(sorted([hub,i])) in E for i in vs)
            else:assert d['kind']=='odd-cycle' and hub is None
        assert d['a']==[d['b'] if i==hub else int(i in vs) for i in range(n)];inc('valid_graph_cuts')
    for t in r['trace']:
        rows=B+[r['candidates'][i] for i in t['chosen']]
        if t['status']=='proved':
            w=list(map(F,t['weights']));assert len(w)==len(rows) and min(w)>=0;assert all(sum(v*d['a'][i] for v,d in zip(w,rows))>=1 for i in range(n));assert sum(v*d['b'] for v,d in zip(w,rows))==F(t['upper'])<=c['bound'];inc('graph_proofs')
        elif t['status']=='obstruction':
            z=list(map(F,t['point']));assert len(z)==n and min(z)>=0;assert all(sum(v*a for v,a in zip(z,d['a']))<=d['b'] for d in rows);assert sum(z)==F(t['value'])>c['bound'];inc('graph_obstructions')
        else:raise AssertionError(t)
    if r['method']=='guided':
        for t,next_t in zip(r['trace'],r['trace'][1:]):
            z=list(map(F,t['point']));viol=[(sum(v*a for v,a in zip(z,d['a']))-d['b'],-i) for i,d in enumerate(r['candidates']) if i not in t['chosen']];v,ni=max(viol);assert v>0 and next_t['chosen']==t['chosen']+[-ni];inc('guided_cut_choices')
        last=r['trace'][-1]
        if last['status']=='obstruction':
            z=list(map(F,last['point']));assert all(sum(v*a for v,a in zip(z,d['a']))<=d['b'] for d in r['candidates']);inc('full_dictionary_obstructions')
    assert (r['status']=='proved')==(r['trace'][-1]['status']=='proved')
result=dict(counts=counts,false_polynomial_witnesses=false,graph_references=references,elapsed_ms=(time.perf_counter_ns()-start)/1e6);Path('audit_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
