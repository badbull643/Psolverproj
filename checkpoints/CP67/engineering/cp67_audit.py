"""Post-run audit of frozen source, original root and local proofs, observation
lineage and higher-order program re-execution. Exact finite oracle independent
of the solver is computed from original literal inputs.
"""
import json,hashlib,sys,collections
from pathlib import Path
from fractions import Fraction
from psolve import relational_discovery as D,universal_discovery as U
from psolve import base_objects as O,base_engine as B,reasoning as R,scoped_proof as C,proof_rules as Q
from cp67_draw import val
P=Path(sys.argv[1]);read=lambda n:json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=read('freeze.json');draw=read('draw.json')
assert sha(P/'freeze.json')==draw['freeze'] and sha(P/'input.json')==draw['input'] and sha(P/'oracle.json')==draw['oracle']
for n,h in freeze['candidate'].items():assert sha(P/'source'/n)==h,n
for n,h in freeze['engineering'].items():assert sha(P/'engineering'/n)==h,n
for n,h in freeze['baseline'].items():assert sha(Path('cp66_experiment/source')/n)==h,n
for x in ('66','67'):assert sha(P/f'cp{x}.json')==sha(P/f'cp{x}_reproduced.json')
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

base=read('cp66.json');new=read('cp67.json')
legacy={}
for r in base['training']:
    w=root(r);legacy_events(r['events'],legacy,set(legacy));winner(r,w,legacy,{})
assert U.canon(legacy)==U.canon(base['training_book']['definitions'])
for r in base['results']:
    d=dict(legacy);w=root(r);legacy_events(r['events'],d,set(d));winner(r,w,d,{})
defs={};legacy={}
for r in new['training']:
    w=root(r);legacy_events(r['legacy_events'],legacy,set(legacy));g=check_rd(r,defs,set(defs));winner(r,w,legacy,defs,g)
assert U.canon(defs)==U.canon(new['training_book']['definitions'])
assert U.canon(legacy)==U.canon(new['training_book']['legacy']['definitions'])
for r in new['results']:
    if r['mode']=='cold':d={};l={}
    elif r['mode']=='experienced':d=dict(defs);l=dict(legacy)
    else:d={k:v for k,v in defs.items() if v['kind']!='method'};l=dict(legacy)
    w=root(r);legacy_events(r['legacy_events'],l,set(l));g=check_rd(r,d,set(d));winner(r,w,l,d,g)

allrows=base['results']+new['results']
s=dict(counts=dict(counts),training={},test={},training_method_names=[k for k,d in defs.items() if d['kind']=='method'],training_projection_names=[k for k,d in defs.items() if d['kind']=='projection'],
       false_positive=0,reproduced={x:sha(P/f'cp{x}.json') for x in ('66','67')})
for name,x in [('CP66',base),('CP67',new)]:
    s['training'][name]=dict(proofs=sum(r['status']=='certified' for r in x['training']),paid=sum(r['paid'] for r in x['training']))
for cap in freeze['test_caps']:
    s['test'][str(cap)]={}
    for mode in sorted({r['mode'] for r in allrows if r['cap']==cap}):
        rs=[r for r in allrows if r['mode']==mode and r['cap']==cap];assert len(rs)==16
        s['test'][str(cap)][mode]=dict(proofs=sum(r['status']=='certified' for r in rs),paid=sum(r['paid'] for r in rs),solved_paid=sum(r['paid'] for r in rs if r['status']=='certified'),solved=[r['record'] for r in rs if r['status']=='certified'])
    e=set(s['test'][str(cap)]['experienced']['solved']);c=set(s['test'][str(cap)]['cold']['solved']);b=set(s['test'][str(cap)]['CP66']['solved'])
    s['test'][str(cap)]['learned_not_cold']=sorted(e-c)
    s['test'][str(cap)]['experienced_not_cp66']=sorted(e-b)
    if 'methods_removed' in s['test'][str(cap)]:
        s['test'][str(cap)]['learned_not_ablated']=sorted(e-set(s['test'][str(cap)]['methods_removed']['solved']))
s['rows']=[dict(id=r['record'],mode=r['mode'],cap=r['cap'],paid=r['paid'],status=r['status'],family=oracle[r['record']]['family'],truth=oracle[r['record']]['truth'],lane=r.get('winner',{}).get('lane'),inherited=r.get('winner',{}).get('inherited')) for r in allrows]
(P/'audit.json').write_text(json.dumps(s,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in s.items() if k!='rows'},indent=2))
