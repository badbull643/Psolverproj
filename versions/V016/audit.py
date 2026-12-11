"""Independent checks of saved V16 certificates; no import of experiment.py."""
from pathlib import Path
import json,itertools,math,time
P=Path(__file__).parent
def read(f):return json.loads((P/f).read_text())
t=time.perf_counter();res=read('results.json');proto=read('protocol.json');counts={}
# Re-evaluate mask proof by constructing extensional relations as sets of named pairs,
# then joining them rather than enumerating the inference bag as the main verifier does.
checked=0
for c in read('mask_certificates.json'):
    n=c['n'];m=n+1;facts=c['facts'];steps=c['steps'];outnames={s['out'] for s in steps};domains={f'x{i}':list(range(n)) for i in range(1,m+1)};domains.update({f'M{i}':[frozenset(j for j in range(n) if b>>j&1) for b in range(1<<n)] for i in range(m+1)})
    tables={}
    for name,(typ,scope,k) in facts.items():
        def valid(v):
            if typ=='neq':return v[0]!=v[1]
            if typ=='zero':return len(v[0])==0
            if typ=='union':return v[0]|{v[1]}==v[2]
            if typ=='absent':return v[0] not in v[1]
            if typ=='size':return len(v[0])==k
            if typ=='false':return False
            raise AssertionError(typ)
        tables[name]={frozenset(zip(scope,v)) for v in itertools.product(*(domains[x] for x in scope)) if valid(v)}
    # Check all initial facts exactly match intended constraints; no hidden new assumptions.
    initial=set(facts)-outnames
    assert len(initial)==m*(m-1)//2+m+1
    assert {tuple(sorted(facts[x][1])) for x in initial if facts[x][0]=='neq'}=={tuple(sorted((f'x{i}',f'x{j}'))) for i in range(1,m+1) for j in range(i+1,m+1)}
    assert {tuple(facts[x][1]) for x in initial if facts[x][0]=='union'}=={(f'M{i-1}',f'x{i}',f'M{i}') for i in range(1,m+1)}
    assert [facts[x] for x in initial if facts[x][0]=='zero']==[['zero',['M0'],None]]
    known=set(initial)
    for step in steps:
        o=step['out'];ps=step['parents'];assert set(ps)<=known
        joined={frozenset()}
        for p in sorted(ps,key=lambda name:len(tables[name])):
            new=set()
            for a in joined:
                da=dict(a)
                for b in tables[p]:
                    if all(x not in da or da[x]==v for x,v in b):new.add(a|b)
            joined=new
        scope=set(facts[o][1]);projected=set()
        for r in joined:
            missing=sorted(scope-dict(r).keys())
            for values in itertools.product(*(domains[x] for x in missing)):
                projected.add(frozenset((x,v) for x,v in r if x in scope)|frozenset(zip(missing,values)))
        assert projected<=tables[o]
        known.add(o);checked+=1
    assert facts['contradiction'][0]=='false' and 'contradiction' in known
counts['mask_proof_lines']=checked
# Independent projection audit using dictionary projections and explicit global model test.
checks=0;bags=0;obstructions=0;input_checks=0;definitions=0
for c in read('transport_certificates.json'):
    F={tuple(s):{tuple(r) for r in R} for s,R in c['F']};G={tuple(s):{tuple(r) for r in R} for s,R in c['G']};ds={v:(s,tab) for v,s,tab in c['definitions']};k=c['original_width'];n=5
    glob=[dict(enumerate(x)) for x in itertools.product([0,1],repeat=n) if all(tuple(x[j] for j in s) in rows for s,rows in F.items())]
    assert bool(glob)==c['globally_satisfiable_source'];obstructions+=not bool(glob)
    supports={j:{j} for j in range(n)}|{v:set(s) for v,(s,_) in ds.items()}
    expected={b for r in range(10) for b in itertools.combinations(range(9),r) if len(set().union(*(supports[j] for j in b)))<=k};assert set(G)==expected
    for b,rows in G.items():
        assert rows;bags+=1
        E=tuple(sorted(set().union(*(supports[j] for j in b))));image=set()
        for row in F[E]:
            a=dict(zip(E,row));x=[]
            for v in b:
                if v<n:x.append(a[v]);continue
                s,tab=ds[v];binary=''.join(str(a[j]) for j in s);x.append(tab[int(binary or '0',2)])
            image.add(tuple(x))
        assert image==rows
        for i in range(len(b)):
            a=b[:i]+b[i+1:];assert {r[:i]+r[i+1:] for r in rows}==G[a];checks+=1
        for row in rows:
            a=dict(zip(b,row))
            for v,(s,tab) in ds.items():
                if v in a and set(s)<=a.keys():assert a[v]==tab[int(''.join(str(a[j]) for j in s) or '0',2)];definitions+=1
            for s,R in F.items():
                if set(s)<=a.keys():assert tuple(a[j] for j in s) in R;input_checks+=1
