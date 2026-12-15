"""V147: retained agenda lanes, transport obligations and allocation as tasks.

No change to the existing mathematical operations, Agenda or certificate
checker. This opt-in adapter splits the old Lane.slice at its actual
proof boundary. One completed slice is the parity unit; proof work is
now a separately dispatched exact request. Runtime limits are explicit.
"""
from dataclasses import dataclass
from . import task_population as Q, task_capabilities as K, terms as T, reasoning as R
from . import compose_agenda as A,budget_naming as B,symbolic_control as M
import time

# Public lane projection: phase, available, trials, gain, queue, score,
# requested portable proof descriptor (or None).
PHASE,AVAILABLE,TRIALS,GAIN,QUEUE,SCORE,REQUEST=range(7)
def sources(cs):
    return tuple((Q.term_data(c.source),tuple(sorted(c.parameters.items()))) for c in cs)
def contexts(cohort,limits):
    return [A.context(R.decode(t),dict(p),limits['assignment_cap']) for t,p in cohort]
def lane_descriptor(cohort,arm,depth=0):
    return Q.descriptor('lane',R.decode(cohort[0][0]),dict(cohort[0][1]),options={'cohort':cohort,'arm':arm},depth=depth)
def proof_descriptor(cohort,expanded,depth=1):
    return Q.descriptor('transport',R.decode(cohort[0][0]),dict(cohort[0][1]),
                        options={'cohort':cohort,'expanded':Q.freeze(R.encode(expanded))},depth=depth)

class RetainedLane:
    def __init__(self,cs,registry,limits):
        self.cs=cs;self.reg=registry
        self.a=B.Agenda(cs,registry,limits['max_cost'],limits['register_cap'],limits['agenda_cap'])
        self.best=None;self.available=True;self.phase='ready';self.checked_probes=0
        self.pending=None;self.candidates=[];self.pos=0;self.request=None;self.last=None;self.before=None
    def public(self):
        return (self.phase,self.available,self.a.trials,0 if self.last is None else self.last['gain'],
                len(self.a.heap),M.score(self.best),self.request)
    def finish(self):
        s=self.pending;used=s['trials']-self.previous;self.available=s['reason'] not in ('retained_agenda_exhausted','register_cutoff')
        self.last=dict(consumed=used,spent=self.a.trials,available=self.available,queue=s['queue'],
            generated=s['generated'],reason=s['reason'],reasons=s['reasons'],best=self.best,
            checked_probes=self.checked_probes,expanded=s['accepted'],errors=s['errors'],
            gain=int(M.better(M.score(self.best),self.before)))
        self.pending=None;self.candidates=[];self.pos=0;self.request=None;self.phase='ready'
    def next_candidate(self,cohort,depth):
        if self.pos>=len(self.candidates) or not M.better(M.score(self.candidates[self.pos]),M.score(self.best)):
            self.finish();return
        v=self.candidates[self.pos];z=R.decode(v['expanded'])
        p=self.reg.program(self.cs[0],R.decode(v['surface']))
        if p!=A.distill(self.cs[0],z):raise ValueError('surface expansion mismatch')
        self.request=proof_descriptor(cohort,z,depth+1);self.phase='checking'
    def search(self,n,cohort,depth):
        if self.phase!='ready' or not self.available or not 1<=n:raise ValueError('invalid lane slice')
        self.previous=self.a.trials;self.before=M.score(self.best)
        self.pending=self.a.advance(self.a.max_cost,self.previous+n)
        self.candidates=sorted((v for v in self.a.valid if v['transportable']),key=lambda v:(M.score(v),v['trial']))
        self.pos=0;self.next_candidate(cohort,depth)
    def consume(self,result,new,cohort,depth):
        if self.phase!='checking':raise ValueError('no pending transport')
        v=self.candidates[self.pos];p=A.distill(self.cs[0],R.decode(v['expanded']))
        if p!=result['program'] or len(result['checks'])!=len(self.cs):raise ValueError('foreign proof')
        self.checked_probes+=int(new)
        if all('certificate' in x for x in result['checks']):
            self.best=v;self.finish();return
        self.pos+=1;self.next_candidate(cohort,depth)

