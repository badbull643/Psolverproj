"""Bounded live pre-acquisition screening on retained actual lanes.
No V148 name in the initially untrained population. Frozen old timing is
only a cost estimate; candidate expression labels come from the live trace.
"""
from v153_experiment import *
from v150_cold import screen,learn
from collections import defaultdict
from psolve import task_opportunities as O,task_names as N,task_capabilities as K
from v147_experiment import make_contexts,library
from v148_diagnostics import exhaustive

def main():
    f=frozen153();policy,_=fixed();tag=sys.argv[1];horizon=int(sys.argv[2]);g=next(g for g in f['groups'] if g['tag']==tag)
    f['eval_mode']='coarse';f['task_templates']=g.get('templates',False);f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')};old=read(Path('runs/v150_development')/(tag+'_atomic.json'))
    p=ROOT/(tag+'_cold_'+str(horizon)+'.json')
    cs=make_contexts(group,f);inactive={**policy,'view':None,'name':None,'horizon':horizon}
    r=V.Population(cs,tuple(f['arms']),f,library(),'round_robin',inactive,None)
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
             fusions=r.fusions,gates=r.gates,work=r.cap.store.report(),objects=r.pop.report(),graph_and_screen_cpu_ns=time.process_time_ns()-start)
    print(tag,horizon,'screens',[(x['spent'],x['groups'],x['savings'],x['admit']) for x in screens],'synthesis attempts',len(learned),
          'learned',[(x['search'].get('cost'),x['disposition']) for x in learned],'active',r.active,'events',len(r.pop.events),'cpu',round(out['graph_and_screen_cpu_ns']/1e9,3),flush=True)
    prior=read(Path('runs/v152_development')/(tag+'_cold_'+str(horizon)+'.json'))
    for k in ('screens','learning','active','phases','events','fusions','gates'):
        assert A.canonical(strip(out[k]))==A.canonical(strip(prior[k])),k
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(p)));print('exact cold screen replay')
    else:save(p,out)
if __name__=='__main__':main()
