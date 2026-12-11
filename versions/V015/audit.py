"""Separate replay and synchronous consistency audit; uses serialized cases, not solver code."""
import itertools as I, json, pathlib, time, collections
P=pathlib.Path(__file__).parent
cases=json.loads((P/'cases.json').read_text()); results=json.loads((P/'results.json').read_text())['results']
ct=collections.Counter(); start=time.perf_counter()
def projection(s,t,small):
    a=dict(zip(s,t));return tuple(a[i] for i in small)
def initial(c,scopes):
    out={}
    cs=[(tuple(r['scope']),{tuple(a) for a in r['allowed']}) for r in c['constraints']]
    for s in scopes:
        relevant=[(z,a) for z,a in cs if all(v in s for v in z)]
        out[s]={t for t in I.product(c['domain'],repeat=len(s)) if all(projection(s,t,z) in a for z,a in relevant)}
    return out
def audit_menu(c,r):
    forbidden=None if r['forbidden'] is None else tuple(r['forbidden']); scopes=[s for k in range(r['k']+1) for s in I.combinations(range(c['n']),k) if s!=forbidden]
    t0=initial(c,scopes); cert=r['certificate']; ct['menus']+=1
    edges=[(b[:j]+b[j+1:],b) for b in scopes for j in range(len(b))]
    if r['status']=='REFUTED':
        t={s:set(a) for s,a in t0.items()}
        for a,b,na,nb in cert['trace']:
            a,b=tuple(a),tuple(b);assert (a,b) in edges
            t[a]={x for x in t[a] if any(projection(b,y,a)==x for y in t[b])} if len(t[a])*len(t[b])<1000 else t[a]&{projection(b,y,a) for y in t[b]}
            t[b]={y for y in t[b] if projection(b,y,a) in t[a]}
            assert (len(t[a]),len(t[b]))==(na,nb);ct['replayed_updates']+=1
        assert not t[tuple(cert['empty'])];ct['refutations']+=1
    else:
        assert r['status']=='CONSISTENT';t={tuple(s):set(map(tuple,a)) for s,a in cert['tables']};assert set(t)==set(t0)
        assert all(t[s] and t[s]<=t0[s] for s in t);ct['stable_tables']+=len(t);ct['stable_tuples']+=sum(map(len,t.values()))
        for a,b in edges: assert t[a]=={projection(b,y,a) for y in t[b]};ct['projection_equalities']+=1
        ct['obstructions']+=1
    # Synchronous elimination independent of trace/queue, starting from initial tables.
    old=t0
    while all(old.values()):
        new={s:set(a) for s,a in old.items()};ct['synchronous_rounds']+=1
        for a,b in edges:
            p={projection(b,y,a) for y in old[b]};new[a]&=p
            new[b]&={y for y in old[b] if projection(b,y,a) in old[a]}
        if all(new[s]==old[s] for s in old):break
        old=new
    assert (not all(old.values()))==(r['status']=='REFUTED')
    if all(old.values()): assert old==t
for c,r in zip(cases,results):
    assert c['name']==r['name'];cs=[(x['scope'],{tuple(a) for a in x['allowed']}) for x in c['constraints']]; d=r['reference']; allfail=[]; sat=False; necessary=set()
    for t in I.product(c['domain'],repeat=c['n']):
        fails=[j for j,(s,a) in enumerate(cs) if tuple(t[i] for i in s) not in a]
        if not fails:sat=True
        if len(fails)==1:necessary.add(fails[0])
        ct['full_assignments']+=1
    assert sat==d['sat']
    if sat:
        assert all(tuple(d['witness'][i] for i in s) in a for s,a in cs)
    else:
        assert necessary==set(d['indispensable']);ct['essential_premises']+=len(necessary)
        for j in necessary:
            w=d['deletion_witnesses'][j];assert [k for k,(s,a) in enumerate(cs) if tuple(w[i] for i in s) not in a]==[j];ct['deletion_witnesses']+=1
    for x in r['levels']+r['forbidden_bags']:audit_menu(c,x)
    ct['cases']+=1
summary=dict(ct);summary['elapsed_ms']=(time.perf_counter()-start)*1000
(P/'audit_results.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