class LaneCapabilities(K.Capabilities):
    def __init__(self,limits,library):
        super().__init__(limits,library);self.grants={};self.pop=None
    def handlers(self):
        return {**super().handlers(),'lane':self.lane,'transport':self.transport}
    def cohort(self,d):
        co=dict(d[Q.OPTIONS])['cohort']
        if not co or co[0]!=(d[Q.GOAL],d[Q.ENV]):raise ValueError('cohort binding mismatch')
        return co
    def transport(self,d,ins,continuation,spent):
        if ins or continuation is not None:raise ValueError('closed transport request')
        co=self.cohort(d);cs=contexts(co,self.limits)
        expanded=R.decode(dict(d[Q.OPTIONS])['expanded']);p=A.distill(cs[0],expanded);checks=[]
        for c in cs:
            try:
                cert=A.certificate(c,p);A.verify(cert);checks.append(dict(certificate=cert))
            except (A.Unsupported,ValueError,TypeError) as e:checks.append(dict(rejection=str(e)))
        result=dict(program=p,checks=checks)
        return Q.Step('done',len(cs),result=result,public=('transport',all('certificate' in x for x in checks),Q.result_digest(result)))
    def lane(self,d,ins,continuation,spent):
        if ins:raise ValueError('lane cannot have completed dependencies')
        i=Q.digest(d);co=self.cohort(d);cmd=self.grants.pop(i,None)
        if cmd is None:raise ValueError('lane requires a bounded grant')
        l=continuation
        if l is None:
            if cmd[0]!='search':raise ValueError('unopened lane')
            l=RetainedLane(contexts(co,self.limits),self.registry(dict(d[Q.OPTIONS])['arm']),self.limits)
        if cmd[0]=='search':
            if type(cmd[1]) is not int or not 1<=cmd[1]<=self.limits['quantum']:raise ValueError('invalid quantum')
            l.search(cmd[1],co,d[Q.DEPTH])
        elif cmd[0]=='proof':
            req=Q.digest(l.request);pid,new=cmd[1:];r=self.pop.records[pid]
            if pid!=req or r.spec!=l.request or r.status!='done' or r.spec[Q.KIND]!='transport':raise ValueError('unmatched transport task')
            l.consume(r.result,new,co,d[Q.DEPTH])
        else:raise ValueError('bad grant')
        # One work unit = one lane transition, not one construction trial.
        # Actual cumulative trials are publicly reified separately.
        return Q.Step('pending' if l.available or l.phase=='checking' else 'done',1,l,
                      result=l.last if l.phase=='ready' else None,public=l.public())

