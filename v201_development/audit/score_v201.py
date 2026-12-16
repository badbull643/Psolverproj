"""Frozen post-primary independent reference and certificate scoring."""
import collections,csv,time,json
from pathlib import Path
from psolve import base_objects as O,mission as M,mission_engine as E,partition_engine as P,dependency_engine as V,demand_engine as D,support_engine as S
from score_v185 import construction,match
from score_v200 import details
from run_v201 import jobs
ROOT=Path(__file__).resolve().parents[1]
def main():
    refs=E.read(ROOT/'cases/references.json')
    for v in (194,195,196,197,199,200,201):refs[f'v{v}_fresh']=E.read(ROOT/f'cases/v{v}_references.json')
    rows=[];ag=collections.defaultdict(collections.Counter)
    for j,mode in jobs():
        d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'results_v201'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json')
        r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};verified=r.get('verified',False);checked=ok=False;reason=None
        status=r.get('status','process_failure');truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'));route=child=None;replay_paid=0
        try:
            if r:
                assert r['task_digest']==M.digest(d)
                assert 0<=r['total_paid']<=j['cap']
                assert sum(r.get('work',{}).values())==r['total_paid']
            if verified:
                mod={'v199':P,'v200':V,'demand':D,'exact-only':D,'support':S}[mode.removeprefix('extended-')]
                v,replay_paid=mod.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer')
                route,child,old,bounds=details(r['certificate'])
                if d['kind']=='construct':
                    checked=bool(construction(d,dict(r,certificate=old)))
                    ok=checked and status==('certified_construction' if j.get('expected')=='construction' else 'certified_obstruction')
                else:
                    checked=True;ok=match(r.get('answer'),truth) and status=='certified_exact'
        except Exception as ex:reason=repr(ex);ok=checked=False
        row=dict(partition='fresh' if j['cohort']=='v201_fresh' else 'exposed',cap=j['cap'],cohort=j['cohort'],id=j['id'],mode=mode,status=status,
          correct=bool(checked and ok),verified=verified,checked=checked,answer=r.get('answer'),reference=truth,root=route,child=child,
          paid=r.get('total_paid',0),replay_paid=replay_paid,cpu=proc['cpu'],wall=proc['wall'],error=reason,watchdog=proc['watchdog'],exit=proc['exit'],failure=r.get('reason'),
          demand_stats=r.get('demand_stats',{}),demand_checked=r.get('demand_checked',{}),support_stats=r.get('support_stats',{}),interface_stats=r.get('interface_stats',{}))
        E.dump(p/'replay.json',row);rows.append(row);g=ag[j['cohort']+'/'+mode]
        for k,val in dict(total=1,correct=row['correct'],wrong_claim=verified and not ok,replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],demand_root=route=='proof/demand-evaluate',support_root=route=='proof/support-evaluate',dependent_root=route=='proof/dependent-evaluate',paid=row['paid'],replay_paid=replay_paid,cpu=row['cpu'],wall=row['wall']).items():g[k]+=val
        print(j['cohort'],j['id'],mode,status,ok,checked,reason,flush=True)
    E.dump(ROOT/'summary_v201.json',dict(aggregates=ag,rows=rows))
    with (ROOT/'outcomes_v201.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
