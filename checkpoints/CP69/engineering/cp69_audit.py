"""Post-run audit of frozen source, original root and local proofs, observation
lineage and higher-order program re-execution. Exact finite oracle independent
of the solver is computed from original literal inputs.
"""
import json,hashlib,sys,collections
from pathlib import Path
from fractions import Fraction
from psolve import relational_discovery as D,universal_discovery as U
from psolve import base_objects as O,base_engine as B,reasoning as R,scoped_proof as C,proof_rules as Q
from cp68_draw import val
from psolve import adaptive_collection as AC
from psolve import collection_discovery as CD, program_kernel
Invalid=program_kernel.Invalid
P=Path(sys.argv[1]);read=lambda n:json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=read('freeze.json');draw=read('draw.json')
assert sha(P/'freeze.json')==draw['freeze'] and sha(P/'input.json')==draw['input'] and sha(P/'oracle.json')==draw['oracle']
for n,h in freeze['candidate'].items():assert sha(P/'source'/n)==h,n
for n,h in freeze['engineering'].items():assert sha(P/'engineering'/n)==h,n
for n,h in freeze['baseline'].items():assert sha(P.parent/'cp68_experiment'/'source'/n)==h,n
for x in ('68','69'):assert sha(P/f'cp{x}.json')==sha(P/f'cp{x}_reproduced.json')
assert sha(P/'prior.json')==freeze['prior']==draw['prior']
prior=read('prior.json')
assert sha(P.parent/'cp68_experiment'/'cp68.json')==freeze['prior_source_result']
assert prior==json.loads((P.parent/'cp68_experiment'/'cp68.json').read_text())['training_book']
history=read('history.json')
assert sha(P/'history.json')==freeze['history']==draw['history']
previous=json.loads((P.parent/'cp68_experiment'/'cp68.json').read_text())
assert history==dict(collections.Counter('structure' if r['winner']['lane']=='residual' else r['winner']['lane'] for r in previous['training'] if r['status']=='certified'))
tasks={q['id']:q for q in read('input.json')};oracle={q['id']:q for q in read('oracle.json')}
for key,q in tasks.items():
    _,domain,body=q['mission']['term'][2];lo,hi=(x[2][0][1] for x in domain[2]);ws=[]
    for w in range(lo,hi+1):
        try:
            if val(body,w):ws.append(w)
        except ZeroDivisionError:pass
    assert ws==oracle[key]['witnesses'] and bool(ws)==oracle[key]['truth']
counts=collections.Counter()
def root(r):
    assert r['paid']==sum(r['ledger'].values()),r['record']
    if r['status']!='certified':return None
    q=tasks[r['record']]['mission'];m=U.Meter(10000000);a=O.Arena(m)
    task=B.mission_task(a,q);t=C.task(a,B.freeze_params(a,task.args[0],a.value(task.args[1])))
    assert t is a.unpack(r['task']);p=a.unpack(r['proof']);assert C.replay(a,m,t,p)
    rule,pl,_=C.proof_parts(a,t,p);assert rule.atom=='exists-intro'
    w=Q.literal(a,pl.args[0]);assert oracle[r['record']]['truth'] and w in oracle[r['record']]['witnesses']
    counts['root_proofs']+=1
    return w
def check_local(shape,rows):
    assert len(shape)==len(rows);prev=None;args=[]
    m=U.Meter(10000000);a=O.Arena(m)
    for (head,holes),row in zip(shape,rows):
        target,*closed=(R.decode(x) for x in row['params']);v=R.decode(row['value'])
        if prev is None:args.append(target)
        else:assert target==prev
        args.extend(closed);prev=v
        j=iter(closed);vs=tuple(v if i in holes else next(j) for i in range(len(holes)+len(closed)))
        t=C.task(a,a.call('term/eq',a.call('term/'+head,*(Q.const(a,x) for x in vs)),Q.const(a,target)))
        assert t is a.unpack(row['task']);assert C.replay(a,m,t,a.unpack(row['proof']))
        counts['legacy_local_proofs']+=1
    return tuple(args),prev