def allocation_query(n,policy,rr,force):
    """Ordinary T over actual lane rows and full-slice history. Initial
    public=None rows are unopened; age excludes meta/proof transitions.
    History records (full-slice index, selected arm, global improvement).
    """
    lanes=T.param('_lanes');hist=T.param('_history')
    i,a,h,x=map(T.var,('_i','_a','_h','_x'))
    def pub(j):return lanes[j][Q.PUBLIC]
    def get(j,k,default):return T.if_(pub(j)==None,T.wrap(default),pub(j)[k])
    def recent(cond):
        v=T.maximum(h,hist,h[0],cond)
        return T.if_(v==None,-1,v)
    def lag(j):return T.card(hist)-1-recent(h[1]==j)
    spent=T.total(a,T.integers(0,n-1),get(a,TRIALS,0))
    have=T.exists(a,T.integers(0,n-1),get(a,SCORE,None)!=None)
    stale=T.card(hist)-1-recent(h[2])
    available=lambda j:get(j,AVAILABLE,True)
    explored=T.forall(a,T.integers(0,n-1),(get(a,TRIALS,0)>0)|~available(a))
    pause=have&(stale>=policy['patience'])&(spent>=policy['min_trials'])&T.wrap(not force)&explored
    stop=i==-1;gain=T.wrap(0) if rr else get(i,GAIN,0)
    pressure=T.wrap(0) if rr else get(i,QUEUE,0)//1024
    urgency=T.if_(stop,-1,T.if_((get(i,TRIALS,0)==0)|(lag(i)>=policy['fairness']),0,T.if_(gain>0,1,2)))
    metric=T.wrap((urgency,T.if_(stop,0,-gain),T.if_(stop,0,pressure),T.if_(stop,0,get(i,TRIALS,0)),i))
    allowed=T.if_(stop,pause,available(i))
    best=T.minimum(i,T.integers(-1,n-1),metric,allowed)
    rows=T.image(x,T.integers(0,n-1),T.wrap((x,available(x),get(x,TRIALS,0),lag(x),
        T.wrap(0) if rr else get(x,GAIN,0),T.wrap(0) if rr else get(x,QUEUE,0)//1024)))
    return T.wrap((best,spent,stale,have,rows))

def obligation_query():
    x=T.var('_lane');d=T.param('_lanes')
    eligible=T.setof(x,d,T.if_(x[Q.PUBLIC]==None,False,x[Q.PUBLIC][PHASE]=='checking'))
    return T.image(x,eligible,x[Q.PUBLIC][REQUEST])

class LanePopulation:
    """Scope controller for the experiment. It holds actual lane records
    but no legacy portfolio or allocation state. Decisions are ordinary
    term tasks; requests are emitted by a symbolic population query.
    A proof grant is admitted only for the exact requested descriptor.
    """
    def __init__(self,cs,arms,limits,library,mode,capability_type=LaneCapabilities,shared=None):
        self.co=sources(cs);self.arms=tuple(arms);self.limits=limits;self.mode=mode
        if shared is None:
            self.cap=capability_type(limits,library)
            self.pop=Q.Population(self.cap.handlers(),limits['max_objects'],limits['max_depth'],limits['max_steps']);self.cap.pop=self.pop
        else:
            self.cap,self.pop=shared
            if self.cap.pop is not self.pop or self.cap.limits!=limits or self.cap.library!=library:raise ValueError('foreign runtime')
        ds=tuple(lane_descriptor(self.co,a) for a in self.arms)
        if any(Q.digest(d) in self.pop.records for d in ds):raise ValueError('lane already owned by another controller')
        self.ids=self.pop.submit_many(ds)
        self.steps=[];self.history=[];self.decisions=[];self.checked={};self.proof_requests=[];self.best=None;self.spent=0
    def rows(self):
        snap={r[Q.ID]:r for r in self.pop.snapshot()};return tuple(snap[i] for i in self.ids)
    def dispatch(self,i,cmd):
        if i in self.cap.grants:raise ValueError('outstanding grant')
        self.cap.grants[i]=cmd
        try:self.pop.step(i)
        finally:self.cap.grants.pop(i,None)
    def decision(self,force):
        rows=self.rows()
        if any(r[Q.PUBLIC] is not None and r[Q.PUBLIC][PHASE]!='ready' for r in rows):raise ValueError('unfinished slice')
        q=allocation_query(len(self.ids),self.limits['pause_policy'],self.mode!='adaptive',force)
        d=Q.descriptor('term',q,env={'_lanes':rows,'_history':tuple(self.history)})
        i=self.pop.submit(d)
        if self.pop.records[i].status=='pending':self.pop.step(i)
        v,spent,stale,have,projected=self.pop.records[i].public
        if spent!=self.spent:raise ValueError('symbolic spent mismatch')
        selected=None if v is None else v[-1]
        self.decisions.append(dict(task=i,rows=R.encode(tuple(sorted(projected))),spent=spent,stale=stale,have_best=have,force=force,
                                   value=R.encode(v),selected=selected))
        return selected
    def try_fuse(self,index,l):
        return False
    def one_slice(self,index,n):
        i=self.ids[index];before=self.pop.records[i].spent
        self.dispatch(i,('search',n))
        l=self.pop.records[i].continuation
        while l.phase=='checking':
            if self.try_fuse(index,l):continue
            request=l.request;pid=Q.digest(request);new=pid not in self.pop.records
            # Ordinary term task emits the current proof obligation(s)
            # from the live lane relation. No provider-specific proof task
            # generation in the population dispatcher.
            d=Q.descriptor('term',obligation_query(),env={'_lanes':self.rows()},options={'emit':True},depth=0)
            e=self.pop.submit(d)
            if self.pop.records[e].status=='pending':self.pop.step(e)
            if self.pop.records[e].status!='done' or pid not in self.pop.records:raise ValueError('proof emission failed')
            r=self.pop.records[pid]
            if r.spec!=request:raise ValueError('foreign proof descriptor')
            if r.status=='pending':self.pop.step(pid)
            p=r.result['program'];self.checked[p['name']]=r.result
            candidate=l.candidates[l.pos]
            self.proof_requests.append(dict(lane=index,task=pid,new=new,program=p['name'],surface=candidate['surface'],expanded=candidate['expanded']))
            self.dispatch(i,('proof',pid,new))
        s=l.last;self.spent+=s['consumed'];improve=M.better(M.score(s['best']),M.score(self.best))
        if improve:self.best=s['best']
        self.history.append((len(self.history),index,improve));self.steps.append(dict(arm=self.arms[index],state=s,total=self.spent))
        return s
    def advance(self,ceiling,force=False):
        if ceiling<self.spent:raise ValueError('cumulative trial ceiling')
        while self.spent<ceiling:
            index=self.decision(force)
            if index is None:return 'retained_agendas_exhausted'
            if index==-1:return 'policy_pause'
            self.one_slice(index,min(self.limits['quantum'],ceiling-self.spent))
        return 'trial_cutoff'
