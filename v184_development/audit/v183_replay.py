"""Independent finite replay of interfaces, every observed loss, and paid slices."""
import collections,hashlib,json
from pathlib import Path
from psolve import joint_search as J,acquisition_search as K,route_search as V,interface_search as I,growth as G
from v180_replay import read,term,value,rows_of,partition_ref,replay as replay_v180
ROOT=Path(__file__).resolve().parents[1]
def replay(task,rec):
    if rec['mode'].startswith('v180-'):
        facts=replay_v180(task,rec)
        return dict(facts,offers=0,started=0,events=0,planner_paid=0,search_paid=sum(x['stats']['paid_trials'] for x in rec['separator_attempts']),score_rows=0,primitive_rows=sum(x['stats'].get('primitive_row_evaluations',0) for x in rec['separator_attempts']))
    rows=rows_of(task);labels=tuple(tuple(term(task[k],{'x'+str(j):v for j,v in enumerate(row)}) for row in rows) for k in ('antecedent','alternative','conclusion'))
    a,b,c=labels;n=len(rows)
    assert rec['task_digest']==G.digest(task)
    assert rec['paid']==sum(rec['counts'].get(k,0) for k in ('global_row','feature_trial','partition_row','fiber_scan','witness_test','separator_trial','class_row'))
    assert rec['paid']<=rec['cap']
    colcache={}
    def col(e):
        key=G.canon(e)
        if key not in colcache:colcache[key]=[value(e,row) for row in rows]
        return colcache[key]
    traces={}
    for t in rec['trace']:
        cols=[col(e) for e in t['features']]
        partition_ref(cols,labels,t['facts'])
        traces[G.canon(t['features'])]=t['facts']
    for s in rec['witness_skips']:
        i,j=s['witness'];f=s['parent'];e=s['candidate']
        assert G.canon(f) in traces and traces[G.canon(f)]['witness']==[i,j]
        assert a[i] and not c[j] and all(col(p)[i]==col(p)[j] for p in (*f,e))
    assert rec['counts'].get('witness_test',0)>=len(rec['witness_skips'])
    offers=rec['offers']
    assert [r['id'] for r in offers]==list(range(len(offers)))
    assert len({G.canon(r['features']) for r in offers})==len(offers)
    for r in offers:
        assert traces[G.canon(r['features'])]==r['facts'] and r['facts']['status']=='feasible'
        assert r['trials']==r['forward']+r['probe']
    def best_loss(r,p):
        f=r['features'];l=[value(p,tuple(col(e)[i] for e in f)) for i in range(n)]
        vio=sum(bool((x and not y) or ((y or z) and not w)) for x,y,z,w in zip(a,l,b,c))
        return vio+int(not any(y and w and not x for x,y,w in zip(a,l,c)))+int(not any(w and not x and not y for x,y,w in zip(a,l,c)))
    event_count=collections.Counter();best={};pp=0;last=None
    for j,e in enumerate(rec['events']):
        assert e['tick']==j and e['after']>=e['before']
        if last is not None:assert e['before']==last
        else:assert e['before']==3*n+len(task['inputs'])
        last=e['after']
        if e['kind']=='plan':
            pp+=e['after']-e['before']
        else:
            rid=e['route'];r=offers[rid];assert r['started']
            work=e['after']-e['before'];assert 0<=work<=J.QUANTUM
            event_count[rid]+=work
            prev=best.get(rid)
            loss=e['best_loss'];program=e['best_program']
            if program is not None:
                assert best_loss(r,program)==loss
                if prev is not None:assert loss<=prev
            else:assert loss is None and prev is None
            assert e['progress']==(prev if prev is not None else n+2)-(loss if loss is not None else n+2)
            assert e['hit']==(loss==0);best[rid]=loss
    if last is not None:assert last==rec['paid']
    assert pp==rec['planner_paid']
    for r in offers:
        assert r['trials']==event_count[r['id']]
        assert r['best_loss']==best.get(r['id'])
        if r['best_program'] is not None:assert best_loss(r,r['best_program'])==r['best_loss']
    assert sum(event_count.values())==rec['counts'].get('separator_trial',0)
    if rec['mode'] in K.NEW+V.NEW:verify_acquisition(rec,rows,col)
    if rec['mode'] in V.NEW:verify_transitions(rec)
    cert=rec['certificate'];checked=0
    possible=all(not (x or y) or z for x,y,z in zip(a,b,c)) and sum(z and not x for x,z in zip(a,c))>=2
    if cert is None:assert rec['status']=='unresolved'
    else:
        assert I.verify(task,cert)==rec['verification']
        if cert['kind']=='v180_global_obstruction':
            assert not possible and rec['status']=='certified_obstruction'
            w=cert['obstruction']
            if w['kind']=='alternative_violation':assert b[w['row']] and not c[w['row']]
            elif w['kind']=='antecedent_violation':assert a[w['row']] and not c[w['row']]
            else:assert sum(z and not x for x,z in zip(a,c))==w['gap']<2
        else:
            assert possible and rec['status']=='certified_cut'
            f=cert['features'];l=[value(cert['expansion'],row) for row in rows]
            partition_ref([col(e) for e in f],labels,cert['interface'])
            assert all(v==value(cert['separator'],tuple(col(e)[i] for e in f)) for i,v in enumerate(l))
            assert all(not x or y for x,y in zip(a,l)) and all(not(y or z) or w for y,z,w in zip(l,b,c))
            assert any(y and not x for x,y in zip(a,l)) and any(w and not y for w,y in zip(c,l))
            assert rec['events'][-1]['hit'] and G.canon(f)==G.canon(offers[rec['events'][-1]['route']]['features'])
            checked=n
    return dict(rows=n,possible=possible,checked_cut_rows=checked,interfaces=len(rec['trace']),
                rejected_interfaces=sum(t['facts']['status']!='feasible' for t in rec['trace']),
                collision_interfaces=sum(t['facts']['status']=='collision' for t in rec['trace']),
                strict_interfaces=sum(t['facts']['status']=='strict_impossible' for t in rec['trace']),
                witnessed_skips=len(rec['witness_skips']),offers=len(offers),started=sum(r['started'] for r in offers),
                events=len(rec['events']),planner_paid=pp,search_paid=sum(event_count.values()),
                score_rows=sum(r['score_rows'] for r in offers),primitive_rows=sum(r['primitive_rows'] for r in offers))
