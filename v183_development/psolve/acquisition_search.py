"""V182 protected direct effort, evidence-gated acquisition and reversible route classes.
The V181 cursor and finite certificates are unchanged. Policies are supplied.
"""
import collections,time,json
from pathlib import Path
from . import growth as G,interface_search as I,joint_search as J
NEW=('v182-protected','v182-gated','v182-classes')
MODES=J.MODES+NEW
PREFIX=1024
PROBE_SLICES=2
RECHECK=16
CLASS_CAP=1500

def variants(t,i):
    a=('arg',i)
    yield a,a
    if t=='int':
        yield ('op','sub',('const','int',0),a),('op','sub',('const','int',0),a)
        yield ('op','add',a,('const','int',1)),('op','sub',a,('const','int',1))
        yield ('op','sub',a,('const','int',1)),('op','add',a,('const','int',1))
    elif t=='bool':
        yield ('op','not',a),('op','not',a)

def reversible(left,right,lt,rt,rows,m,remaining):
    """Find checked coordinate bijection by identity, negation, +/-1, not.
    left/right are original feature vectors. Every test costs row work;
    preflight complete comparison. Incomplete/missing is NOT equivalence.
    """
    if len(lt)!=len(rt) or sorted(lt)!=sorted(rt):return None,0
    n=len(rows);d=len(lt)
    budget=m.paid
    # Charge source-row evaluations of feature columns before evaluating.
    need=2*d*n
    if need>remaining or m.paid+need>m.limit:return None,0
    m.charge('class_row',need)
    lc=I.columns_of(left,rows);rc=I.columns_of(right,rows)
    mapping=[];used=set()
    for j,t in enumerate(rt):
        found=None
        for i,u in enumerate(lt):
            if i in used or t!=u:continue
            for expr,inv in variants(t,i):
                if m.paid-budget+2*n>remaining or m.paid+2*n>m.limit:return None,m.paid-budget
                m.charge('class_row',2*n)
                pred=tuple(G.vector_eval(expr,lc,n))
                # inverse substitutes the matching right-coordinate index
                ie=I.plug(inv,tuple(('arg',j) for _ in lt))
                back=tuple(G.vector_eval(ie,rc,n))
                if pred==tuple(rc[j]) and back==tuple(lc[i]):
                    found=(i,expr,ie);break
            if found:break
        if not found:return None,m.paid-budget
        i,expr,ie=found;used.add(i);mapping.append((j,i,expr,ie))
    forward=tuple(x[2] for x in mapping)
    inverse=tuple(next(x[3] for x in mapping if x[1]==i) for i in range(d))
    return dict(forward=forward,inverse=inverse),m.paid-budget

