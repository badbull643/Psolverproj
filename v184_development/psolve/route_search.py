"""V183 dynamically rotate constructed routes with a bounded retained cursor pool.
V182 planner, cursor and certificates unchanged. Retired routes are not impossibilities.
"""
import collections,time,json
from pathlib import Path
from . import growth as G,interface_search as I,joint_search as J,acquisition_search as K
NEW=('v183-rotate','v183-debt','v183-focus')
MODES=('v180-raw','v180-witness','v181-direct','v181-adaptive','v182-gated')+NEW
ACTIVE=J.MAX_CONSTRUCTED_STARTED
RETAINED=2*ACTIVE
RESUME_AGE=8
FOCUS_QUOTA=4

def snapshot(q):
    cur=q['cursor']
    if cur is None:return q.get('snapshot',{})
    return dict(trials=cur.paid,forward=cur.forward,probe=cur.probes,primitive_rows=cur.rows_eval,score_rows=cur.score_rows,
        best_loss=cur.loss,best_program=cur.best,layers_completed=cur.layers_completed,done=cur.done)

def solve(task,mode,budget=6,cap=30000,max_cost=5):
    if mode in K.MODES:return K.solve(task,mode,budget,cap,max_cost)
    if mode not in NEW or cap<1 or max_cost<1 or budget<=0:raise G.Invalid('V183 mode or budget')
    gated=True;debt=mode!='v183-rotate';focus=mode=='v183-focus'
    m=I.Meter(cap,time.monotonic()+budget)
    start=time.monotonic();_,types,rows,obs=I.problem(task);n=len(rows)
    trace=[];skips=[];events=[];offers=[];registry={};transitions=[]
    planner=None;cert=None;reason='unresolved';initial=0;target=0
    def offer(f,ft,groups,facts,category):
        if not f:return
        key=G.canon(f)
        if key in registry:return
        rid=len(offers);registry[key]=rid
        offers.append(dict(id=rid,features=f,types=ft,groups=groups,facts=facts,category=category,cursor=None,
            last=-1,progress=0,slices=0,state='new',activation_slices=0,paused_at=-1,snapshot={}))
    def rank(r):return (r['facts']['fibers'],sum(G.cost(e) for e in r['features']),len(r['features']),r['id'])
    def slots(state):return [q for q in offers if q['category']=='constructed' and q['state']==state]
    def transition(q,action,tick):
        old=q['state'];cur=q['cursor']
        if action=='admit':
            assert old=='new';q['cursor']=J.Cursor(q['types'],q['groups'],cap,max_cost);q['state']='active'
            q['activation_slices']=q['slices']
        elif action=='pause':
            assert old=='active' and cur is not None and not cur.done
            q['state']='paused';q['paused_at']=tick
        elif action=='resume':
            assert old=='paused' and cur is not None and not cur.done
            q['state']='active';q['activation_slices']=q['slices']
        else:
            assert action in ('retire','complete') and cur is not None
            q['snapshot']=snapshot(q);q['cursor']=None;q['state']='retired' if action=='retire' else 'completed'
        retained=len(slots('active'))+len(slots('paused'))
        transitions.append(dict(tick=tick,route=q['id'],action=action,before=old,after=q['state'],
            trials=snapshot(q).get('trials',0),slices=q['slices'],active=len(slots('active')),retained=retained))
        assert retained<=RETAINED and len(slots('active'))<=ACTIVE
    def loss(q):
        v=snapshot(q).get('best_loss');return v if v is not None else n+2
    def victim_key(q):return (loss(q),-q['progress'],snapshot(q).get('trials',0),q['id'])
    def admit(tick):
        raw=[q for q in offers if q['category']=='raw' and q['state']!='new']
        if len(raw)<J.MAX_RAW_STARTED-1:
            pending=[q for q in offers if q['category']=='raw' and q['state']=='new']
            if pending:transition(min(pending,key=rank),'admit',tick)
        for q in slots('active'):
            if q['cursor'].done:transition(q,'complete',tick)
        active=slots('active');paused=slots('paused');pending=slots('new')
        # Minimum 2 paid slices per activation before normal displacement.
        swappable=[q for q in active if q['slices']-q['activation_slices']>=K.PROBE_SLICES]
        if pending:
            candidate=min(pending,key=lambda q:q['id'])
            if len(active)>=ACTIVE:
                if not swappable:return
                transition(max(swappable,key=victim_key),'pause',tick)
            if len(slots('active'))+len(slots('paused'))>=RETAINED:
                transition(max(slots('paused'),key=victim_key),'retire',tick)
            transition(candidate,'admit',tick)
        elif paused:
            candidate=min(paused,key=lambda q:(loss(q),-q['progress'],q['paused_at'],q['id']))
            if len(active)<ACTIVE:transition(candidate,'resume',tick)
            elif swappable:
                victim=max(swappable,key=victim_key)
                if loss(candidate)<loss(victim) or tick-candidate['paused_at']>=RESUME_AGE:
                    transition(victim,'pause',tick);transition(candidate,'resume',tick)
    def route_rank(q,tick):
        if q['slices']==0:return (0,rank(q))
        if tick-q['last']>=J.AGE_LIMIT:return (1,q['last'])
        return (2,q['cursor'].loss if q['cursor'].loss is not None else n+2,-q['progress'],q['cursor'].paid,q['id'])
    try:
        bad=I.global_obstruction(obs,m)
        if bad:cert=dict(kind='v180_global_obstruction',task_digest=G.digest(task),obstruction=bad);reason='certified global obstruction'
        else:
            raw=I.raw_pool(types,rows,m);f=tuple(q['expression'] for q in raw)
            facts,groups=I.partition([q['column'] for q in raw],obs,m)
            trace.append(dict(features=f,facts=facts,category='direct'));offer(f,types,groups,facts,'direct')
            direct=offers[0];transition(direct,'admit',0)
            planner=K.ProtectedPlanner(types,rows,obs,m,raw,offer,trace,skips)
            initial=m.paid;target=(cap-initial)//2;prefix=min(K.PREFIX,target)
            tick=0;last_plan=-J.PLAN_PERIOD;last_progress=0;stall=0;streak=0
            while m.paid<cap:
                G.check_time(m.deadline);admit(tick)
                dc=direct['cursor'];dp=dc.paid
                live=[q for q in offers if q['state']=='active' and not q['cursor'].done]
                if not live and planner.done:break
                exp=m.paid-initial-dp
                # Hard paid reserve, relaxed only if direct exhausted.
                reserve=0 if dc.done else max(0,target-dp)
                allowance=max(0,cap-m.paid-reserve)
                alternatives=[q for q in live if q['id']!=0]
                eligible=[q for q in alternatives if not gated or q['slices']<K.PROBE_SLICES or dc.done or
                    (q['cursor'].loss is not None and (dc.loss is None or q['cursor'].loss<dc.loss or
                    (q['cursor'].loss==dc.loss and q['progress']>0))) or tick-q['last']>=K.RECHECK]
                force=(not dc.done and (dp<prefix or exp>=dp or allowance==0))
                want_plan=(not planner.done and allowance>0 and (not live or
                   (tick-last_plan>=J.PLAN_PERIOD or (last_progress<=0 and tick-last_plan>=2))))
                if gated and not dc.done:
                    want_plan=want_plan and stall>=2
                choice=None;why='';debts=[q for q in eligible if q['slices']<K.PROBE_SLICES]
                promising=[q for q in eligible if q['slices']>=K.PROBE_SLICES and q['cursor'].loss is not None and dc.loss is not None and q['cursor'].loss<dc.loss]
                if force:choice=direct;why='protected_direct'
                elif want_plan:why='plan'
                elif focus and promising and streak<FOCUS_QUOTA:
                    choice=min(promising,key=victim_key);why='focus'
                elif debt and debts:
                    choice=min(debts,key=lambda q:q['id']);why='debt'
                else:
                    candidates=eligible+([direct] if not dc.done else [])
                    if candidates:
                        choice=min(candidates,key=lambda q:route_rank(q,tick));why='rank'
                    elif not planner.done and allowance>0:why='plan_no_live'
                    else:break
                before=m.paid
                meta=dict(direct_before=dp,other_before=exp,reserve=reserve,allowance=allowance,stall=stall,
                          eligible=[q['id'] for q in eligible],live=[q['id'] for q in live],decision=why,debts=[q['id'] for q in debts],promising=[q['id'] for q in promising],focus_streak=streak)
                if choice is None:
                    prev=len(offers)
                    try:planner.step_limited(J.QUANTUM,allowance)
                    finally:
                        last_plan=tick
                        events.append(dict(tick=tick,kind='plan',before=before,after=m.paid,new_offers=list(range(prev,len(offers))),phase=planner.phase,done=planner.done,**meta))
                else:
                    cur=choice['cursor'];prev=cur.loss
                    quantum=J.QUANTUM if choice['id']==0 else min(J.QUANTUM,allowance)
                    if choice['id']==0 and dp<prefix:quantum=min(quantum,prefix-dp)
                    if quantum<=0:break
                    try:cur.step(m,quantum)
                    finally:
                        new=cur.loss;change=(prev if prev is not None else n+2)-(new if new is not None else n+2)
                        choice['progress']=change;last_progress=change;choice['last']=tick;choice['slices']+=1
                        if choice['id']==0:stall=0 if change>0 else stall+1
                        elif why=='focus':streak+=1
                        else:streak=0
                        events.append(dict(tick=tick,kind='probe',route=choice['id'],before=before,after=m.paid,
                            best_loss=cur.loss,best_program=cur.best,progress=change,done=cur.done,hit=cur.hit is not None,**meta))
                    if cur.hit is not None:
                        cert=I.make_cert(task,types,rows,obs,choice['features'],cur.hit);reason='certified cut';break
                tick+=1
            if cert is None:reason='paid cap' if m.paid>=cap else 'portfolio exhausted'
    except G.SearchStop as e:reason=str(e)
    status='certified_cut' if cert and cert['kind']=='v180_cut' else 'certified_obstruction' if cert else 'unresolved'
    records=[]
    for q in offers:
        z=snapshot(q)
        records.append(dict(id=q['id'],features=q['features'],category=q['category'],facts=q['facts'],started=q['state']!='new',
            state=q['state'],representative=None,trials=z.get('trials',0),forward=z.get('forward',0),probe=z.get('probe',0),
            primitive_rows=z.get('primitive_rows',0),score_rows=z.get('score_rows',0),best_loss=z.get('best_loss'),
            best_program=z.get('best_program'),layers_completed=z.get('layers_completed',0)))
    return dict(kind='v183_route_experiment',task_digest=G.digest(task),mode=mode,status=status,certificate=cert,
        verification=I.verify(task,cert) if cert else None,reason=reason,budget=budget,cap=cap,paid=m.paid,counts=dict(m.count),
        trace=trace,witness_skips=skips,offers=records,events=events,planner_paid=planner.paid if planner else 0,
        class_paid=0,class_checks=[],initial_paid=initial,direct_target=target,transitions=transitions,elapsed=time.monotonic()-start)

def solve_contract(path,budget,mode,trial_cap=30000,max_cost=5):
    task=json.loads(Path(path).read_text());rec=solve(task,mode,budget,trial_cap,max_cost)
    rec['input_sha256']=G.hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return rec,'V183 '+mode+' '+rec['status']
