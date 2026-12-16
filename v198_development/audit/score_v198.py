"""Independent post-primary B replay and literal contract scoring."""
import collections,csv,time
from pathlib import Path
from psolve import base_objects as O,capability_engine as C,mission as M,mission_engine as E
from score_v185 import construction,match
from run_v198 import jobs
ROOT=Path(__file__).resolve().parents[1]
def main():
    refs=E.read(ROOT/'cases/references.json')
    for n in (194,195,196,197):refs['v%d_fresh'%n]=E.read(ROOT/f'cases/v{n}_references.json')
    z=E.read(ROOT/'training_manifest_v198.json');parts={(j['cohort'],j['id']):part for part in ('fit','validation') for j in z[part]}
    names={x['name'] for x in E.read(ROOT/'repair_candidates.json')['entries']}
    rows=[];ag=collections.defaultdict(collections.Counter)
    for j,mode in jobs():
        d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'results_v198'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json')
        r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};verified=r.get('verified',False);ok=False;error=None;replay=0;route=None;used=[];named=0
        status=r.get('status','process_failure');family=('design' if 'condition' in d else 'cut') if d['kind']=='construct' else 'evaluate'
        part=parts.get((j['cohort'],j['id']),'fresh' if j['cohort'].startswith('v198_fresh') else 'exposed_other')
        try:
            if r:
                assert r['task_digest']==M.digest(d) and r['total_paid']<=j['cap']
                assert sum(r['work'].values())==r['total_paid']
            if verified:
                val,replay=C.verify(d,r['certificate'],j['cap'],time.monotonic()+20)
                assert E.norm(val)==r.get('answer')
                a=O.Arena();b=a.unpack(r['certificate']).args[1];route=b.op
                if family!='evaluate':
                    assert route=='proof/inherited';route=a.value(b.args[0]);c=a.value(b.args[1])
                    assert construction(d,dict(certificate=c))
                    named=len(c.get('definitions',[]));used=sorted(names&{x['name'] for x in c.get('definitions',[])})
                    if j.get('expected') is not None:ok=status==('certified_obstruction' if j['expected']=='obstruction' else 'certified_construction')
                    else:ok=status in ('certified_obstruction','certified_construction')
                else:
                    truth=refs[j['cohort']][j['id']]['answer'];ok=match(r.get('answer'),truth) and status=='certified_exact'
        except Exception as ex:error=repr(ex);ok=False
        rep=r.get('repairs',[]);stat=collections.Counter()
        for q in rep:stat.update(q['stats'])
        row=dict(cohort=j['cohort'],id=j['id'],mode=mode,partition=part,family=family,status=status,correct=bool(ok),verified=verified,route=route,paid=r.get('total_paid',0),replay_paid=replay,cpu=proc['cpu'],wall=proc['wall'],repair_paid=sum(q['paid'] for q in rep),conditional_success=bool(stat['checked_composition'] and route=='obligation-repair' and ok),named=named,used=used,answer=r.get('answer'),error=error,exit=proc['exit'],watchdog=proc['watchdog'],failure=r.get('reason'),repair_failure=rep[0]['reason'] if rep else None)
        E.dump(p/'replay.json',row);rows.append(row)
        for group in ('all',family,part,part+'/'+family):
            g=ag[group+'/'+mode]
            for k,v in dict(total=1,correct=row['correct'],verified=verified,wrong_claim=verified and not ok,errors=bool(error),process_failures=proc['exit']!=0 or proc['watchdog'],paid=row['paid'],replay_paid=replay,cpu=row['cpu'],conditional_success=row['conditional_success'],named_reuse=bool(used),repair_paid=row['repair_paid']).items():g[k]+=v
        print(j['cohort'],j['id'],mode,status,ok,error,flush=True)
    E.dump(ROOT/'summary_v198.json',dict(aggregates=ag,rows=rows))
    with (ROOT/'outcomes_v198.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