def verify_acquisition(rec,rows,col):
    offers=rec['offers'];n=len(rows)
    assert rec['class_paid']==rec['counts'].get('class_row',0)
    assert rec['class_paid']<=K.CLASS_CAP and rec['class_paid']<=rec['planner_paid']
    assert sum(x['paid'] for x in rec['class_checks'])<=rec['class_paid']
    if rec['reason']!='wall deadline':assert sum(x['paid'] for x in rec['class_checks'])==rec['class_paid']
    proofs={}
    for check in rec['class_checks']:
        r,q=check['route'],check['representative'];assert q<r
        assert offers[q]['facts']['fibers']==offers[r]['facts']['fibers']
        p=check['proof']
        if p is None:continue
        left,right=offers[q]['features'],offers[r]['features']
        assert len(left)==len(right)==len(p['forward'])==len(p['inverse'])
        assert all(G.cost(e)<=1 for e in (*p['forward'],*p['inverse']))
        lcs=[col(e) for e in left];rcs=[col(e) for e in right]
        for i in range(n):
            l=tuple(c[i] for c in lcs);rr=tuple(c[i] for c in rcs)
            assert tuple(value(e,l) for e in p['forward'])==rr
            assert tuple(value(e,rr) for e in p['inverse'])==l
        assert r not in proofs;proofs[r]=q
    for q in offers:
        assert q['representative']==proofs.get(q['id'])
        if q['representative'] is not None:assert not q['started']
    if rec['mode']!='v182-classes':assert not rec['class_checks'] and not proofs
    initial=rec['initial_paid'];target=rec['direct_target']
    if not offers:return
    assert target==(rec['cap']-initial)//2
    dp=0;stall=0;direct_done=False
    history={};slices=collections.Counter();last={};progress={}
    for e in rec['events']:
        tick=e['tick'];other=e['before']-initial-dp
        reserve=0 if direct_done else max(0,target-dp)
        allowance=max(0,rec['cap']-e['before']-reserve)
        assert e['direct_before']==dp and e['other_before']==other and e['reserve']==reserve and e['allowance']==allowance and e['stall']==stall
        live=e['live'];assert len(set(live))==len(live)
        elig=[]
        for q in live:
            if q==0:continue
            if rec['mode']=='v182-protected' or slices[q]<K.PROBE_SLICES or direct_done or (history.get(q) is not None and
                (history.get(0) is None or history[q]<history[0] or (history[q]==history[0] and progress[q]>0))) or tick-last.get(q,-1)>=K.RECHECK:elig.append(q)
        assert e['eligible']==elig
        force=not direct_done and (dp<min(K.PREFIX,target) or other>=dp or allowance==0)
        work=e['after']-e['before']
        if force:assert e['kind']=='probe' and e['route']==0 and e['decision']=='protected_direct'
        if e['kind']=='plan':
            assert work<=allowance
            if rec['mode']!='v182-protected' and not direct_done:assert stall>=2
        else:
            q=e['route'];assert q in live
            if q==0:
                dp+=work;stall=0 if e['progress']>0 else stall+1
                direct_done=e['done']
            else:assert q in elig and work<=allowance
            slices[q]+=1;history[q]=e['best_loss'];last[q]=tick;progress[q]=e['progress']
    assert dp==offers[0]['trials']
    if rec['paid']==rec['cap'] and not direct_done:assert dp>=target