def legacy_events(events,defs,old):
    for e in events:
        if e['kind']=='defined':
            k=e['name'];d=dict(e['definition']);d['shape']=U.tupleize(d['shape']);d['program']=U.tupleize(d['program'])
            assert k not in defs and hashlib.sha256(U.canon((d['shape'],d['arity'],d['program']))).hexdigest()==k
            assert list(dict.fromkeys(U.dependencies(d['program'])))==d['dependencies'] and all(x in defs for x in d['dependencies'])
            params,v=check_local(d['shape'],d['origin']['checks'])
            assert params==tuple(R.decode(x) for x in d['origin']['params']) and v==R.decode(d['origin']['value'])
            assert U.run_program(U.Meter(10000000),d['program'],params,defs)==v
            defs[k]=d;counts['legacy_definitions']+=1
        elif e['kind']=='checked_segment':
            d=defs[e['program']];params,v=check_local(d['shape'],e['checks'])
            assert U.run_program(U.Meter(10000000),d['program'],params,defs)==v
            assert e['inherited']==(e['program'] in old)
        elif e['kind']=='call_observation':assert e['name'] in defs
        elif e['kind']=='certified':pass
        else:raise Invalid(e['kind'])
def decode_rows(rows):return tuple(tuple(R.decode(v) for v in row) for row in rows)
def canonical_graph(r):
    m=U.Meter(1000000);a=O.Arena(m);q=B.mission_task(a,tasks[r['record']]['mission'])
    g=B.freeze_params(a,q.args[0],a.value(q.args[1]));focus,_,body=g.args
    return tuple(D.compile_vertex(a,m,n,focus) for n in body.args)
def check_rd(r,defs,old):
    observed=[];projection_targets=collections.defaultdict(set);graph=canonical_graph(r)
    body=tasks[r['record']]['mission']['term'][2][2]
    def assert_rows(rows):
        assert rows and len({z[0] for z in rows})==len(rows)
        for x,l,rr in rows:
            assert val(body[2][0],x)==l and val(body[2][1],x)==rr
    def check_projection(d,origin):
        rows=decode_rows(origin['rows']);diagonal=tuple(R.decode(x) for x in origin['diagonal'])
        assert rows in observed
        assert diagonal==tuple(dict.fromkeys(v for _,l,r in rows for v in (l,r)))
        m=U.Meter(10000000);target,ys=D.projection_evidence(m,d['program'],rows,diagonal,defs)
        assert target==R.decode(origin['target']) and ys==tuple(R.decode(y) for y in origin['outputs'])
        counts['projection_observation_checks']+=len(diagonal)+len(rows)
        return target
    def verify_method(d,origin,checks):
        project=origin['projector'];f=U.tupleize(origin['function'])
        assert project in defs and defs[project]['kind']=='projection'
        assert f==D.call(project,*graph)
        anchors=tuple(R.decode(x) for x in origin['anchors']);assert d['arity']==2+len(anchors)
        assert any(all(x in {q[0] for q in z} for x in anchors) for z in observed)
        fn=U.Closure(1,f);m=U.Meter(10000000)
        for x,y in decode_rows(checks):
            assert any(x in {q[0] for q in z} for z in observed)
            assert x not in anchors
            assert D.execute(m,fn.body,(x,),defs)==y
            assert D.execute(m,d['program'],(fn,y,*anchors),defs)==x
            counts['method_observation_checks']+=1
        return fn,anchors
    for e in r['events']:
        kind=e['kind']
        if kind=='observed_graph':
            assert U.tupleize((e['left'],e['right']))==graph
            rows=decode_rows(e['rows']);assert_rows(rows)
            if observed:assert rows[:len(observed[-1])]==observed[-1]
            observed.append(rows);counts['graph_observations']+=len(rows)
        elif kind=='defined':
            k=e['name'];d=dict(e['definition']);d['program']=U.tupleize(d['program'])
            assert k not in defs and D.program_name(d['kind'],d['arity'],d['program'])==k
            assert list(dict.fromkeys(D.deps(d['program'])))==d['dependencies'] and all(x in defs for x in d['dependencies'])
            if d['kind']=='projection':check_projection(d,d['origin']);counts['projection_definitions']+=1
            else:
                o=d['origin'];assert len(o['fit'])>=2 and len(o['confirmation'])>=2
                assert not {str(z[0]) for z in o['fit']}&{str(z[0]) for z in o['confirmation']}
                verify_method(d,o,o['fit']+o['confirmation']);counts['method_definitions']+=1
            defs[k]=d
        elif kind=='projection_binding':
            k=e['name'];assert e['inherited']==(k in old)
            target=check_projection(defs[k],e);projection_targets[k].add(target)
        elif kind=='method_binding':
            k=e['name'];assert e['inherited']==(k in old)
            d=defs[k];fn,anchors=verify_method(d,e,e['checks'])
            target=R.decode(e['target']);assert target in projection_targets[e['projector']]
            assert D.execute(U.Meter(10000000),d['program'],(fn,target,*anchors),defs)==R.decode(e['value'])
            counts['method_bindings']+=1
            if k in old:counts['inherited_method_bindings']+=1
        elif kind=='observed':assert e['name'] in defs
        elif kind=='certified':assert r['status']=='certified' and e['proof']==r['proof'] and e['task']==r['task']
        else:raise AssertionError(kind)
    assert len(set(defs)-old)==r['new_definitions']
    return graph
