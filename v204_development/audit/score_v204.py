"""Frozen exact replay with bound-proof counts (V203 correction inherited)."""
import collections,csv,time,tempfile,shutil
from pathlib import Path
from psolve import base_objects as O,mission as M,mission_engine as E,recursive_engine as Z
from score_v185 import construction,match
from score_v200 import details
from run_v204 import jobs
from delete_dispatch import delete
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'psolve';shutil.copytree(ROOT/'psolve',p,ignore=shutil.ignore_patterns('__pycache__'));expected_deleted=delete(p)
    refs=E.read(ROOT/'cases/references.json')
    for v in (194,195,196,197,199,200,201,202,203,204):refs[f'v{v}_fresh']=E.read(ROOT/f'cases/v{v}_references.json')
    rows=[];ag=collections.defaultdict(collections.Counter)
    for j,mode in jobs():
        d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'results_v204'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json')
        r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};verified=r.get('verified',False);checked=ok=False;reason=None
        status=r.get('status','process_failure');truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'));route=child=None;replay_paid=0;proof_counts={};dispatch_counts={}
        try:
            assert proc['old_support_ordered_removed'] is True
            assert proc['v203_deleted']==(mode!='v203')
            assert proc['deleted']==(expected_deleted if mode!='v203' else [])
            assert proc['capability_data_present']==(mode!='v203')
            assert proc['square_library_present']==(mode=='mined-only')
            if r:
                assert r['task_digest']==M.digest(d)
                assert 0<=r['total_paid']<=j['cap']
                assert sum(r.get('work',{}).values())==r['total_paid']
                st=r.get('dispatch_stats',{})
                if mode=='no-composition':assert not any(v for k,v in st.items() if k in ('accepted:compose-square','accepted:compose-cone','accepted:compose-attainment','accepted:compose-recursive-evaluation','accepted:compose-mined-square'))
                if mode=='mined-only':assert not st.get('accepted:compose-square')
                if 'dispatch_objects' in r:
                    a=O.Arena();a.unpack(r['dispatch_objects']);dispatch_counts=dict(collections.Counter(z.op for z in a.rows.values() if z.op))
            if verified:
                # Unchanged V203 proof checker is the independent mathematical
                # authority for every V204 final certificate as well.
                v,replay_paid=Z.verify(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer')
                route,child,old,bounds=details(r['certificate'])
                a=O.Arena();a.unpack(r['certificate']);proof_counts=dict(collections.Counter(p.args[1].op for p in a.rows.values() if p.op=='proof'))
                if mode!='v203':assert r['dispatch_stats']['accepted']>=1
                if route=='proof/recursive-evaluate':
                    assert proof_counts.get('proof/recursive-cone') and proof_counts.get('proof/nonnegative-linear') and proof_counts.get('proof/square-zero')
                    assert proof_counts.get('proof/equal-ring',0)>=proof_counts.get('proof/square-step',0)
                    if mode!='v203':
                        assert mode!='no-composition'
                        assert st.get('accepted:compose-recursive-evaluation',0)>=1 and st.get('accepted:compose-cone',0)>=1 and st.get('accepted:compose-attainment',0)>=1
                        if mode=='mined-only':assert st.get('accepted:compose-mined-square',0)>=proof_counts.get('proof/square-step',0)
                        else:assert st.get('accepted:compose-square',0)>=proof_counts.get('proof/square-step',0)
                if d['kind']=='construct':
                    checked=bool(construction(d,dict(r,certificate=old)))
                    ok=checked and status==('certified_construction' if j.get('expected')=='construction' else 'certified_obstruction')
                else:
                    checked=True;ok=match(r.get('answer'),truth) and status=='certified_exact'
        except Exception as ex:reason=repr(ex);ok=checked=False
        row=dict(partition='fresh' if j['cohort']=='v204_fresh' else 'exposed',cap=j['cap'],cohort=j['cohort'],id=j['id'],mode=mode,status=status,
          correct=bool(checked and ok),verified=verified,checked=checked,answer=r.get('answer'),reference=truth,root=route,child=child,
          paid=r.get('total_paid',0),replay_paid=replay_paid,cpu=proc['cpu'],wall=proc['wall'],error=reason,watchdog=proc['watchdog'],exit=proc['exit'],failure=r.get('reason'),
          recursive_stats=r.get('recursive_stats',{}),dispatch_stats=r.get('dispatch_stats',{}),dispatch_counts=dispatch_counts,proof_counts=proof_counts,square_hits=r.get('square_hits',[]),deleted=proc['v203_deleted'],square_library=proc['square_library_present'])
        E.dump(p/'replay.json',row);rows.append(row);g=ag[j['cohort']+'/'+mode]
        for k,val in dict(total=1,correct=row['correct'],wrong_claim=verified and not ok,replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],recursive_root=route=='proof/recursive-evaluate',mined_hit=bool(row['square_hits']),paid=row['paid'],replay_paid=replay_paid,cpu=row['cpu'],wall=row['wall'],continuations=row['dispatch_stats'].get('continuations',0),requests=row['dispatch_stats'].get('request',0),accepted=row['dispatch_stats'].get('accepted',0)).items():g[k]+=val
        print(j['cohort'],j['id'],mode,status,ok,checked,reason,flush=True)
    E.dump(ROOT/'summary_v204.json',dict(aggregates=ag,rows=rows))
    with (ROOT/'outcomes_v204.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
