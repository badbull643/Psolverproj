"""V163 exposed development experiment: acquire policy from actual V162 traces.
No new mathematical operation, no target answers, no blind evaluation claim.
Direct literal projection is the same checked V139 operation in both arms.
"""
import json, random, time, sys
from pathlib import Path
from collections import Counter
from psolve import (terms as T, reasoning as R, projection as P,
    bound_composition as B, costed_bounds as C, recursive_bounds as D,
    evidence_allocation as E, preference_learning as L,
    task_population as Q, task_capabilities as K, proof_first as PF)

ROOT=Path('runs/v163_development')
PROTOCOL=dict(training=['grid6','interval29','random160'],transfer=['grid7','cap3','coupled35','random161','random162','source_cap2'],
    work_cap=192000,search_cap=3000,local_limit=1000,quantum=256,candidate_cap=4,
    assignment_cap=600000,max_objects=4096,max_steps=16384,policy_schema=[4,[2]],
    note='All mathematical problems exposed or based on prior exposed development families. No held-out claim; the learned name is locked after the training runs. Transfer teacher arms are run only after the learned arm.')

class Runtime:
    """Existing term capability + existing population, no retained historical
    representation library (projection supplies exact conflicts)."""
    term=PF.Runtime.term
    def __init__(self):
        self.cap=K.Capabilities({},{});self.pop=Q.Population(self.cap.handlers(),PROTOCOL['max_objects'],2,PROTOCOL['max_steps'])

def grid():
    N=T.param('N');S,a,b,c=map(T.var,('S','a','b','c'));G=T.sequences(T.integers(0,N-1),2)
    bad=(a!=b)&(a!=c)&(b!=c)&((b[0]-a[0])*(c[1]-a[1])==(b[1]-a[1])*(c[0]-a[0]))
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))
def interval():
    N=T.param('N');S,a,b,c=map(T.var,('S','a','b','c'));G=T.integers(0,N-1)
    bad=(a!=b)&(a!=c)&(b!=c)&(a+c==2*b)
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))
def cap():
    N=T.param('N');S,a,b,c,i=map(T.var,('S','a','b','c','i'));G=T.sequences(T.integers(0,2),N)
    bad=(a!=b)&(a!=c)&(b!=c)&T.forall(i,T.integers(0,N-1),(a[i]+b[i]+c[i])%3==0)
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))

def input_of(label):
    start=time.monotonic();cert=None
    if label.startswith('grid') or label.startswith('interval') or label=='cap3':
        t,n=(grid(),int(label[4:])) if label.startswith('grid') else ((interval(),29) if label=='interval29' else (cap(),3))
        p={'N':n};cert=P.projection(P.descriptor(t,p),PROTOCOL['assignment_cap']);assert cert['complete']
        P.check_projection(cert);g=R.decode(cert['ground']);es=B.normalized(len(g),[e['mask'] for e in cert['conflicts']]);origin=(t,p)
    elif label=='coupled35':
        # Exact exposed V159 literal definition; no stored proof or witness.
        groups,period=5,7;S,x,y=map(T.var,('S','x','y'))
        ground=T.wrap(tuple((i,j) for i in range(groups) for j in range(period)))
        local=(x[0]==y[0])&((((x[1]-y[1])%period)==1)|(((y[1]-x[1])%period)==1))
        cross=(x[1]==0)&(y[1]==0)&((((x[0]-y[0])%groups)==1)|(((y[0]-x[0])%groups)==1))
        t=T.maximum(S,T.subsets(ground),T.card(S),T.forall(x,S,T.forall(y,S,~(local|cross))))
        cert=P.projection(P.descriptor(t,{}),PROTOCOL['assignment_cap']);assert cert['complete'];P.check_projection(cert)
        g=R.decode(cert['ground']);es=B.normalized(len(g),[e['mask'] for e in cert['conflicts']]);origin=(t,{})
    else:
        seed=int(label[6:]);n,p={160:(60,.16),161:(55,.20),162:(48,.18)}[seed];rng=random.Random(seed);g=tuple(range(n));es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<p));origin=None
    return g,es,origin,cert,time.monotonic()-start

def controller(runtime,name=None):
    budget=D.Budget(search_nodes=PROTOCOL['search_cap'],local_limit=PROTOCOL['local_limit'],candidate_cap=PROTOCOL['candidate_cap'],quantum=PROTOCOL['quantum'])
    cost=C.Cost(PROTOCOL['work_cap']);return E.Controller(runtime,budget,cost) if name is None else L.Controller(runtime,name,budget,cost)