def winner(r,w,legacy,defs,graph=None):
    if w is None:return
    p=r['winner'];m=U.Meter(10000000)
    if p['lane']=='relational':
        d=defs[p['method']];assert U.tupleize(p['program'])==d['program']
        f=U.tupleize(p['function']);assert f==D.call(p['projector'],*graph)
        assert D.execute(m,d['program'],(U.Closure(1,f),R.decode(p['target']),*(R.decode(x) for x in p['anchors'])),defs)==w
        counts['relational_winners']+=1
        if p['inherited']:counts['inherited_relational_winners']+=1
    else:
        assert U.run_program(m,U.tupleize(p['program']),tuple(R.decode(v) for v in p['ports']),legacy)==w
        counts['legacy_winners']+=1

def collection(r,td,rd,old,w):
    m=U.Meter(100000000);a=O.Arena(m);q=B.mission_task(a,tasks[r['record']]['mission'])
    g=U.Graph(a,m,B.freeze_params(a,q.args[0],a.value(q.args[1])))
    ports=CD.incidence(a,m,g)
    body=tasks[r['record']]['mission']['term'][2][2]
    observed=[];bindings=[]
    def term(path):
        z=body
        for i in path:z=z[2][i]
        return z
    def validate(d,o):
        rows=decode_rows(o['rows']);assert rows in observed
        ids=tuple(o['indices']);assert ids[:2]==(0,1) and len(set(ids))==len(ids)==d['ports']
        assert all(0<=i<len(ports) for i in ids)
        selected=tuple(ports[i] for i in ids);assert U.tupleize(o['ports'])==selected
        raw=CD.select(tuple(z[1:] for z in rows),ids)
        vs=tuple(CD.scalar_eval(m,d['scalar'],z,rd,td) for z in CD.equalized(raw));n=len(rows)
        assert CD.invariant(vs,n)
        target=R.decode(o['target']);ys=tuple(R.decode(y) for y in o['outputs'])
        assert target==vs[0] and ys==vs[2*n:]
        counts['collection_counterfactual_checks']+=len(vs)
        ds={**rd,**td}
        fn=CD.execute(m,d['program'],(tuple(U.Closure(1,p) for _,p in selected),),ds)
        xs=tuple(z[0] for z in rows)
        assert tuple(CD.invoke(m,fn,(x,),ds) for x in xs)==ys
        method=rd[o['method']];anchors=tuple(R.decode(x) for x in o['anchors']);k=len(anchors)
        assert method['kind']=='method' and method['arity']==k+2 and anchors==xs[:k] and k+4<=n
        for x,y in zip(xs[k:],ys[k:]):
            assert CD.execute(m,method['program'],(fn,y,*anchors),ds)==x
            counts['collection_method_checks']+=1
        result=CD.execute(m,method['program'],(fn,target,*anchors),ds)
        assert result==R.decode(o['value'])
        return result
    for e in r['events']:
        kind=e['kind']
        if kind=='collection_observed':
            assert e['problem']==r['record'] and U.tupleize(e['ports'])==ports
            rows=decode_rows(e['rows']);assert rows and len(set(z[0] for z in rows))==len(rows)
            if observed:assert rows[:len(observed[-1])]==observed[-1]
            for x,*vs in rows:
                assert tuple(val(term(path),x) for path,_ in ports)==tuple(vs)
            observed.append(rows);counts['collection_source_observations']+=len(rows)*len(ports)
        elif kind=='transformer_defined':
            k=e['name'];d=dict(e['definition']);d['scalar']=U.tupleize(d['scalar']);d['program']=U.tupleize(d['program'])
            assert k not in td and d['arity']==1 and d['kind']=='collection'
            assert CD.name(d['scalar'],d['ports'])==k and CD.transformer(d['scalar'])==d['program']
            assert list(dict.fromkeys(CD.refs(d['scalar'])))==list(d['dependencies'])
            assert all(n in rd or n in td for n in d['dependencies'])
            assert d['origin']['problem']==r['record'];validate(d,d['origin'])
            if any(n in td for n in d['dependencies']):counts['collection_composed_definitions']+=1
            td[k]=d;counts['collection_definitions']+=1
        elif kind=='transformer_binding':
            k=e['name'];assert e['problem']==r['record'] and e['inherited']==(k in old)
            v=validate(td[k],e);bindings.append((e,v));counts['collection_bindings']+=1
        elif kind=='transformer_observed':assert e['name'] in td
        elif kind=='certified':assert r['status']=='certified' and e['proof']==r['proof'] and e['task']==r['task'] and e['winner']==r['winner']
        else:raise AssertionError(kind)
    assert len(set(td)-old)==r['new_transformers']
    if w is not None and r['winner']['lane']=='collection':
        p=r['winner'];assert any(e['name']==p['transformer'] and v==w and all(e[k]==p[k] for k in ('indices','ports','target','anchors','method','value','inherited')) for e,v in bindings)
        assert p['inherited']==(p['transformer'] in old)
        counts['collection_winners']+=1
        if p['inherited']:counts['inherited_collection_winners']+=1