class ProtectedPlanner(J.Planner):
    def step_limited(self,quantum,allowance):
        start=self.m.paid
        self.m.limit=min(self.m.cap,start+allowance,start+max(0,self.m.cap//J.PLAN_DIVISOR-self.paid))
        try:
            while not self.done and self.m.paid-start<quantum:self._one()
        except I.PlanStop:self.done=True
        except G.SearchStop:self.done=True;raise
        finally:self.paid+=self.m.paid-start;self.m.limit=self.m.cap
        return self.m.paid-start

def solve(task,mode,budget=6,cap=30000,max_cost=5):
    if mode in J.MODES:return J.solve(task,mode,budget,cap,max_cost)
    if mode not in NEW or cap<1 or max_cost<1 or budget<=0:raise G.Invalid('V182 mode or budget')
    gated=mode!='v182-protected';classes=mode=='v182-classes'
    m=I.Meter(cap,time.monotonic()+budget)
    start=time.monotonic();_,types,rows,obs=I.problem(task);n=len(rows)
    trace=[];skips=[];events=[];offers=[];registry={};started=[];checks=[]
    planner=None;cert=None;reason='unresolved';class_paid=0;initial=0;target=0
    def offer(f,ft,groups,facts,category):
        nonlocal class_paid
        if not f:return
        key=G.canon(f)
        if key in registry:return
        rid=len(offers)
        route=dict(id=rid,features=f,types=ft,groups=groups,facts=facts,category=category,cursor=None,
                   last=-1,progress=0,slices=0,representative=None)
        registry[key]=rid;offers.append(route)
        if classes and rid:
            for q in offers[:rid]:
                if q['representative'] is not None or facts['fibers']!=q['facts']['fibers']:continue
                if sorted(ft)!=sorted(q['types']):continue
                remaining=CLASS_CAP-class_paid
                if remaining<=0:break
                prior=m.paid
                try:proof,spent=reversible(q['features'],f,q['types'],ft,rows,m,remaining)
                finally:class_paid+=m.paid-prior
                checks.append(dict(representative=q['id'],route=rid,paid=spent,proof=proof))
                if proof:
                    route['representative']=q['id'];break
    def rank(r):return (r['facts']['fibers'],sum(G.cost(e) for e in r['features']),len(r['features']),r['id'])
    def admit():
        for category,limit in [('raw',J.MAX_RAW_STARTED-1),('constructed',J.MAX_CONSTRUCTED_STARTED)]:
            old=sum(offers[i]['category']==category for i in started)
            if old>=limit:continue
            pending=[q for q in offers if q['category']==category and q['cursor'] is None and q['representative'] is None]
            if pending:
                q=min(pending,key=rank)
                q['cursor']=J.Cursor(q['types'],q['groups'],cap,max_cost);started.append(q['id'])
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
            direct=offers[0];direct['cursor']=J.Cursor(types,groups,cap,max_cost);started.append(0)
            planner=ProtectedPlanner(types,rows,obs,m,raw,offer,trace,skips)
            initial=m.paid;target=(cap-initial)//2;prefix=min(PREFIX,target)
            tick=0;last_plan=-J.PLAN_PERIOD;last_progress=0;stall=0
            while m.paid<cap:
                G.check_time(m.deadline);admit()
                dc=direct['cursor'];dp=dc.paid
                live=[offers[i] for i in started if not offers[i]['cursor'].done]
                if not live and planner.done:break
                exp=m.paid-initial-dp
                # Hard paid reserve, relaxed only if direct exhausted.
                reserve=0 if dc.done else max(0,target-dp)
                allowance=max(0,cap-m.paid-reserve)
                alternatives=[q for q in live if q['id']!=0]
                eligible=[q for q in alternatives if not gated or q['slices']<PROBE_SLICES or dc.done or
                    (q['cursor'].loss is not None and (dc.loss is None or q['cursor'].loss<dc.loss or
                    (q['cursor'].loss==dc.loss and q['progress']>0))) or tick-q['last']>=RECHECK]
                force=(not dc.done and (dp<prefix or exp>=dp or allowance==0))
                want_plan=(not planner.done and allowance>0 and (not live or
                   (tick-last_plan>=J.PLAN_PERIOD or (last_progress<=0 and tick-last_plan>=2))))
                if gated and not dc.done:
                    want_plan=want_plan and stall>=2
                choice=None;why=''
                if force:choice=direct;why='protected_direct'
                elif want_plan:why='plan'
                else:
                    candidates=eligible+([direct] if not dc.done else [])
                    if candidates:
                        choice=min(candidates,key=lambda q:route_rank(q,tick));why='rank'
                    elif not planner.done and allowance>0:why='plan_no_live'
                    else:break
                before=m.paid
                meta=dict(direct_before=dp,other_before=exp,reserve=reserve,allowance=allowance,stall=stall,
                          eligible=[q['id'] for q in eligible],live=[q['id'] for q in live],decision=why)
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
        cur=q['cursor']
        records.append(dict(id=q['id'],features=q['features'],category=q['category'],facts=q['facts'],started=cur is not None,
            representative=q['representative'],trials=cur.paid if cur else 0,forward=cur.forward if cur else 0,probe=cur.probes if cur else 0,
            primitive_rows=cur.rows_eval if cur else 0,score_rows=cur.score_rows if cur else 0,
            best_loss=cur.loss if cur else None,best_program=cur.best if cur else None,layers_completed=cur.layers_completed if cur else 0))
    return dict(kind='v182_acquisition_experiment',task_digest=G.digest(task),mode=mode,status=status,certificate=cert,
        verification=I.verify(task,cert) if cert else None,reason=reason,budget=budget,cap=cap,paid=m.paid,counts=dict(m.count),
        trace=trace,witness_skips=skips,offers=records,events=events,planner_paid=planner.paid if planner else 0,
        class_paid=class_paid,class_checks=checks,initial_paid=initial,direct_target=target,elapsed=time.monotonic()-start)

def solve_contract(path,budget,mode,trial_cap=30000,max_cost=5):
    task=json.loads(Path(path).read_text());rec=solve(task,mode,budget,trial_cap,max_cost)
    rec['input_sha256']=G.hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return rec,'V182 '+mode+' '+rec['status']
