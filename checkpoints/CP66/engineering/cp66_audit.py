"""Independent original-claim proof replay, exact Fraction oracle and
content-addressed program lineage. Run after frozen candidate finishes.
"""
import hashlib,json,collections,operator,sys
from fractions import Fraction
from pathlib import Path
from psolve import universal_discovery as U,base_objects as O,base_engine as B,reasoning as R,scoped_proof as C,proof_rules as Q
from cp66_draw import val
P=Path(sys.argv[1])
read=lambda name:json.loads((P/name).read_text())
source=read('freeze.json'); draw=read('draw.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'freeze.json')==draw['source_manifest']
assert sha(P/'input.json')==draw['input'] and sha(P/'oracle.json')==draw['oracle']
for name,h in source['candidate'].items():assert sha(P/'source'/name)==h,name
for name,h in source['engineering'].items():assert sha(P/'engineering'/name)==h,name
for name,h in source['baseline'].items():assert sha(Path('cp65-learned/stage/source')/name)==h,name
assert sha(P/'cp65_config.json')==source['baseline_config']
assert sha(P/'discovery.json')==sha(P/'discovery_reproduced.json')
tasks={q['id']:q for q in read('input.json')};oracle={q['id']:q for q in read('oracle.json')}
# Recompute finite mathematical truth directly from the encoded input using
# independent exact Fraction arithmetic, not the kernel or candidate library.
for key,q in tasks.items():
    _,domain,body=q['mission']['term'][2];lo,hi=(x[2][0][1] for x in domain[2]);ws=[]
    for w in range(lo,hi+1):
        try:
            if val(body,w):ws.append(w)
        except ZeroDivisionError:pass
    assert ws==oracle[key]['witnesses'] and bool(ws)==oracle[key]['truth'],key

counts=collections.Counter();operators={'term/add':operator.add,'term/sub':operator.sub,'term/mul':operator.mul,'term/div':operator.truediv}
def calc(a,n):
    if n.op=='term/const':return Fraction(Q.literal(a,n))
    return operators[n.op](*(calc(a,x) for x in n.args))
def check_root(r):
    assert r['paid']==sum(r['ledger'].values()),r['record']
    assert r['status']!='certified' or oracle[r['record']]['truth']
    if r['status']!='certified':return
    m=U.Meter(10000000);a=O.Arena(m)
    task=B.mission_task(a,tasks[r['record']]['mission'])
    original=C.task(a,B.freeze_params(a,task.args[0],a.value(task.args[1])))
    t=a.unpack(r['task']);p=a.unpack(r['proof']);assert t is original
    assert C.replay(a,m,t,p)
    rule,pl,_=C.proof_parts(a,t,p);assert rule.atom=='exists-intro'
    w=calc(a,pl.args[0]);assert w.denominator==1 and int(w) in oracle[r['record']]['witnesses']
    counts['root_proofs']+=1
    return int(w)

def check_segment(shape,rows):
    assert len(shape)==len(rows)
    prev=None;args=[]
    m=U.Meter(10000000);a=O.Arena(m)
    for (head,holes),row in zip(shape,rows):
        target,*closed=(R.decode(x) for x in row['params']);v=R.decode(row['value'])
        if prev is None:args.append(target)
        else:assert target==prev
        args.extend(closed);prev=v
        j=iter(closed);vs=tuple(v if i in holes else next(j) for i in range(len(holes)+len(closed)))
        g=a.call('term/eq',a.call('term/'+head,*(Q.const(a,x) for x in vs)),Q.const(a,target))
        t=a.unpack(row['task']);p=a.unpack(row['proof']);assert t is C.task(a,g)
        assert C.replay(a,m,t,p)
        counts['local_proofs']+=1
    return tuple(args),prev

def audit_new(r,defs,known):
    w=check_root(r)
    for e in r['events']:
        if e['kind']=='defined':
            k=e['name'];d=U.tupleize(e['definition']['program']);sh=U.tupleize(e['definition']['shape']);row=dict(e['definition'],shape=sh,program=d)
            assert k not in defs and hashlib.sha256(U.canon((sh,row['arity'],d))).hexdigest()==k
            deps=tuple(dict.fromkeys(U.dependencies(d)));assert list(deps)==row['dependencies'] and all(x in defs for x in deps)
            params,value=check_segment(sh,row['origin']['checks'])
            assert params==tuple(R.decode(x) for x in row['origin']['params']) and value==R.decode(row['origin']['value'])
            m=U.Meter(10000000);assert U.run_program(m,d,params,defs)==value
            defs[k]=row;counts['definitions']+=1
            if deps:counts['composed_definitions']+=1
            if r['status']!='certified':counts['partial_definitions_on_unsolved_roots']+=1
            if any(len(defs[x]['shape'])>1 for x in deps):counts['nested_macro_definitions']+=1
        elif e['kind']=='checked_segment':
            k=e['program'];assert k in defs
            d=defs[k];params,value=check_segment(d['shape'],e['checks']);m=U.Meter(10000000)
            assert U.run_program(m,d['program'],params,defs)==value
            assert e['end']-e['start']==len(d['shape']) and e['inherited']==(k in known)
            if e['inherited']:
                counts['inherited_segments']+=1
                if r['status']=='certified':counts['inherited_segments_in_certified_runs']+=1
                if len(d['shape'])>1:counts['inherited_macro_segments']+=1
        elif e['kind']=='call_observation':assert e['name'] in defs
        elif e['kind']=='certified':assert r['status']=='certified' and e['task']==r['task'] and e['proof']==r['proof']
        else:raise ValueError(e['kind'])
    assert len(set(defs)-known)==r['new_definitions']
    if w is not None:
        p=r['winner'];m=U.Meter(10000000)
        assert U.run_program(m,U.tupleize(p['program']),tuple(R.decode(x) for x in p['ports']),defs)==w
        assert all(x in defs for x in p['components'])
        counts['winner_programs_reproduced']+=1

d=read('discovery.json');b=read('cp65_isolated.json')
defs={}
for r in d['training']:audit_new(r,defs,set(defs))
assert U.canon(defs)==U.canon(d['training_book']['definitions'])
for r in d['results']:
    inherited=dict(defs) if r['mode']=='experienced' else {}
    audit_new(r,inherited,set(inherited))
for r in b['training']+b['results']:check_root(r)
allrows=d['results']+b['results']
summary={'counts':dict(counts),'exact_candidate_replay_sha256':sha(P/'discovery.json'),'training':{},'test':{},'negative_false_positives':0}
for mode,rs in [('new',d['training']),('CP65',b['training'])]:
    summary['training'][mode]={'certified':sum(r['status']=='certified' for r in rs),'paid':sum(r['paid'] for r in rs),'total':len(rs)}
for cap in source['test_caps']:
    summary['test'][str(cap)]={}
    for mode in ('CP65','cold','experienced'):
        rs=[r for r in allrows if r['cap']==cap and r['mode']==mode];assert len(rs)==12
        summary['test'][str(cap)][mode]=dict(outcomes=dict(collections.Counter(r['status'] for r in rs)),paid=sum(r['paid'] for r in rs),solved_paid=sum(r['paid'] for r in rs if r['status']=='certified'),solved=[r['record'] for r in rs if r['status']=='certified'],unique_positive=[r['record'] for r in rs if r['status']=='certified' and oracle[r['record']]['truth'] and not any(s['record']==r['record'] and s['cap']==cap and s['mode']!=mode and s['status']=='certified' for s in allrows)])
summary['training_definitions']=len(defs)
summary['training_composed_definitions']=sum(bool(x['dependencies']) for x in defs.values())
summary['training_nested_macro_definitions']=sum(any(len(defs[k]['shape'])>1 for k in x['dependencies']) for x in defs.values())
summary['rows']=[dict(id=r['record'],cap=r['cap'],mode=r['mode'],status=r['status'],paid=r['paid'],truth=oracle[r['record']]['truth'],depth=oracle[r['record']]['depth'],branch=oracle[r['record']]['branch']) for r in allrows]
(P/'audit.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='rows'},indent=2))