def adaptive(r,b,w,old_methods):
    rd,td,methods=b.rd.defs,b.defs,b.methods;old=set(td)
    old_local=set(methods)
    m=U.Meter(100000000);a=O.Arena(m);q=B.mission_task(a,tasks[r['record']]['mission'])
    g=U.Graph(a,m,B.freeze_params(a,q.args[0],a.value(q.args[1])))
    ports=CD.incidence(a,m,g);body=tasks[r['record']]['mission']['term'][2][2]
    observed=[];bindings=[]
    def term(path):
        z=body
        for i in path:z=z[2][i]
        return z
    def validate(d,o,external_method=None):
        rows=decode_rows(o['rows']);assert rows in observed
        ids=tuple(o['indices']);assert ids[:2]==(0,1) and len(set(ids))==len(ids)==d['ports']
        assert all(0<=i<len(ports) for i in ids)
        selected=tuple(ports[i] for i in ids);assert U.tupleize(o['ports'])==selected
        raw=CD.select(tuple(z[1:] for z in rows),ids)
        vs=tuple(CD.scalar_eval(m,d['scalar'],z,rd,td) for z in CD.equalized(raw));n=len(rows)
        assert CD.invariant(vs,n)
        target=R.decode(o['target']);ys=tuple(R.decode(y) for y in o['outputs'])
        assert target==vs[0] and ys==vs[2*n:]
        counts['adaptive_counterfactual_checks']+=len(vs)
        ds=b.all_defs()
        fn=CD.execute(m,d['program'],(tuple(U.Closure(1,p) for _,p in selected),),ds)
        xs=tuple(z[0] for z in rows);assert tuple(CD.invoke(m,fn,(x,),ds) for x in xs)==ys
        method=ds[o['method']] if external_method is None else external_method
        anchors=tuple(R.decode(x) for x in o['anchors']);k=len(anchors)
        assert method['kind'] in ('method','collection_method') and method['arity']==k+2 and anchors==xs[:k] and k+4<=n
        for x,y in zip(xs[k:],ys[k:]):
            assert CD.execute(m,method['program'],(fn,y,*anchors),ds)==x
            counts['adaptive_method_checks']+=1
        result=CD.execute(m,method['program'],(fn,target,*anchors),ds);assert result==R.decode(o['value'])
        return result,xs,ys,k
    for e in r['events']:
        kind=e['kind']
        if kind=='collection_observed':
            assert e['problem']==r['record'] and U.tupleize(e['ports'])==ports
            rows=decode_rows(e['rows']);assert rows and len(set(z[0] for z in rows))==len(rows)
            if observed:assert rows[:len(observed[-1])]==observed[-1]
            for x,*vs in rows:assert tuple(val(term(path),x) for path,_ in ports)==tuple(vs)
            observed.append(rows);counts['adaptive_source_observations']+=len(rows)*len(ports)
        elif kind=='collection_method_defined':
            k=e['name'];d=dict(e['definition']);d['program']=U.tupleize(d['program'])
            assert k not in methods and d['kind']=='collection_method'
            assert D.program_name(d['kind'],d['arity'],d['program'])==k
            assert list(dict.fromkeys(D.deps(d['program'])))==list(d['dependencies'])
            assert all(z in b.all_defs() for z in d['dependencies'])
            o=d['origin'];p=U.tupleize(o['scalar']);tp=U.tupleize(o['transformer_program'])
            assert tp==CD.transformer(p) and o['problem']==r['record'] and o['method']==k
            v,xs,ys,arity=validate(dict(scalar=p,program=tp,ports=len(o['indices'])),o,d)
            fit=decode_rows(o['fit']);confirm=decode_rows(o['confirmation'])
            assert len(fit)>=2 and len(confirm)==2 and not {x for x,_ in fit}&{x for x,_ in confirm}
            assert fit==tuple(zip(xs[arity:-2],ys[arity:-2])) and confirm==tuple(zip(xs[-2:],ys[-2:]))
            methods[k]=d;counts['adaptive_method_definitions']+=1
        elif kind=='transformer_defined':
            k=e['name'];d=dict(e['definition']);d['scalar']=U.tupleize(d['scalar']);d['program']=U.tupleize(d['program'])
            assert k not in td and d['arity']==1 and d['kind']=='collection'
            assert CD.name(d['scalar'],d['ports'])==k and CD.transformer(d['scalar'])==d['program']
            assert list(dict.fromkeys(CD.refs(d['scalar'])))==list(d['dependencies'])
            assert all(n in rd or n in td for n in d['dependencies'])
            assert d['origin']['problem']==r['record'];validate(d,d['origin'])
            if any(n in td for n in d['dependencies']):counts['adaptive_composed_definitions']+=1
            td[k]=d;counts['adaptive_transformer_definitions']+=1
        elif kind=='transformer_binding':
            k=e['name'];assert e['problem']==r['record'] and e['inherited']==(k in old)
            v,*_=validate(td[k],e);bindings.append((e,v));counts['adaptive_bindings']+=1
        elif kind=='proof_utility':
            assert e['checked'] is False and type(e['cost']) is int and 0<=e['cost']<=r['paid']
            v=R.decode(e['value']);assert v not in oracle[r['record']]['witnesses']
            assert any([z['name'],z['method']]==list(e['names']) and x==v for z,x in bindings)
            b.account(dict(transformer=e['names'][0],method=e['names'][1]),False,e['cost']);counts['adaptive_failed_root_credits']+=1
        elif kind=='certified':
            assert r['status']=='certified' and e['proof']==r['proof'] and e['task']==r['task'] and e['winner']==r['winner']
            p=e['winner'];assert 0<=e['utility_cost']<=r['paid']
            lane='structure' if p['lane']=='residual' else p['lane'];b.lane_wins[lane]+=1
            if p['lane']=='collection':b.account(p,True,e['utility_cost'])
        else:raise AssertionError(kind)
    assert len(set(td)-old)==r['new_transformers'] and len(set(methods)-old_local)==r['new_methods']
    if w is not None and r['winner']['lane']=='collection':
        p=r['winner'];assert any(e['name']==p['transformer'] and v==w and all(e[k]==p[k] for k in ('indices','ports','target','anchors','method','value','inherited')) for e,v in bindings)
        assert p['inherited']==(p['transformer'] in old)
        assert p['method_inherited']==(p['method'] in old_methods)
        counts['adaptive_collection_winners']+=1
        if p['inherited']:counts['adaptive_inherited_transformer_winners']+=1
        if p['method'] in methods:
            counts['adaptive_acquired_method_winners']+=1
            if p['method_inherited']:counts['adaptive_inherited_acquired_method_winners']+=1