def run(label,data,name=None):
    rt=Runtime();c=controller(rt,name);g,es,origin,_,_=data
    t=time.monotonic();cert=D.drain(c.optimize(g,es,PROTOCOL['search_cap']));elapsed=time.monotonic()-t
    t=time.monotonic();v=E.verify(len(g),es,cert)
    if origin:
        term,p=origin;w=frozenset(x for i,x in enumerate(g) if cert['witness']['mask']>>i&1)
        assert T.fast(term.args[-1])(dict(p,**{term.args[0].args[0]:w}))
    verify_seconds=time.monotonic()-t
    assert c.paid()<=PROTOCOL['work_cap'] and not c.reserve
    for d in c.decisions:assert rt.pop.records[d['task']].status=='done'
    stats=c.stats();z=dict(label=label,arm='learned' if name else 'V162',verified=v,seconds=elapsed,verify_seconds=verify_seconds,paid=c.paid(),
        nodes=c.usage['search_nodes'],decision_contexts=dict(Counter(d['context']['kind'] for d in c.decisions)),
        stats=stats,root_decisions=c.root_decisions,certificate=cert,term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),
        population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    print(label,z['arm'],v['lower'],v['upper'],'paid',z['paid'],'nodes',z['nodes'],'decisions',len(c.decisions),'seconds',round(elapsed,3),flush=True)
    return z,rt

def run_source(name=None):
    rt=Runtime();c=controller(rt,name);t=cap();p={'N':2};start=time.monotonic();cert=D.drain(c.source(t,p));elapsed=time.monotonic()-start
    assert c.paid()<=PROTOCOL['work_cap'] and not c.reserve
    upper=D.Verifier().verify_source(t,p,cert).root_upper if cert is not None else None
    z=dict(label='source_cap2',arm='learned' if name else 'V162',verified={'upper':upper},seconds=elapsed,paid=c.paid(),nodes=c.usage['search_nodes'],stats=c.stats(),certificate=cert,
           decision_contexts=dict(Counter(d['context']['kind'] for d in c.decisions)),term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    print('source_cap2',z['arm'],'upper',upper,'paid',z['paid'],'decisions',len(c.decisions),'seconds',round(elapsed,3),flush=True);return z

def observations(z):return [(d['rows'],d['chosen']) for d in z['stats']['decisions']]
def compare_trace(z):
    # Only called after the complete learned solve, never during dispatch.
    ds=z['stats']['decisions'];return dict(matches=sum(min(d['rows'],key=C.literal_score)[0]==d['chosen'] for d in ds),total=len(ds),
        mismatches=[d for d in ds if min(d['rows'],key=C.literal_score)[0]!=d['chosen']])

def save(path,x):
    q=ROOT/(path+'.json');q.write_text(json.dumps(x,indent=1,sort_keys=True)+'\n')

def main():
    ROOT.mkdir(parents=True,exist_ok=True);save('protocol',PROTOCOL);obs=[];summary={'training':{},'transfer':{}}
    for label in PROTOCOL['training']:
        data=input_of(label);z,rt=run(label,data);save(label+'_teacher',z);obs+=observations(z)
        summary['training'][label]={'verified':z['verified'],'paid':z['paid'],'decisions':len(z['stats']['decisions']),'projection_seconds':data[-1]}
    start=time.monotonic();before=rt.pop.tick;rec=L.learn(rt,obs,4,(2,));rec['seconds']=time.monotonic()-start;rec['task_transitions']=rt.pop.tick-before
    rec['task_events']=rt.pop.events[before:];save('acquisition',rec);summary['acquisition']={k:v for k,v in rec.items() if k not in ('candidate_evidence','task_events')};summary['training_observations']=len(obs)
    if not rec['name']:
        summary['stop']='unresolved';save('summary',summary);print('RECONSTRUCTION FAILED',rec['status'],flush=True);return
    name=rec['name'];save('frozen_policy',name);print('NAME',R.decode(name['definition']),'pairs',rec['pairs'],'seconds',round(rec['seconds'],3),flush=True)
    for label in PROTOCOL['transfer']:
        if label=='source_cap2':a=run_source(name);b=run_source();projection_seconds=0
        else:
            data=input_of(label);a,_=run(label,data,name);b,_=run(label,data);projection_seconds=data[-1]
        compare=compare_trace(a);save(label+'_learned',a);save(label+'_teacher',b)
        summary['transfer'][label]={'learned':{k:a[k] for k in ('verified','paid','nodes','seconds','decision_contexts','term_tasks')},
            'V162':{k:b[k] for k in ('verified','paid','nodes','seconds','decision_contexts','term_tasks')},'trace_parity':compare,'projection_seconds':projection_seconds}
    # Deliberately supplied rounding boundary diagnostic, no target problem.
    rows=((-1,1,1000000000,1),(0,1,999999999,2));r=Runtime();_,chosen=L.choose(r,name,rows)
    summary['rounding_diagnostic']={'rows':rows,'learned':chosen,'V162':min(rows,key=C.literal_score)[0]};save('summary',summary)
    print('COMPLETE',flush=True)
if __name__=='__main__':main()