def verify_transitions(rec):
    offers=rec['offers'];state=['new']*len(offers);work=collections.Counter();slices=collections.Counter()
    activated={};done=set();hist={};progress={};streak=0;available={0} if offers else set()
    ts=iter(rec['transitions']);t=next(ts,None)
    def apply(t):
        q=t['route'];assert q in available
        old=state[q];assert t['before']==old and work[q]==t['trials'] and slices[q]==t['slices']
        action=t['action'];category=offers[q]['category']
        if action=='admit':
            assert old=='new' and t['after']=='active';activated[q]=slices[q]
            if category=='constructed':
                assert q==min(i for i in available if state[i]=='new' and offers[i]['category']=='constructed')
        elif action=='resume':
            assert category=='constructed' and old=='paused' and q not in done and t['after']=='active';activated[q]=slices[q]
        elif action=='pause':
            assert category=='constructed' and old=='active' and q not in done and slices[q]-activated[q]>=K.PROBE_SLICES and t['after']=='paused'
        elif action=='retire':assert category=='constructed' and old=='paused' and t['after']=='retired'
        elif action=='complete':assert category=='constructed' and old=='active' and q in done and t['after']=='completed'
        else:raise AssertionError(action)
        state[q]=t['after']
        a=sum(x=='active' and offers[i]['category']=='constructed' for i,x in enumerate(state))
        r=sum(x in ('active','paused') and offers[i]['category']=='constructed' for i,x in enumerate(state))
        assert a==t['active']<=V.ACTIVE and r==t['retained']<=V.RETAINED
    for e in rec['events']:
        while t is not None and t['tick']<=e['tick']:
            assert t['tick']==e['tick'];apply(t);t=next(ts,None)
        assert e['live']==[i for i,x in enumerate(state) if x=='active' and i not in done]
        debts=[q for q in e['eligible'] if slices[q]<K.PROBE_SLICES]
        promising=[q for q in e['eligible'] if slices[q]>=K.PROBE_SLICES and hist.get(q) is not None and hist.get(0) is not None and hist[q]<hist[0]]
        assert e['debts']==debts and e['promising']==promising and e['focus_streak']==streak
        if e['kind']=='plan':available.update(e['new_offers'])
        else:
            q=e['route'];assert state[q]=='active' and q not in done
            if e['decision']=='focus':
                assert rec['mode']=='v183-focus' and q in promising and streak<V.FOCUS_QUOTA
                streak+=1
            elif e['decision']=='debt':
                assert rec['mode']!='v183-rotate' and q==min(debts)
                streak=0
            elif q!=0:streak=0
            work[q]+=e['after']-e['before'];slices[q]+=1;hist[q]=e['best_loss'];progress[q]=e['progress']
            if e['done']:done.add(q)
    while t is not None:apply(t);t=next(ts,None)
    for q,o in enumerate(offers):
        assert o['state']==state[q] and o['trials']==work[q] and o['started']==(state[q]!='new')

