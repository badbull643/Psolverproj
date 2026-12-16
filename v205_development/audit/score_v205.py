"""Frozen scorer; exact original V203 verifier for all final certificates."""
import collections,csv,time,json,hashlib
from pathlib import Path
from psolve import base_objects as O,mission as M,mission_engine as E,recursive_engine as Z
from score_v185 import construction,match
from score_v200 import details
from run_v205 import jobs
ROOT=Path(__file__).resolve().parents[1]
def main():
    refs=E.read(ROOT/'cases/references.json')
    for v in (194,195,196,197,199,200,201,202,203,204,205):refs[f'v{v}_fresh']=E.read(ROOT/f'cases/v{v}_references.json')
    library=E.read(ROOT/'acquired_capabilities_v205.json');manifest=E.read(ROOT/'lean_image_manifest.json')
    acq=E.read(ROOT/'diagnostics_v205/induction.json');sources=set(o for q in acq['acquired'] for o in q['origins'])
    assert all(len(set(q['origins']))>=2 for q in acq['acquired'])
    assert all(q['name'] in {x['name'] for x in library} for q in acq['acquired'])
    rows=[];ag=collections.defaultdict(collections.Counter)
    for j,mode in jobs():
        d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'results_v205'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json')
        r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};verified=r.get('verified',False);checked=ok=False;reason=None
        status=r.get('status','process_failure');truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'));route=child=None;replay_paid=0;proof_counts={}
        try:
            if mode!='v204':
                assert proc['inventory']==manifest and proc['data_files']==['acquired.json','problem.json']
                allowed=library if mode=='learned' else [q for q in library if q['primitive_only']] if mode=='primitive-only' else []
                content=(json.dumps(allowed,indent=1,sort_keys=True,default=str)+'\n').encode()
                assert proc['acquired_count']==len(allowed) and proc['acquired_hash']==hashlib.sha256(content).hexdigest()
                assert set(r.get('learned_hits',{}))<={q['name'] for q in allowed}
            else:
                assert 'recursive_engine.py' not in proc['inventory'] and 'dispatch_engine.py' in proc['inventory'] and 'lean_engine.py' not in proc['inventory'] and proc['acquired_count'] is None
            if r:
                assert r['task_digest']==M.digest(d)
                assert 0<=r['total_paid']<=j['cap']
                assert sum(r.get('work',{}).values())==r['total_paid']
            if verified:
                v,replay_paid=Z.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer')
                route,child,old,bounds=details(r['certificate'])
                a=O.Arena();a.unpack(r['certificate']);proof_counts=dict(collections.Counter(p.args[1].op for p in a.rows.values() if p.op=='proof'))
                if mode!='v204':
                    assert mode=='learned' and not proof_counts.get('proof/inherited') and r.get('learned_hits')
                    assert any(x['task']=='task/evaluate' and x['proof']==route for x in r['learned_events'])
                if route=='proof/recursive-evaluate':
                    assert proof_counts.get('proof/recursive-cone') and proof_counts.get('proof/nonnegative-linear') and proof_counts.get('proof/square-zero')
                    assert proof_counts.get('proof/equal-ring',0)>=proof_counts.get('proof/square-step',0)
                if d['kind']=='construct':
                    checked=bool(construction(d,dict(r,certificate=old)))
                    ok=checked and status==('certified_construction' if j.get('expected')=='construction' else 'certified_obstruction')
                else:
                    checked=True;ok=match(r.get('answer'),truth) and status=='certified_exact'
        except Exception as ex:reason=repr(ex);ok=checked=False
        row=dict(partition='fresh' if j['cohort']=='v205_fresh' else 'exposed',source=j['cohort']+'/'+j['id'] in sources,cap=j['cap'],cohort=j['cohort'],id=j['id'],mode=mode,status=status,
          correct=bool(checked and ok),verified=verified,checked=checked,answer=r.get('answer'),reference=truth,root=route,child=child,
          paid=r.get('total_paid',0),replay_paid=replay_paid,cpu=proc['cpu'],wall=proc['wall'],error=reason,watchdog=proc['watchdog'],exit=proc['exit'],failure=r.get('reason'),
          dispatch_stats=r.get('dispatch_stats',{}),learned_hits=r.get('learned_hits',{}) if mode!='v204' else {},proof_counts=proof_counts,modules=len(proc['inventory']),acquired_count=proc['acquired_count'])
        E.dump(p/'replay.json',row);rows.append(row);g=ag[j['cohort']+'/'+mode]
        for k,val in dict(total=1,correct=row['correct'],wrong_claim=verified and not ok,replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],recursive_root=route=='proof/recursive-evaluate',paid=row['paid'],replay_paid=replay_paid,cpu=row['cpu'],wall=row['wall'],continuations=row['dispatch_stats'].get('continuations',0),requests=row['dispatch_stats'].get('request',0),accepted=row['dispatch_stats'].get('accepted',0)).items():g[k]+=val
        print(j['cohort'],j['id'],mode,status,ok,checked,reason,flush=True)
    E.dump(ROOT/'summary_v205.json',dict(aggregates=ag,rows=rows))
    with (ROOT/'outcomes_v205.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
