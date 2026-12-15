"""V181: joint finite interface acquisition and resumable separator search.

All operations and exact fiber/transport certificates are inherited. A
cursor yields one paid candidate at a time, retaining the register, cost
layer, root-probe iterator and observed best literal-contract loss.
The controller's scheduling is supplied, not learned, and no loss other
than zero plus full replay proves a cut.
"""
import collections,itertools,json,math,time
from pathlib import Path
from . import growth as G,interface_search as I
MODES=('v180-direct','v180-raw','v180-witness','v181-direct','v181-fixed','v181-adaptive')
QUANTUM=256
MAX_RAW_STARTED=4
MAX_CONSTRUCTED_STARTED=8
PLAN_DIVISOR=3
PLAN_PERIOD=4
AGE_LIMIT=12

class Cursor:
    def __init__(self,types,groups,cap,max_cost=5):
        self.types=tuple(types);self.rows=tuple(groups);self.flags=tuple(groups.values())
        self.n=len(self.rows);self.cap=cap;self.max_cost=max_cost
        self.reg=collections.defaultdict(list);self.seen={t:set() for t in G.TYPE}
        self.tested=set();self.probed=set();self.paid=0;self.rows_eval=0;self.score_rows=0
        self.best=None;self.loss=None;self.hit=None;self.done=False
        self.probes=0;self.forward=0;self.layers_completed=0;self.stream=self._stream()
    def _arguments(self,rule,k):
        name,ins,t=rule
        for ks in G.comps(k-1,len(ins)):
            pools=[self.reg[ty,c] for ty,c in zip(ins,ks)]
            if all(pools):
                yield ks,pools
    def _combos(self,name,pools):
        for args in itertools.product(*pools):
            es=tuple(a[0] for a in args)
            if name in G.COMMUTATIVE and G.canon(es[0])>G.canon(es[1]):continue
            yield ('op',name,*es),tuple(a[1] for a in args)
    def _stream(self):
        for i,t in enumerate(self.types):
            yield t,('arg',i),tuple(row[i] for row in self.rows),0,False,False
        for t,v in [('int',0),('int',1),('int',-1),('bool',False),('bool',True)]:
            yield t,('const',t,v),(v,)*self.n,0,False,False
        rules=[(name,*sig) for name,sig in G.PRIMITIVES.items()]
        for depth in range(1,self.max_cost+1):
            completed=depth-1
            jobs=[]
            for ri,rule in enumerate(rules):
                name,ins,t=rule
                if t!='bool':continue
                for k in range(completed+1,self.max_cost+1):
                    for ks,pools in self._arguments(rule,k):
                        if max(ks,default=0)>completed or (ri,ks) in self.probed:continue
                        jobs.append((k,math.prod(map(len,pools)),ri,ks,pools))
            jobs.sort(key=lambda x:(x[0],x[1],x[2],x[3]))
            left=max(1,self.cap//(2*self.max_cost))
            for ji,(k,_,ri,ks,pools) in enumerate(jobs):
                if left<=0:break
                allowance=max(1,left//(len(jobs)-ji));used=0
                self.probed.add((ri,ks))
                for e,vs in self._combos(rules[ri][0],pools):
                    if used>=allowance:break
                    used+=1
                    yield 'bool',e,vs,k,True,True
                left-=used
            for rule in rules:
                name,ins,t=rule
                for ks,pools in self._arguments(rule,depth):
                    for e,vs in self._combos(name,pools):
                        yield t,e,vs,depth,False,True
            self.layers_completed=depth
    def _loss(self,v):
        self.score_rows+=len(v)
        violation=sum(g['bad'] if x else g['a'] for x,g in zip(v,self.flags))
        ext=any(x and g['mid'] for x,g in zip(v,self.flags))
        rest=any(not x and g['mid'] for x,g in zip(v,self.flags))
        return violation+int(not ext)+int(not rest)
    def step(self,m,quantum=QUANTUM):
        before=self.paid
        while self.paid-before<quantum and m.paid<m.cap and not self.done:
            G.check_time(m.deadline)
            item=next(self.stream,None)
            if item is None:self.done=True;break
            t,e,v,k,probe,apply=item
            m.charge('separator_trial');self.paid+=1
            if probe:self.probes+=1
            else:self.forward+=1
            if apply:
                v=G.vector_op(e[1],v);self.rows_eval+=self.n
            if not probe:
                if v in self.seen[t]:continue
                self.seen[t].add(v);self.reg[t,k].append((e,v))
            if t=='bool' and v not in self.tested:
                self.tested.add(v);loss=self._loss(v)
                if self.loss is None or loss<self.loss:
                    self.loss=loss;self.best=e
                if loss==0:self.hit=e;self.done=True;break
        return self.paid-before

def verify_best(task,features,program):
    """Independent from the quotient scoring; expand against original rows."""
    _,types,rows,obs=I.problem(task);ft=tuple(G.infer(e,types,{}) for e in features)
    if G.infer(program,ft,{})!='bool':raise G.Invalid('loss type')
    flat=I.plug(program,features);vs=tuple(tuple(row[i] for row in rows) for i in range(len(types)))
    v=G.vector_eval(flat,vs,len(rows));a,b,c=obs
    return sum(int((x and not y) or ((y or z) and not w)) for x,y,z,w in zip(a,v,b,c))+int(not any(y and w and not x for x,y,w in zip(a,v,c)))+int(not any(w and not x and not y for x,y,w in zip(a,v,c)))

class Planner:
    def __init__(self,types,rows,obs,m,raw,offer,trace,skips):
        self.types,self.rows,self.obs,self.m,self.raw=types,rows,obs,m,raw
        self.offer,self.trace,self.skips=offer,trace,skips
        self.phase='raw';self.done=False
        self.raw_jobs=iter(ids for k in range(len(raw)) for ids in itertools.combinations(range(len(raw)),k))
        self.pool=None;self.current=();self.parent_facts=None;self.depth=0
        self.order=[];self.pos=0;self.best_invalid=None;self.any_feasible=False
        self.paid=0
    def _inspect(self,pool,ids,category):
        f=tuple(pool[i]['expression'] for i in ids)
        facts,groups=I.partition([pool[i]['column'] for i in ids],self.obs,self.m)
        self.trace.append(dict(features=f,facts=facts,category=category))
        if facts['status']=='feasible':
            self.offer(f,tuple(pool[i]['type'] for i in ids),groups,facts,category)
        return facts
    def _rank(self,ids,f):
        return (f['collision_pairs'],f['strict_deficit'],f['fibers'],sum(self.pool[i]['cost'] for i in ids),len(ids),ids)
    def _one(self):
        if self.phase=='raw':
            ids=next(self.raw_jobs,None)
            if ids is None:self.phase='pool';return
            facts=self._inspect(self.raw,ids,'raw')
            if not ids:self.parent_facts=facts
        elif self.phase=='pool':
            # Build the inherited bounded feature catalogue once; paid in full.
            self.pool=I.pool_of(self.types,self.rows,self.m)
            self.order=sorted(range(len(self.pool)),key=lambda i:(self.pool[i]['classes'],self.pool[i]['cost'],i))
            self.phase='constructed';self.depth=1
        elif self.phase=='constructed':
            if self.pos>=len(self.order):
                if self.any_feasible or self.best_invalid is None or self.depth>=I.MAX_DIM:
                    self.done=True;return
                _,self.current,self.parent_facts=self.best_invalid
                self.depth+=1;self.pos=0;self.best_invalid=None;self.any_feasible=False;return
            i=self.order[self.pos];self.pos+=1
            if i in self.current:return
            witness=self.parent_facts.get('witness') if self.parent_facts else None
            if witness is not None:
                a,b=witness;self.m.charge('witness_test')
                if self.pool[i]['column'][a]==self.pool[i]['column'][b]:
                    self.skips.append(dict(parent=tuple(self.pool[j]['expression'] for j in self.current),candidate=self.pool[i]['expression'],witness=witness))
                    return
            ids=tuple(sorted((*self.current,i)))
            facts=self._inspect(self.pool,ids,'constructed')
            if facts['status']=='feasible':self.any_feasible=True
            else:
                rank=self._rank(ids,facts)
                if self.best_invalid is None or rank<self.best_invalid[0]:
                    self.best_invalid=(rank,ids,facts)
    def step(self,quantum):
        start=self.m.paid
        # Cap is cumulative for planner, independent of interleaving.
        self.m.limit=min(self.m.cap,self.m.paid+max(0,self.m.cap//PLAN_DIVISOR-self.paid))
        try:
            while not self.done and self.m.paid-start<quantum:
                self._one()
        except I.PlanStop:self.done=True
        except G.SearchStop:self.done=True;raise
        finally:
            self.paid+=self.m.paid-start;self.m.limit=self.m.cap
        return self.m.paid-start

def solve(task,mode,budget=6,cap=30000,max_cost=5):
    if mode not in MODES or cap<1 or max_cost<1 or budget<=0:raise G.Invalid('V181 mode or budget')
    if mode.startswith('v180-'):
        r=I.solve(task,{'v180-direct':'direct','v180-raw':'raw-subsets','v180-witness':'witness'}[mode],budget,cap,max_cost)
        r['baseline_mode']=r['mode'];r['mode']=mode;return r
    start=time.monotonic();m=I.Meter(cap,start+budget)
    _,types,rows,obs=I.problem(task);n=len(rows)
    trace=[];skips=[];events=[];offers=[];registry={};started=[]
    planner=None;cert=None;reason='unresolved'
    def offer(f,ft,groups,facts,category):
        if not f:return
        key=G.canon(f)
        if key in registry:return
        rid=len(offers)
        route=dict(id=rid,features=f,types=ft,groups=groups,facts=facts,category=category,cursor=None,
                   last=-1,progress=0,previous_loss=None,slices=0)
        registry[key]=rid;offers.append(route)
    def rank(r):return (r['facts']['fibers'],sum(G.cost(e) for e in r['features']),len(r['features']),r['id'])
    def admit():
        for category,limit in [('raw',MAX_RAW_STARTED-1),('constructed',MAX_CONSTRUCTED_STARTED)]:
            old=sum(offers[i]['category']==category for i in started)
            if old>=limit:continue
            pending=[r for r in offers if r['category']==category and r['cursor'] is None]
            if pending:
                r=min(pending,key=rank)
                r['cursor']=Cursor(r['types'],r['groups'],cap,max_cost);started.append(r['id'])
    try:
        bad=I.global_obstruction(obs,m)
        if bad:cert=dict(kind='v180_global_obstruction',task_digest=G.digest(task),obstruction=bad);reason='certified global obstruction'
        else:
            raw=I.raw_pool(types,rows,m)
            f=tuple(x['expression'] for x in raw)
            facts,groups=I.partition([x['column'] for x in raw],obs,m)
            trace.append(dict(features=f,facts=facts,category='direct'))
            offer(f,types,groups,facts,'direct')
            r=offers[0];r['cursor']=Cursor(types,groups,cap,max_cost);started.append(0)
            planner=Planner(types,rows,obs,m,raw,offer,trace,skips)
            if mode=='v181-direct':planner.done=True
            tick=0;last_plan=-PLAN_PERIOD;last_progress=0
            while m.paid<cap:
                G.check_time(m.deadline)
                admit()
                live=[offers[i] for i in started if not offers[i]['cursor'].done]
                if not live and planner.done:break
                if tick==0:choice=r
                elif not live:choice=None
                elif planner.done:choice=min(live,key=lambda q:q['last']) if mode!='v181-adaptive' else None
                else:
                    want_plan=tick-last_plan>=PLAN_PERIOD or (mode=='v181-adaptive' and last_progress<=0 and tick-last_plan>=2)
                    choice=None if want_plan else min(live,key=lambda q:q['last']) if mode!='v181-adaptive' else None
                # Adaptive route rank: newly acquired probe, age fairness,
                # best actually observed loss and recent paid-slice progress.
                # A planner decision is independent of route ranking.
                plan_turn=(tick>0 and not planner.done and (not live or tick-last_plan>=PLAN_PERIOD or (mode=='v181-adaptive' and last_progress<=0 and tick-last_plan>=2)))
                if tick==0:plan_turn=False
                if not plan_turn and mode=='v181-adaptive' and tick>0:
                    if not live:break
                    unprobed=[q for q in live if q['slices']==0]
                    stale=[q for q in live if tick-q['last']>=AGE_LIMIT]
                    if unprobed:choice=min(unprobed,key=rank)
                    elif stale:choice=min(stale,key=lambda q:q['last'])
                    else:choice=min(live,key=lambda q:(q['cursor'].loss if q['cursor'].loss is not None else n+2,-q['progress'],q['cursor'].paid,q['id']))
                before=m.paid
                if plan_turn:
                    prev=len(offers)
                    try:planner.step(QUANTUM)
                    finally:
                        last_plan=tick
                        events.append(dict(tick=tick,kind='plan',before=before,after=m.paid,new_offers=list(range(prev,len(offers))),phase=planner.phase,done=planner.done))
                elif choice is not None:
                    cur=choice['cursor'];prev=cur.loss
                    try:cur.step(m)
                    finally:
                        new=cur.loss
                        change=(prev if prev is not None else n+2)-(new if new is not None else n+2)
                        choice['progress']=change;last_progress=change;choice['last']=tick;choice['slices']+=1
                        events.append(dict(tick=tick,kind='probe',route=choice['id'],before=before,after=m.paid,
                            best_loss=cur.loss,best_program=cur.best,progress=change,done=cur.done,hit=cur.hit is not None))
                    if cur.hit is not None:
                        cert=I.make_cert(task,types,rows,obs,choice['features'],cur.hit);reason='certified cut';break
                else:break
                tick+=1
            if cert is None:reason='paid cap' if m.paid>=cap else 'portfolio exhausted'
    except G.SearchStop as e:reason=str(e)
    status='certified_cut' if cert and cert['kind']=='v180_cut' else 'certified_obstruction' if cert else 'unresolved'
    evidence=I.verify(task,cert) if cert else None
    records=[]
    for q in offers:
        cur=q['cursor']
        records.append(dict(id=q['id'],features=q['features'],category=q['category'],facts=q['facts'],started=cur is not None,
            trials=cur.paid if cur else 0,forward=cur.forward if cur else 0,probe=cur.probes if cur else 0,
            primitive_rows=cur.rows_eval if cur else 0,score_rows=cur.score_rows if cur else 0,
            best_loss=cur.loss if cur else None,best_program=cur.best if cur else None,layers_completed=cur.layers_completed if cur else 0))
    return dict(kind='v181_joint_experiment',task_digest=G.digest(task),mode=mode,status=status,
                certificate=cert,verification=evidence,reason=reason,budget=budget,cap=cap,
                paid=m.paid,counts=dict(m.count),trace=trace,witness_skips=skips,offers=records,
                events=events,planner_paid=planner.paid if planner else 0,
                elapsed=time.monotonic()-start)
def solve_contract(path,budget,mode,trial_cap=30000,max_cost=5):
    task=json.loads(Path(path).read_text());rec=solve(task,mode,budget,trial_cap,max_cost)
    rec['input_sha256']=G.hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return rec,'V181 '+mode+' '+rec['status']
