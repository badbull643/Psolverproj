"""Post-primary exact reference scoring and fresh certificate replay."""
import collections,csv,time
from pathlib import Path
from psolve import base_objects as O,strategy_engine as S,obligation_engine as V,capability_engine as C,mission as M,mission_engine as E
from score_v185 import construction,match
from run_v200 import jobs
from psolve import dependency_engine as Q
from psolve import partition_engine as P
ROOT=Path(__file__).resolve().parents[1]
def details(cert):
    a=O.Arena();w=a.unpack(cert);_,b=O.need(w,'proof',2)
    restrictions=[]
    root=b.op
    if root=='proof/refined-evaluate':
        rp,ep=b.args
        for p in rp.args[1].args[0].args:
            t=p.args[0]
            c=p.args[1].args[0].args[1].args[0]
            restrictions.append(dict(coordinate=t.args[1].atom,conjunct=t.args[2].atom,interval=list(a.value(c))))
        _,b=O.need(ep,'proof',2)
    legacy=a.value(b.args[1]) if b.op=='proof/inherited' else None
    return root,b.op,legacy,restrictions
def main():
    refs=E.read(ROOT/'cases/references.json');refs['v194_fresh']=E.read(ROOT/'cases/v194_references.json');refs['v195_fresh']=E.read(ROOT/'cases/v195_references.json');refs['v196_fresh']=E.read(ROOT/'cases/v196_references.json');refs['v197_fresh']=E.read(ROOT/'cases/v197_references.json')
    refs['v199_fresh']=E.read(ROOT/'cases/v199_references.json');refs['v200_fresh']=E.read(ROOT/'cases/v200_references.json')
    rows=[];ag=collections.defaultdict(collections.Counter)
    for j,mode in jobs():
        d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'results_v200'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json')
        r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};verified=r.get('verified',False);checked=ok=False;reason=None
        status=r.get('status','process_failure');truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'));route=child=None;bounds=[];replay_paid=0
        try:
            if r:
                assert r['task_digest']==M.digest(d)
                assert r['total_paid']<=j['cap']
                assert sum(r.get('work',{}).values())==r['total_paid']
            if verified:
                f=P.verify if mode in ('v199','extended-v199') else Q.verify
                v,replay_paid=f(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r.get('answer')
                route,child,old,bounds=details(r['certificate'])
                if d['kind']=='construct':
                    checked=bool(construction(d,dict(r,certificate=old)))
                    ok=checked and status==('certified_construction' if j.get('expected')=='construction' else 'certified_obstruction')
                else:
                    checked=True;ok=match(r.get('answer'),truth) and status=='certified_exact'
        except Exception as ex:reason=repr(ex);ok=checked=False
        st=r.get('B_stats',{});ps=collections.Counter()
        for portfolio in r.get('portfolios',[])+r.get('shared_agendas',[]):ps.update(portfolio['stats']);
        admitted=sum(z['admitted'] for z in r.get('admissions',[]));screened=sum(not z['admitted'] for z in r.get('admissions',[]))
        row=dict(partition='fresh' if j['cohort']=='v200_fresh' else 'exposed',cap=j['cap'],interface_stats=r.get('interface_stats',{}),interface_events=r.get('interface_events',[]),case_events=r.get('case_events',[]),learned_hits=r.get('learned_hits',[]),cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok and checked),verified=verified,checked=checked,answer=r.get('answer'),reference=truth,root=route,child=child,restrictions=bounds,paid=r.get('total_paid',0),replay_paid=replay_paid,cpu=proc['cpu'],wall=proc['wall'],admitted=admitted,screened=screened,shared_resumptions=sum(v for k,v in ps.items() if k.startswith("B_resumed:")),resumptions=ps["resumed"],offers=st.get("evidence_partially-bound-offer",0),missing=st.get('evidence_missing-premise',0),discharged=st.get('evidence_discharged-premise',0),rejections=st.get('evidence_rejected-proposal',0),budget_exhausted=st.get('refinement_budget_exhausted',0),error=reason,watchdog=proc['watchdog'],exit=proc['exit'],failure=r.get('reason'))
        E.dump(p/'replay.json',row);rows.append(row)
        g=ag[j['cohort']+'/'+mode]
        for k,val in dict(total=1,correct=row['correct'],learned_use=bool(row['learned_hits']),wrong_claim=verified and not ok,replay_errors=bool(reason),process_failures=proc['exit']!=0 or proc['watchdog'],dependent_proof=route=='proof/dependent-evaluate',case_proof=route=='proof/guard-partition',refined=route=='proof/refined-evaluate',restrictions=len(bounds),fibre=child=='proof/fibre-evaluate',transported=route=='proof/refined-evaluate' and child=='proof/fibre-evaluate',resumptions=row['resumptions'],offers=row['offers'],admitted=admitted,screened=screened,shared_resumptions=row['shared_resumptions'],missing=row['missing'],discharged=row['discharged'],rejected=row['rejections'],paid=row['paid'],replay_paid=replay_paid,cpu=row['cpu'],wall=row['wall']).items():g[k]+=val
        print(j['cohort'],j['id'],mode,status,ok,checked,reason,flush=True)
    E.dump(ROOT/'summary_v200.json',dict(aggregates=ag,rows=rows))
    with (ROOT/'outcomes_v200.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