def record(r,b,is_adaptive=False):
    assert r['paid']<=r['cap'];w=root(r);d=b.rd.defs;l=b.rd.legacy.defs
    old_methods={k for k,d in b.all_defs().items() if d['kind'] in ('method','collection_method')} if is_adaptive else set()
    legacy_events(r['legacy_events'],l,set(l))
    g=check_rd(dict(r,events=r['rd_events']),d,set(d))
    if is_adaptive:adaptive(r,b,w,old_methods)
    else:collection(r,b.defs,d,set(b.defs),w)
    if w is None or r['winner']['lane']!='collection':winner(r,w,l,d,g)

def compare(b,expected,adaptive=False):
    got=b.snapshot()
    assert U.canon(got['definitions'])==U.canon(expected['definitions'])
    assert U.canon(got['rd']['definitions'])==U.canon(expected['rd']['definitions'])
    assert U.canon(got['rd']['legacy']['definitions'])==U.canon(expected['rd']['legacy']['definitions'])
    if adaptive:
        assert U.canon(got['methods'])==U.canon(expected['methods'])
        assert U.canon(got['utility'])==U.canon(expected['utility'])
        assert U.canon(got['lane_wins'])==U.canon(expected['lane_wins'])
def seed(which):
    b=AC.import_book(prior) if which else CD.import_book(prior)
    if which:b.lane_wins.update(history)
    return b
