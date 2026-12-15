"""Independent small-domain checks, live generic task consumers, and
symbolic economic objective selection as actual term tasks."""
from itertools import product
from v149_experiment import *
from v148_diagnostics import orders
from v147_experiment import library
from psolve import task_population as Q, task_capabilities as K

def literal(view,rows,known,flag):
    lookup=dict(known)
    if view=='class':return frozenset(r for r in rows if lookup.get(r[1]) is flag)
    selected=[]
    for r in rows if view=='leading' else rows[::-1]:
        if lookup.get(r[1]) is not flag:break
        selected.append(r)
    return frozenset(selected)

def exhaustive(records,maxlen):
    fn={k:T.fast(O.query(v)) for k,v in records.items() if v['search']['expression'] is not None}
    counts={k:0 for k in fn};nonempty={k:0 for k in fn}
    for n in range(maxlen+1):
        for labels in orders(n):
            k=max(labels,default=-1)+1;rows=tuple((2*i+1,x) for i,x in enumerate(labels))
            for statuses in product((None,False,True),repeat=k):
                facts=tuple((i,v) for i,v in enumerate(statuses) if v is not None)+((k+1,True),(k+2,False))
                for flag in (False,True):
                    for view,run in fn.items():
                        expected=literal(view,rows,facts,flag)
                        assert run({'_requests':rows[::-1],'_known':facts[::-1],'_flag':flag})==expected
                        counts[view]+=1;nonempty[view]+=bool(expected)
    return dict(counts=counts,nonempty=nonempty)

def generic(records,f):
    p=Q.Population(K.Capabilities(f,library()).handlers(),f['max_objects'],f['max_depth'],f['max_steps'])
    def spec(v,emit=False):return Q.descriptor('term',T.wrap(v),options={'emit':emit})
    descs=[spec(3),spec(5),spec(7),spec(11,True),spec(13,True),spec(17),spec(19),spec(23,True)]
    ids=p.submit_many(descs)
    for j in (0,1,3,4,5,6,7):p.step(ids[j])
    assert [p.records[i].status for i in ids]==['done','done','pending','failed','failed','done','done','failed']
    # Client submits a mixture of exact repeated and pending task requests.
    # Preserve actual submit_many result ordering, including repeated ID.
    order=(0,1,2,3,4,0,7,5,6)
    req=p.submit_many(tuple(descs[j] for j in order));assert req==tuple(ids[j] for j in order)
    rows=tuple((2*j+1,i) for j,i in enumerate(req))
    facts=tuple((r[Q.ID],r[Q.STATUS]=='done') for r in p.snapshot() if r[Q.STATUS] in ('done','failed'))
    logs=[]
    for view,record in records.items():
        if record['search']['expression'] is None:continue
        for flag in (True,False):
            t=p.submit(Q.descriptor('term',O.query(record),env={'_requests':rows,'_known':facts,'_flag':flag}));p.step(t)
            result=p.records[t].public;assert result==literal(view,rows,facts,flag)
            x=dict(view=view,flag=flag,query=t,selected=R.encode(result))
            if flag:
                deps=tuple(i for _,i in sorted(result));names=tuple('v'+str(j) for j in range(len(deps)))
                goal=T.wrap(0)
                for n in names:goal=goal+T.param(n)
                consumer=p.submit(Q.descriptor('term',goal,options={'input_names':names},deps=deps));p.step(consumer)
                assert p.records[consumer].public==sum(p.records[i].public for i in deps)
                x.update(consumer=consumer,value=p.records[consumer].public)
            logs.append(x)
    return dict(rows=R.encode(rows),facts=R.encode(facts),queries=logs,events=p.events,duplicates=p.duplicates,work=p.work)

def symbolic_policy(a,f):
    p=Q.Population(K.Capabilities(f,library()).handlers(),f['max_objects'],f['max_depth'],f['max_steps'])
    forecasts=a['policy']['forecast']['horizon_estimates'];x=T.var('_candidate');rows=T.param('_objectives')
    # Each candidate is (view, safe existing commit, predicted net ns,
    # composition cost, multi-row support). Scores use frozen past data,
    # not observations from the new problem families.
    q=T.minimum(x,rows,T.wrap((-x[2],x[3],x[0])),x[1]&(x[2]>0))
    logs=[]
    for horizon in forecasts:
        candidates=tuple(sorted((k,v['commit_adapter'] is not None and v['name'] is not None,
            horizon['net_cpu_ns'] if v['commit_adapter'] is not None else -a['acquisition_cpu_ns'],
            v['search'].get('cost',0),sum(v['support'].values())) for k,v in a['objectives'].items()))
        t=p.submit(Q.descriptor('term',q,env={'_objectives':candidates}));p.step(t)
        eligible=[(-r[2],r[3],r[0]) for r in candidates if r[1] and r[2]>0];expected=min(eligible) if eligible else None
        assert p.records[t].public==expected
        selected=None if expected is None else expected[-1]
        if horizon['horizon']==f['horizon']:assert selected==a['policy']['view']
        logs.append(dict(horizon=horizon['horizon'],candidates=R.encode(candidates),selected=selected,task=t))
    return dict(query=R.encode(q),decisions=logs,events=p.events,work=p.work)

def main():
    f=frozen();frozen_policy();a=read(ROOT/'acquisition.json');start=time.process_time_ns()
    out=dict(exhaustive=exhaustive(a['objectives'],f['order_diagnostic_max']),live=generic(a['objectives'],f),symbolic=symbolic_policy(a,f))
    out['cpu_ns']=time.process_time_ns()-start
    print('exhaustive',out['exhaustive'],'live sums',[(x['view'],x.get('value')) for x in out['live']['queries'] if x['flag']],
          'symbolic decisions',[(x['horizon'],x['selected']) for x in out['symbolic']['decisions']],flush=True)
    p=ROOT/'diagnostics.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(p)));print('exact diagnostics replay')
    else:save(p,out)
if __name__=='__main__':main()
