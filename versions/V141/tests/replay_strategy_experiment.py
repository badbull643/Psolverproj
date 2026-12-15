"""Replay all checked attempts, fitting, selection and transfer decisions."""
import json,sys,hashlib
from pathlib import Path
from psolve import strategy as Q,reasoning as R,terms as T,proofopt as P
from strategy_experiment import FIXTURE,base,tasks,task
def main(path):
    x=json.loads(Path(path).read_text());f=json.loads(FIXTURE.read_text())
    assert x['fixture_sha256']==hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    d,g,tr,val,lim=Q.decode(x['descriptor']);expected,optional=base(f)
    assert g.to_data()==expected.to_data() and d['optional']==sorted(optional)
    assert d['train']==[t.to_data() for t in tasks(f,'train')] and d['validation']==[t.to_data() for t in tasks(f,'validation')]
    r=x['report'];assert Q.verify(x['descriptor'],r,True);q=R.decode(r['query']);assert R.same(T.fast(q)({}),T.evaluate(q,{}))
    p=r['selected']['policy'];fresh=tasks(f,'transfer')+tuple(task(n,'X') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    assert len(fresh)==len(x['transfer'])
    counters=dict(policies=len(r['records']),training_tasks=len(tr),validation_tasks=len(val),transfer_tasks=len(fresh),
        fitting_schedules=0,transfer_schedules=0,agenda_attempts=0,checked_bundles=0,negative_schedules=0,
        adaptive_fallbacks=0,adaptive_positive_rescues=0)
    def count(row):
        counters['agenda_attempts']+=len(row['attempts'])
        counters['checked_bundles']+=row['bundle'] is not None
        if not row['task']['positive']:
            assert row['bundle'] is None;counters['negative_schedules']+=1
    for rows in (r['train'],r['validation']):
        for row in rows:
            for mode in Q.MODES:count(row[mode]);counters['fitting_schedules']+=1
    for t,row in zip(fresh,x['transfer']):
        assert row['task']==t.to_data() and set(row['modes'])==set(Q.MODES)
        for mode in Q.MODES:Q.verify_mode(t,g,mode,optional,lim,row['modes'][mode],True);count(row['modes'][mode]);counters['transfer_schedules']+=1
        a=row['adaptive'];Q.verify_run(t,g,p,lim,a,True);count(a);counters['transfer_schedules']+=1
        if len(a['attempts'])>1:
            counters['adaptive_fallbacks']+=1
            if a['bundle'] is not None:counters['adaptive_positive_rescues']+=1
    c=x['forced_fallback'];t=Q.Task.from_data(c['task']);assert t.to_data()==task('named_chain','fallback_control').to_data()
    Q.verify_run(t,g,c['policy'],lim,c['result'],True);assert len(c['result']['attempts'])==2 and c['result']['bundle'] is not None;count(c['result'])
    print(json.dumps(counters,indent=2))
if __name__=='__main__':main(sys.argv[1])