def remove_methods(b):
    removed=set(b.methods)
    b.methods={};b.rd.defs={k:d for k,d in b.rd.defs.items() if d['kind']!='method'}
    b.rd.stats=collections.Counter({k:v for k,v in b.rd.stats.items() if k[0] in b.rd.defs})
    b.utility=collections.Counter({k:v for k,v in b.utility.items() if k[0] not in removed})
    return b
base=read('cp68.json');new=read('cp69.json')
for is_adaptive,x in [(False,base),(True,new)]:
    b=seed(is_adaptive)
    for r in x['training']:record(r,b,is_adaptive)
    compare(b,x['training_book'],is_adaptive)
    for r in x['results']:
        clone=AC.import_book if is_adaptive else CD.import_book
        z=seed(is_adaptive) if r['mode']=='seed_only' else clone(x['training_book'])
        record(r,z,is_adaptive)
b=remove_methods(AC.import_book(prior));b.utility.clear();b.lane_wins.clear()
assert U.canon(b.snapshot())==U.canon(new['method_initial_book'])
for r in new['method_training']:record(r,b,True)
compare(b,new['method_training_book'],True)
for r in new['method_results']:
    z=AC.import_book(new['method_initial_book'] if r['mode']=='method_seed_only' else new['method_training_book'])
    if r['mode']=='methods_removed':remove_methods(z)
    record(r,z,True)

def group(rows):
    s={}
    for cap,mode in sorted({(r['cap'],r['mode']) for r in rows}):
        rs=[r for r in rows if r['cap']==cap and r['mode']==mode];ws=[r for r in rs if r['status']=='certified']
        s.setdefault(str(cap),{})[mode]=dict(total=len(rs),proofs=len(ws),paid=sum(r['paid'] for r in rs),solved=[r['record'] for r in ws],
            inherited_transformers=sum(bool(r['winner'].get('inherited')) and r['winner']['lane']=='collection' for r in ws),
            inherited_collection_methods=sum(bool(r['winner'].get('method_inherited')) and r['winner'].get('method') in new['method_training_book']['methods'] for r in ws))
    return s
s=dict(counts=dict(counts),false_positive=0,
       main=dict(CP68=group(base['results']),CP69=group(new['results'])),
       method_isolation=group(new['method_results']),training={},
       acquired_methods={k:d['program'] for k,d in new['method_training_book']['methods'].items()},
       reproduced={x:sha(P/f'cp{x}.json') for x in ('68','69')})
for k,rs in [('CP68',base['training']),('CP69',new['training']),('method_isolation',new['method_training'])]:
    s['training'][k]=dict(proofs=sum(r['status']=='certified' for r in rs),paid=sum(r['paid'] for r in rs),new_methods=sum(r.get('new_methods',0) for r in rs))
for cap in freeze['test_caps']:
    ca=str(cap);s['main']['CP69'][ca]['experienced_only_vs_cp68']=sorted(set(s['main']['CP69'][ca]['experienced']['solved'])-set(s['main']['CP68'][ca]['experienced']['solved']))
    s['main']['CP69'][ca]['lost_vs_cp68']=sorted(set(s['main']['CP68'][ca]['experienced']['solved'])-set(s['main']['CP69'][ca]['experienced']['solved']))
for cap in freeze['method_caps']:
    v=s['method_isolation'][str(cap)];v['learned_only']=sorted(set(v['method_experienced']['solved'])-set(v['methods_removed']['solved']))
rows=[]
for arm,xx in [('CP68',base),('CP69',new)]:
    for r in xx['training']+xx['results']+xx.get('method_training',[])+xx.get('method_results',[]):
        rows.append(dict(arm=arm,id=r['record'],mode=r['mode'],cap=r['cap'],paid=r['paid'],status=r['status'],family=oracle[r['record']]['family'],truth=oracle[r['record']]['truth'],lane=r.get('winner',{}).get('lane'),method=r.get('winner',{}).get('method'),inherited_method=r.get('winner',{}).get('method_inherited')))
s['rows']=rows
(P/'audit.json').write_text(json.dumps(s,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in s.items() if k!='rows'},indent=2))