counts.update(transport_bags=bags,transport_projection_checks=checks,transport_definition_checks=definitions,transport_original_row_checks=input_checks,transport_globally_inconsistent_sources=obstructions)
# Independent collision protocol using sets, not bit masks. Verify all small cases
# and all saved sampled cases and recompute reported message lengths.
def locate(a,b,n):
    S=list(range(n));cost=0
    while len(S)>1:
        L=set(S[:len(S)//2]);R=S[len(S)//2:];cost+=math.ceil(math.log2(len(L)+1))+1
        S=sorted(L) if len(a&L)+len(b&L)>len(L) else R
    assert S[0] in a&b;return S[0],cost
pairs=conflicts=0
for d in res['collision_exhaustive']:
    n=d['n'];U=set(range(n));cnt=0;bad=0
    for p in d['per_k']:
        k=p['k'];A=list(map(set,itertools.combinations(U,k)));B=list(map(set,itertools.combinations(U,n-k+1)));costs=[locate(a,b,n)[1] for a in A for b in B]
        assert len(costs)==p['pairs'] and max(costs)==p['max_interactive_bits'] and sum(costs)/len(costs)==p['mean_interactive_bits'];cnt+=len(costs)
        assert len(A)==p['one_way_classes']
        for a,a2 in itertools.combinations(A,2):
            witness=set(sorted(U-(a&a2),reverse=True)[:n-k+1]);assert len(witness)==n-k+1 and a&witness and a2&witness and not a&a2&witness;bad+=1
    assert cnt==d['pairs'] and bad==d['incompatible_left_pairs'];pairs+=cnt;conflicts+=bad
counts.update(exhaustive_collision_pairs=pairs,one_way_pair_obstructions=conflicts)
samples=read('samples.json');checked=0
for batch in samples['collision']:
    n=batch['n'];k=(n+1)//2
    for r in batch['samples']:
        a={i for i in range(n) if int(r['A'],16)>>i&1};b={i for i in range(n) if int(r['B'],16)>>i&1};assert len(a)==k and len(b)==n-k+1
        assert locate(a,b,n)==(r['hole'],r['bits']);checked+=1
counts['large_collision_samples']=checked
checked=0
for batch in samples['weighted']:
    n=batch['n'];M=proto['weighted']['load_max']
    for r in batch['samples']:
        a,b,c=[r[x] for x in 'ABC'];diff=[x+y-z for x,y,z in zip(a,b,c)];assert sum(diff)>0
        S=list(range(n));cost=0
        while len(S)>1:
            L=S[:len(S)//2];cost+=math.ceil(math.log2(M*len(L)+1))+1;S=L if sum(diff[i] for i in L)>0 else S[len(S)//2:]
        assert diff[S[0]]>0 and S[0]==r['hole'] and cost==r['bits'];checked+=1
counts['weighted_samples']=checked;counts['elapsed_ms']=round((time.perf_counter()-t)*1000,3)
(P/'audit_results.json').write_text(json.dumps(counts,indent=2)+'\n');print(json.dumps(counts,indent=2))
