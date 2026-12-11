import itertools as I,json,pathlib,time,collections
P=pathlib.Path(__file__).parent
cases={c['name']:c for c in json.loads((P/'cases.json').read_text())}; data=json.loads((P/'results.json').read_text())['results'];out=[]; tot=collections.Counter(); search_time=0; audit_time=0
for r in data:
    levels=r['levels']
    if levels[-1]['status']!='REFUTED' or len(levels)<2 or levels[-2]['status']!='CONSISTENT':continue
    c=cases[r['name']];old={tuple(s):set(map(tuple,t)) for s,t in levels[-2]['certificate']['tables']};k=levels[-1]['k'];cs=[(tuple(x['scope']),set(map(tuple,x['allowed']))) for x in c['constraints']];rows=[]
    for u in I.combinations(range(c['n']),k):
        start=time.perf_counter(); sub=[u[:j]+u[j+1:] for j in range(k)];jset=set();checks=0;tested=0
        for t in I.product(c['domain'],repeat=k):
            tested+=1
            for j,s in enumerate(sub):
                checks+=1
                if t[:j]+t[j+1:] not in old[s]:break
            else:jset.add(t)
        lost=[len(old[s]-{t[:j]+t[j+1:] for t in jset}) for j,s in enumerate(sub)];search_time+=(time.perf_counter()-start)*1000
        # Independent initialization and synchronous closure on the enlarged menu.
        start=time.perf_counter(); scopes=list(old)+[u];tbl={}
        for s in scopes:
            rel=[(z,a) for z,a in cs if set(z)<=set(s)];tbl[s]={t for t in I.product(c['domain'],repeat=len(s)) if all(tuple(dict(zip(s,t))[v] for v in z) in a for z,a in rel)}
        edges=[(b[:j]+b[j+1:],b,j) for b in scopes for j in range(len(b))]
        while all(tbl.values()):
            new={s:set(t) for s,t in tbl.items()}
            for a,b,j in edges:
                new[a]&={t[:j]+t[j+1:] for t in tbl[b]};new[b]&={t for t in tbl[b] if t[:j]+t[j+1:] in tbl[a]}
            if new==tbl:break
            tbl=new
        refuted=not all(tbl.values());changed=refuted or any(tbl[s]!=old[s] for s in old)
        assert changed==bool(sum(lost));audit_time+=(time.perf_counter()-start)*1000
        rows.append(dict(scope=list(u),join_size=len(jset),lost=lost,tuple_tests=tested,compatibility_checks=checks,refuted_by_single_scope=refuted,old_tables_changed=changed))
        tot['candidates']+=1;tot['nonneutral']+=changed;tot['empty_join']+=not jset;tot['single_scope_refutations']+=refuted;tot['tuple_tests']+=tested;tot['compatibility_checks']+=checks
    print(r['name'], 'candidate',len(rows),'nonneutral',sum(x['old_tables_changed'] for x in rows),'empty join',sum(x['join_size']==0 for x in rows),flush=True)
    out.append(dict(name=r['name'],k=k,rows=rows));tot['cases']+=1
summary=dict(tot,search_ms=search_time,validation_ms=audit_time);print(summary);(P/'repair_results.json').write_text(json.dumps(dict(summary=summary,cases=out),indent=2)+'\n')
