"""Post-run audit: independent certificate replay, measured preference
rederivation, finite policy optimality, and optional complete prefix replay.
Does not modify the frozen experiment, acquired rule, or original raw output.
"""
import itertools,json,sys
from pathlib import Path
from psolve import outcome_learning as O,preference_learning as L,evidence_allocation as E,recursive_bounds as D,terms as T,bound_composition as B,reasoning as R
from v164_experiment import PROTOCOL,input_case,inherited_name,run_arm,ROOT
from v163_experiment import cap

def read(k):return json.loads((ROOT/(k+'.json')).read_text())
def audit_root(z,data,name):
    g,es,origin,_,_=data;cer=z['certificate'];assert E.verify(len(g),es,cer)==z['verified']
    if origin:
        t,p=origin;w=frozenset(x for i,x in enumerate(g) if cer['witness']['mask']>>i&1)
        assert T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:w}))
    keys=L.read_name(name)[2];forced=[]
    for j,d in enumerate(z['stats']['decisions']):
        assert d['policy']==name['name']
        if d.get('forced'):forced.append((j,d['chosen'],d['task']));assert d['chosen'] in {r[0] for r in d['rows']}
        else:assert min(d['rows'],key=lambda r:L.key_for(keys,r))[0]==d['chosen']
    if z['intervened'] is None:assert not forced
    else:
        f=z['intervened'];assert forced==[(f['index'],f['chosen'],f['task'])]
        assert f['prefix_choices']==[d['chosen'] for d in z['stats']['decisions'][:f['index']]]
    assert 0<=z['paid']<=PROTOCOL['work_cap']
    return len(z['stats']['decisions'])

def replay_same(x,y):
    # Exact mathematical outcomes and recorded deterministic decision state,
    # not CPU and wall time. Reproduce original complete certificate content.
    for k in ('verified','paid','nodes','case_binding','certificate','checkpoints','intervened'):
        assert B.canonical(x[k])==B.canonical(y[k]),k
    assert x['stats']['decisions']==y['stats']['decisions']

def main(prefix=False):
    from time import monotonic
    start=monotonic();m=read('measured_preferences');a=read('acquisition');s=read('summary');name=inherited_name();learned=read('frozen_policy')
    assert a['name']==learned==s['acquisition']['name'];old_keys=L.read_name(name)[2];keys=L.read_name(learned)[2]
    labels=[];ties=[];count=0;certs=0;replayed=0;replay_paid=0;replay_external=0
    for label in PROTOCOL['training']:
        d=input_case(label);base=read(label+'_baseline');count+=audit_root(base,d,name);certs+=1
        if prefix:
            fresh,_=run_arm(label,d,name,capture=PROTOCOL['prefix_capture']);replay_same(base,fresh);replayed+=1;replay_paid+=fresh['paid'];replay_external+=fresh['external_replay_proxy']
        assert base['checkpoints']==[g['checkpoint'] for g in m['training'][label]['groups']]
        for group in m['training'][label]['groups']:
            f=group['checkpoint'];assert f['chosen']==base['stats']['decisions'][f['index']]['chosen']
            alts=[]
            for path in group['alternatives']:
                z=read(path);count+=audit_root(z,d,name);certs+=1;alts.append(z)
                if prefix:
                    fresh,_=run_arm(label,d,name,intervention=dict(f,forced=z['intervened']['chosen']));replay_same(z,fresh);replayed+=1;replay_paid+=fresh['paid'];replay_external+=fresh['external_replay_proxy']
            ls,ts=O.labels(f,base,alts);assert ls==group['labels'] and ts==group['ties'];labels+=ls;ties+=ts
    assert labels==m['labels'] and ties==m['ties'];pairs=O.validate_labels(labels)
    exprs=tuple(L.grammar(4,(2,)));assert len(a['component_evidence'])==len(exprs)
    eventids={e['id'] for e in a['task_events']}
    for e,z in zip(exprs,a['component_evidence']):
        assert R.decode(z['expression'])==e and z['task'] in eventids
        assert z['signs']==[(L.literal(e,x)>L.literal(e,y))-(L.literal(e,x)<L.literal(e,y)) for x,y,_,_ in pairs]
    def rk(i,j):
        es=(exprs[i],) if j<0 else (exprs[i],exprs[j]);return (*O.loss(es,pairs),sum(L.complexity(e) for e in es),i,j)
    score=min(rk(i,j) for i in range(len(exprs)) for j in (-1,*range(len(exprs))) if i!=j)
    assert list(score)==a['score'] and a['task'] in eventids
    i,j=score[-2:];assert keys==((exprs[i],) if j<0 else (exprs[i],exprs[j]))
    assert list(O.loss(keys,pairs))==s['empirical_loss']['V164'] and list(O.loss(old_keys,pairs))==s['empirical_loss']['V163']
    for label in PROTOCOL['transfer']:
        if label=='source_cap2':
            for arm,n in [('V164',learned),('V163',name)]:
                z=read(label+'_'+arm);c=z['certificate'];assert z['verified']=={'upper':D.Verifier().verify_source(cap(),{'N':2},c).root_upper if c else None}
                if c:certs+=1
                for d in z['stats']['decisions']:
                    assert min(d['rows'],key=lambda r:L.key_for(L.read_name(n)[2],r))[0]==d['chosen'];count+=1
            continue
        data=input_case(label)
        for arm,n in [('V164',learned),('V163',name)]:
            z=read(label+'_'+arm);count+=audit_root(z,data,n);certs+=1
    # Post-run diagnostic, not new training or solver experiment: retain
    # semantics of actual offers, bijectively rename only the ID tokens.
    rows=read('source_cap2_V164')['stats']['decisions'][0]['rows'];ids=[r[0] for r in rows];assert len(ids)==2
    rename=dict(zip(ids,reversed(ids)));inverse={v:k for k,v in rename.items()};newrows=[(rename[r[0]],*r[1:]) for r in rows]
    def selected(ks):return min(rows,key=lambda r:L.key_for(ks,r))[0],inverse[min(newrows,key=lambda r:L.key_for(ks,r))[0]]
    diagnostic=dict(original_rows=rows,renamed_rows=newrows,original_action_and_renamed_action={'V163':selected(old_keys),'V164':selected(keys)})
    assert diagnostic['original_action_and_renamed_action']['V164'][0]!=diagnostic['original_action_and_renamed_action']['V164'][1]
    assert diagnostic['original_action_and_renamed_action']['V163'][0]==diagnostic['original_action_and_renamed_action']['V163'][1]
    out=dict(checked_certificates=certs,checked_decisions=count,strict_labels=len(labels),ties=len(ties),composed_candidates=a['candidates'],
             prefix_replayed_runs=replayed,prefix_replay_proxy=replay_paid,prefix_replay_external_proxy=replay_external,
             postrun_renaming=diagnostic,wall_seconds=monotonic()-start)
    print(json.dumps(out,indent=1,sort_keys=True));(ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main('--prefix-replay' in sys.argv)
