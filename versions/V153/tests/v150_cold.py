"""Bounded live pre-acquisition screening on retained actual lanes.
No V148 name in the initially untrained population. Frozen old timing is
only a cost estimate; candidate expression labels come from the live trace.
"""
from v150_experiment import *
from collections import defaultdict
from psolve import task_opportunities as O,task_names as N,task_capabilities as K
from v147_experiment import make_contexts,library
from v148_diagnostics import exhaustive

def screen(r,f,estimate,horizon):
    start=time.process_time_ns()
    seqs=O.slices(dict(events=r.pop.events,proofs=r.proof_requests,checked=r.checked))
    profiles=[O.disjoint_savings(q,f['fusion_window'],f['screen_min_group']) for q in seqs]
    savings=sum(x['savings'] for x in profiles);groups=sum(x['groups'] for x in profiles)
    rate=estimate['ns_per_saved_event'];prior=estimate['acquisition_cpu_ns']
    rows=tuple((h,savings*rate*h-prior,groups) for h in f['horizons'])
    x=T.var('_screen');q=T.setof(x,T.param('_screen_rows'),(x[1]>0)&(x[2]>0))
    p=Q.Population(K.Capabilities(f,{}).handlers(),8,1,8)
    t=p.submit(Q.descriptor('term',q,env={'_screen_rows':rows}));p.step(t)
    admitted=p.records[t].public;assert admitted==frozenset(x for x in rows if x[1]>0 and x[2]>0)
    # No objective windows, synthesis or naming before admission.
    rec=dict(spent=r.spent,savings=savings,groups=groups,forecast=rows,admit=any(x[0]==horizon for x in admitted),selection=R.encode(admitted),events=p.events,screen_cpu_ns=time.process_time_ns()-start)
    return rec,seqs
def learn(seqs,f):
    start=time.process_time_ns();examples=set()
    for seq in seqs:
        for fr in O.observations(seq,f['fusion_window']):
            for view,x in O.classes(fr):
                if view=='leading':examples.add(x)
    examples=sorted(examples,key=lambda a:A.canonical(R.encode(a)));sample=O.samples(examples,f['training_sample_cap'])
    result=N.synthesize(sample,examples,f['search_cost_cap'],f['search_trial_cap'])
    name=None;validation=None;why='no_match'
    if result['expression'] is not None and result['cost']>=2:
        proposal=N.make_name(R.decode(result['expression']),['live_screen'])
        try:validation=exhaustive(proposal,f['order_diagnostic_max'])
        except AssertionError:why='independent_validation_failed'
        else:name=proposal;why='validated'
    elif result['expression'] is not None:why='already_elementary'
    return dict(examples=len(examples),samples=len(sample),search=result,name=name,validation=validation,disposition=why,acquisition_cpu_ns=time.process_time_ns()-start)
def main():
    f=frozen();policy,_=fixed();tag=sys.argv[1];horizon=int(sys.argv[2]);g=next(g for g in f['groups'] if g['tag']==tag)
    f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')};old=read(ROOT/(tag+'_atomic.json'))
    p=ROOT/(tag+'_cold_'+str(horizon)+'.json')
    cs=make_contexts(group,f);inactive={**policy,'view':None,'name':None,'horizon':horizon}
    r=S.SharedLanePopulation(cs,tuple(f['arms']),f,library(),'round_robin',inactive,None)
    start=time.process_time_ns();screens=[];learned=[];phases=[];continuations=None;attempted=False
    for i,(cap,force) in enumerate(((f['screen_trials'],False),(f['cap'],False),(f['resume_cap'],True))):
        stop=r.advance(cap,force=force);phases.append((r.spent,stop,r.best))
        if i==0:continuations={k:r.pop.records[k].continuation for k in r.ids if r.pop.records[k].continuation is not None}
        if i<2 and not attempted:
            s,seqs=screen(r,f,policy['forecast'],horizon);screens.append(s)
            if s['admit']:
                attempted=True;z=learn(seqs,f);learned.append(z)
                if z['name'] is not None:r.activate({**policy,'view':'leading','name':z['name'],'horizon':horizon})
    assert all(r.pop.records[k].continuation is v for k,v in continuations.items())
    assert r.spent==old['phases'][-1]['spent']
    for k,val in (('steps',r.steps),('proofs',r.proof_requests),('checked',r.checked)):assert A.canonical(old[k])==A.canonical(val),k
    for i,(spent,stop,best) in enumerate(phases):assert (spent,stop,best)==(old['phases'][i]['spent'],old['phases'][i]['stop'],old['phases'][i]['best'])
    def dec(x):return [{k:v for k,v in q.items() if k!='task'} for q in x]
    assert A.canonical(dec(r.decisions))==A.canonical(dec(old['decisions']))
    out=dict(group=group,horizon=horizon,screens=screens,learning=learned,active=r.active,phases=phases,events=r.pop.events,
             fusions=r.fusions,gates=r.gates,work=r.cap.store.report(),graph_and_screen_cpu_ns=time.process_time_ns()-start)
    print(tag,horizon,'screens',[(x['spent'],x['groups'],x['savings'],x['admit']) for x in screens],'synthesis attempts',len(learned),
          'learned',[(x['search'].get('cost'),x['disposition']) for x in learned],'active',r.active,'events',len(r.pop.events),'cpu',round(out['graph_and_screen_cpu_ns']/1e9,3),flush=True)
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(p)));print('exact cold screen replay')
    else:save(p,out)
if __name__=='__main__':main()