def main():
    jobs=read(ROOT/'cases/jobs.json');rr=[];ag={}
    for mode in V.MODES:
        records=[]
        for j in jobs:
            p=ROOT/'results'/mode/j['id'];proc=read(p/'process.json')
            rec=dict(mode=mode,id=j['id'],phase=j['phase'],description=j['description'],cpu=proc['cpu_user']+proc['cpu_system'],wall=proc['elapsed_seconds'])
            if proc['exit_code']!=0 or proc['watchdog'] or not (p/'answer.json').exists():
                rec.update(status='process_failure',paid=0)
            else:
                a=read(p/'answer.json');assert a['mode']==mode and a['input_sha256']==hashlib.sha256((ROOT/j['input']).read_bytes()).hexdigest()
                facts=replay(read(ROOT/j['input']),a)
                assert (j['phase']=='negative')==(not facts['possible'])
                (p/'replay.json').write_text(json.dumps(facts,indent=1))
                rec.update(status=a['status'],paid=a['paid'],reason=a['reason'],counts=a['counts'],**facts)
                rec.update(class_paid=a.get('class_paid',0),class_checks=len(a.get('class_checks',[])),deferred=sum(q.get('representative') is not None for q in a.get('offers',[])),direct_trials=(a.get('offers') or [{}])[0].get('trials',0))
                trans=a.get('transitions',[]);rec.update(pauses=sum(e['action']=='pause' for e in trans),resumes=sum(e['action']=='resume' for e in trans),retired=sum(e['action']=='retire' for e in trans),max_active=max((e['active'] for e in trans),default=0),max_retained=max((e['retained'] for e in trans),default=0),unprobed=sum(x['trials']==0 for x in a.get('offers',[])),constructed_started=sum(x['category']=='constructed' and x['trials']>0 for x in a.get('offers',[])))
                c=a['certificate']
                if c and c['kind']=='v180_cut':
                    rec.update(fibers=c['interface']['fibers'],dimensions=len(c['features']),feature_cost=c['feature_cost'],
                               expanded_cost=c['expanded_cost'],separator_cost=c['separator_cost'],
                               transformed=any(e[0]=='op' for e in c['features']))
            records.append(rec)
        rr+=records
        ag[mode]=dict(total=len(records),cuts=sum(r['status']=='certified_cut' for r in records),
                      obstructions=sum(r['status']=='certified_obstruction' for r in records),
                      failures=sum(r['status']=='process_failure' for r in records),
                      compressed=sum('fibers' in r and r['fibers']<r['rows'] for r in records),
                      transformed=sum(r.get('transformed',False) for r in records),
                      paid=sum(r['paid'] for r in records),cpu=sum(r['cpu'] for r in records),wall=sum(r['wall'] for r in records),
                      **{k:sum(r.get(k,0) for r in records) for k in ('checked_cut_rows','interfaces','rejected_interfaces','strict_interfaces','collision_interfaces','witnessed_skips','offers','started','events','planner_paid','search_paid','score_rows','primitive_rows','class_paid','class_checks','deferred','direct_trials','pauses','resumes','retired','unprobed','constructed_started')})
        print(mode,ag[mode],flush=True)
    (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=ag,rows=rr),indent=1))
    print('Replayed',len(rr),'records')
if __name__=='__main__':main()
