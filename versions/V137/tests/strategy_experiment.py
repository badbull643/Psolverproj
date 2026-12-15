"""Frozen context strategy learning experiment; distinct train/validation/transfer."""
import json,hashlib
from pathlib import Path
from dataclasses import replace
from psolve import strategy as Q,agenda as A,definitions as D,terms as T,reasoning as R,obligations as O,proofopt as P
from test_planning import ctx,libraries,definition
from test_agenda import grammar,transitivity
from test_procedures import upper_source
ROOT=Path('runs/v133_development')
FIXTURE=Path('tests/fixtures/v133_adaptive_strategy.json')

def base(f):
    scale,sign,trade,upper=libraries()
    a,b,c=map(D.hole,range(3));bridge=definition(D.Contract((D.named(0,a<=b),b<=c),(a<=c,)))
    learned=D.Library.from_data(json.loads(Path(f['seed_library']).read_text())).definitions
    ds=tuple({q.name:q for q in (scale,sign,transitivity(),bridge,upper,*learned)}.values())
    return replace(grammar(ds),plan_direct=True,context_dispatch=True),tuple(q.name for q in learned)

def task(family,partition):
    name=family+'_'+partition;a,b,c,h,d,e=tuple(T.var(name+'_'+s) for s in 'abchde')
    left=T.named(name+'_left',a<=b);right=T.named(name+'_right',b<=c);t=a<=c;positive=True
    if family=='raw_chain':ps=(a<=b,b<=c)
    elif family=='raw_equation':ps=(a==b+1,b==c);t=a==c+1
    elif family=='named_leaf':ps=(left,);t=a<=b
    elif family=='named_chain':ps=(left,right)
    elif family=='scaled_chain':ps=(left,right,0<=h);t=h*a<=h*c
    elif family=='mixed_guard':ps=(a<=b,T.named(name+'_positive',1<=h));t=h*a<=h*b
    elif family=='wrong_middle':ps=(left,T.named(name+'_wrong',h<=c));positive=False
    elif family=='missing_sort':return Q.Task(name,O.FactContext((left,right)),(t,),False)
    elif family=='quantified_leaf':
        bound=17+ord(partition[0])%13
        co=upper_source(bound,2,(name+'_set',name+'_element'),name+'_bound')
        return Q.Task(name,co,(T.var(co.element)<=bound,))
    elif family=='conjunction_leaf':ps=(T.named(name+'_both',(a<=b)&(b<=c)),);t=a<=b
    elif family=='long_raw_chain':ps=(a<=b,b<=c,c<=d,d<=e);t=a<=e
    elif family=='nested_named_chain':ps=(T.named(name+'_outer',left),T.named(name+'_outside',right))
    elif family=='late_guard':ps=(a<=b,T.named(name+'_outer',T.named(name+'_positive',1<=h)));t=h*a<=h*b
    elif family=='unseen_boolean_root':ps=(T.wrap(True),left);t=a<=b
    elif family=='joint_shared':
        ps=(T.named(name+'_guard',0<=h),a<=b,c<=d);ts=(h*a<=h*b,h*c<=h*d)
        return Q.Task(name,ctx(ps,ts),ts)
    else:raise ValueError(family)
    return Q.Task(name,ctx(ps,(t,)),(t,),positive)

def tasks(f,part):
    return tuple(task(n,p) for n in f['families'] for p in f['partitions'][part])

def main():
    f=json.loads(FIXTURE.read_text());digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    assert tuple(f['strategies'])==Q.MODES and tuple(f['feature_maps'])==Q.FEATURES
    g,optional=base(f);lim=A.Limits(**f['limits']);tr=tasks(f,'train');val=tasks(f,'validation')
    data=Q.descriptor(g,optional,tr,val,lim);r=Q.select(data);Q.verify(data,r)
    for row in r['records']:
        m=row['validation'];print(row['name'],row['policy']['default'],len(row['policy']['routes']),m['covered'],m['negative_open'],m['charged_probes'],m['fallbacks'],flush=True)
    assert r['selected'];p=r['selected']['policy'];print('winner',r['selected']['name'],p,flush=True)
    # Complete the fit and validation selection before even constructing transfer tasks.
    fresh=tasks(f,'transfer')+tuple(task(n,'X') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    ev=[]
    for t in fresh:
        modes={m:Q.run_mode(t,g,m,optional,lim) for m in Q.MODES}
        learned=Q.run(t,g,p,lim);Q.verify_run(t,g,p,lim,learned)
        ev.append(dict(task=t.to_data(),modes=modes,adaptive=learned))
        print('transfer',t.name,learned['preferred'],learned['status'],learned['resources']['attempts'],Q.metrics([learned])['charged_probes'],flush=True)
    # Direct-only pilot cannot establish a named transitivity proof; fallback must
    # reach original library even after pilot's exhaustive reduced-grammar miss.
    t=task('named_chain','fallback_control');forced=Q.make_policy(g,optional,default='direct');control=Q.run(t,g,forced,lim)
    assert len(control['attempts'])==2 and control['bundle'] is not None
    Q.verify_run(t,g,forced,lim,control)
    out=dict(fixture_sha256=digest,descriptor=data,report=r,transfer=ev,forced_fallback=dict(policy=forced,task=t.to_data(),result=control))
    (ROOT/'strategy_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'adaptive_policy.json').write_text(json.dumps(p,indent=2))
    (ROOT/'adaptive_grammar.json').write_text(json.dumps(replace(g,adaptive_policy=Q.canonical(p)).to_data(),indent=2))
    print('transfer metrics',json.dumps({**{m:Q.metrics([a['modes'][m] for a in ev]) for m in Q.MODES},'adaptive':Q.metrics([a['adaptive'] for a in ev])}),flush=True)
if __name__=='__main__':main()
