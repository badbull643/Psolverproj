"""Supplemental test: dispatch the discovered name as an existing transport task.
No new task kind or handler, no large literal training table; no optimizer.
"""
import time,json
from psolve import lane_tasks as L,task_population as Q,compose_agenda as A,reasoning as R
from psolve import factor_population as FP
from v156_stress import source,ROOT,setup,save,independent_lines
def main():
    f,policy,name,lib=setup()
    small=json.loads((ROOT/'construction.json').read_text())
    transferred=json.loads((ROOT/'transfer_3.json').read_text())
    proof=small['checked'][transferred['name']]
    program=proof['program']
    ctx=A.context(source(),{'N':2},f['assignment_cap'])
    expanded,_=A.execute(ctx,program)
    cs=[A.context(source(),{'N':d},f['assignment_cap']) for d in (3,4)]
    r=FP.Population(cs,('hierarchical',),f,lib,'round_robin',policy,name)
    desc=L.proof_descriptor(r.co,expanded)
    start=time.monotonic()
    pid=r.pop.submit(desc);r.pop.step(pid);rec=r.pop.records[pid]
    assert rec.status=='done' and rec.result['program']==program
    out=dict(name=program['name'],task=pid,status=rec.status,public=R.encode(rec.public),wall_seconds=time.monotonic()-start,events=r.pop.events,work=r.pop.work,construction_trials=r.spent,checks=[])
    for d,ch in zip((3,4),rec.result['checks']):
        if 'certificate' not in ch:
            out['checks'].append(dict(dimension=d,rejection=ch['rejection']));continue
        # Independent check against exactly the same direct-proof cert.
        cert=ch['certificate'];direct=json.loads((ROOT/('transfer_certificate_'+str(d)+'.json')).read_text())
        assert A.canonical(cert)==A.canonical(direct)
        out['checks'].append(dict(dimension=d,rows=len(R.decode(cert['candidate_rows'])),direct_certificate_match=True))
    save('transfer_task',out)
    print('transport task',out['status'],out['checks'],out['wall_seconds'],flush=True)
if __name__=='__main__':main()
