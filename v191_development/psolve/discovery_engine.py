"""V191: typed inference discovery agenda, with a single metered ledger.

A worklet has a private stack and arena, and can suspend at a metered
operation or an open child obligation. The scheduler does not know the
answer or a preferred inference sequence. Greenlets are cooperative
continuations in one process, not independent time/compute allowances.
"""
import argparse,time,math,heapq,itertools,collections
from greenlet import greenlet,getcurrent
from . import discovery_rules as A,proof_ir as I,composition_engine as N,synthesis_engine as V,residual_unified as U,program_kernel as K,mission as M,mission_engine as E,reasoning as R
ERRORS=V.ERRORS
PlainMeter=U.Meter

class Meter:
    def __init__(self,agenda,cap,deadline):
        self.a=agenda;self.limit=cap;self.deadline=deadline;self.paid=0;self.count=collections.Counter()
    @property
    def cap(self):return min(self.limit,self.paid+self.a.cap-self.a.paid)
    @cap.setter
    def cap(self,n):self.limit=n
    def pay(self,k,n=1):
        a=self.a
        if type(n)is not int or n<0:raise U.Unsupported('negative/noninteger resource request')
        permitted=False
        while True:
            if self.paid+n>self.limit or a.paid+n>a.cap:raise U.Stop('paid cap')
            if time.monotonic()>=min(self.deadline,a.deadline):raise U.Stop('wall deadline')
            # Large indivisible payments are charged once, not retried.
            if a.paid>=a.slice_end:
                a.parent.switch(('yield',))
                continue
            if n>a.quantum and not permitted:
                permitted=True;a.parent.switch(('request',n));continue
            self.paid+=n;self.count[k]+=n;a.paid+=n;a.count[k]+=n
            return

class Node:
    def __init__(self,idx,kind,data,key,root=False):
        self.idx=idx;self.kind=kind;self.data=data;self.key=key;self.root=root
        self.status='open';self.result=None;self.jobs=set();self.waiters=set()

class Job:
    def __init__(self,idx,node,rule,arg,priority,fn):
        self.idx=idx;self.node=node;self.rule=rule;self.arg=arg;self.v=priority;self.fn=fn
        self.base=priority;self.gr=None;self.spent=0;self.status='ready';self.waiting=None;self.inbox=None

class Agenda:
    def __init__(self,d,cap,deadline,catalogue=None,quantum=1024,reuse=True,library=()):
        self.d=d;self.cap=cap;self.deadline=deadline;self.catalogue=catalogue
        self.quantum=quantum;self.reuse=reuse;self.library=library or [];self.paid=0;self.count=collections.Counter()
        self.stats=collections.Counter();self.rule_stats=collections.Counter();self.errors=collections.Counter()
        self.trace=[];self.checked_memo={};self.queue=[];self.ids=itertools.count();self.seq=itertools.count();self.nodes={}
        self.parent=getcurrent();self.current=None;self.slice_end=0;self.result=None
    def meter(self,cap=None,deadline=None):
        return Meter(self,self.cap if cap is None else cap,self.deadline if deadline is None else deadline)
    def event(self,event,j=None,**kwargs):
        self.stats[event]+=1
        if len(self.trace)<160:
            self.trace.append(dict(event=event,paid=self.paid,**({} if j is None else dict(job=j.idx,node=j.node.idx,rule=j.rule)),**kwargs))
    def priority(self,estimate):
        return min(self.cap*4,2*max(1,estimate))
    def push(self,j):
        j.status='ready';heapq.heappush(self.queue,(j.v,next(self.seq),j))
    def job(self,node,rule,arg,priority,fn):
        j=Job(next(self.ids),node,rule,arg,priority,fn);node.jobs.add(j);self.push(j)
        self.event('proposed',j);self.rule_stats['proposed:'+rule]+=1
        return j
    def open(self,kind,data,key,priority,root=False):
        n=Node(next(self.ids),kind,data,key,root)
        self.nodes[key]=n;self.event('open_obligation',node=n.idx,kind=kind)
        def expand():
            m=self.meter();m.pay('agenda_expand')
            if kind=='closed':rules=A.closed_rules(*data,m,self.library)
            elif kind=='ground':rules=[('ground',1,None)]
            else:rules=A.finite_rules(A.clone(data,m),m,self.library)
            out=[]
            for x in rules:m.pay('rule_instantiation');out.append(x)
            return out
        self.job(n,'expand',None,priority,expand)
        if root:
            # Legacy is an ordinary competing root proof producer; all
            # of its U.Meter constructions debit this *same* ledger.
            def legacy():
                return V.solve(self.d,self.cap,max(0,self.deadline-time.monotonic()),catalogue=self.catalogue)
            # Rough literal carrier size is only a cost prior, never a
            # gate. Long paths lose agenda priority as work is paid.
            t,p=data
            rough=PlainMeter(self.cap-self.paid,self.deadline)
            try:estimate=min(self.cap//3,max(256,A.rough_size(t,p,rough)//8))
            except ERRORS:estimate=self.cap//3
            self.paid+=rough.paid;self.count.update(rough.count)
            self.job(n,'legacy',None,priority+self.priority(estimate),legacy)
        return n
    def need(self,kind,data,key):
        # The whole suspended continuation is a partial proof program.
        x=self.parent.switch(('need',kind,data,key))
        if x[0]!='ok':raise U.Unsupported(x[1])
        return x[1]
    def ready_waiter(self,j,result):
        j.waiting=None;j.inbox=result;self.push(j)
    def detach(self,j):
        n=j.waiting;j.waiting=None
        if n is not None:
            n.waiters.discard(j)
            if n.status=='open' and not n.root and not n.waiters:self.abandon(n)
    def abandon(self,n):
        if n.status!='open':return
        n.status='abandoned';self.event('abandoned_obligation',node=n.idx)
        for j in sorted(n.jobs,key=lambda w:w.idx):self.cancel(j)
        if self.nodes.get(n.key) is n:del self.nodes[n.key]
    def cancel(self,j):
        if j.status in ('done','cancelled'):return
        j.status='cancelled';self.event('cancelled',j)
        self.detach(j);j.node.jobs.discard(j);j.gr=None;j.fn=None
    def settle(self,n,result):
        n.status='solved';n.result=result
        self.event('solved_obligation',node=n.idx)
        for j in sorted(n.jobs,key=lambda w:w.idx):self.cancel(j)
        for w in sorted(n.waiters,key=lambda w:w.idx):self.ready_waiter(w,('ok',result))
        n.waiters.clear()
    def fail_node(self,n):
        if n.status!='open' or n.jobs:return
        n.status='failed';self.event('failed_obligation',node=n.idx)
        for w in sorted(n.waiters,key=lambda w:w.idx):self.ready_waiter(w,('error','no supported proof program'))
        n.waiters.clear()
        # A failed result is not a mathematical impossibility proof.
        if self.nodes.get(n.key) is n:del self.nodes[n.key]
    def launch_rules(self,n,rules,priority):
        for rule,estimate,arg in rules:
            def run(rule=rule,arg=arg):
                b=A.Builder(self.meter(),self)
                if n.kind=='closed':return A.run_closed(b,*n.data,rule,arg)
                if n.kind=='ground':
                    from . import hyper_program as H
                    h=H.Ground(*n.data,b.m);mask,edges,grounding=h.generate()
                    return (mask,edges,tuple(h.w)),grounding
                return A.run_finite(b,n.data,rule,arg)
            self.job(n,rule,arg,priority+self.priority(estimate),run)
    def check_job(self,n,pair,priority):
        v,p=pair
        cert=dict(kind='v191_discovery',task_digest=M.digest(self.d),program=p,value=R.encode(v))
        def run():
            m=self.meter();v0,_,hits=verify(self.d,cert,self.cap,self.deadline,m,self.checked_memo)
            return dict(status='certified_exact',verified=True,chosen='discover',task_digest=M.digest(self.d),certificate=cert,answer=E.norm(v0),replay_paid=m.paid,replay_memo_hits=hits,structure=N.summarize(p))
        # Validate promising complete programs before expensive exploration.
        self.job(n,'check',None,-self.cap,run)
    def local_check(self,n,pair):
        v,program=pair
        def run():
            checker=A.Checker(self.meter(),self.checked_memo)
            if n.kind=='closed':v0,_=checker.closed(*n.data,program)
            elif n.kind=='finite':v0,_=checker.finite(n.data,program)
            else:v0=checker.ground(*n.data,program)
            if v0!=v or type(v0) is not type(v):raise K.Invalid('local proof value')
            self.stats['checked_memo_hits']+=checker.hits
            return pair
        self.job(n,'local_check',None,-self.cap,run)
    def body(self,j):
        try:return ('done',j.fn())
        except ERRORS as ex:return ('error',str(ex)[:200],type(ex).__name__)
    def run(self,t,p):
        root=self.open('closed',(t,p),('root',M.digest(self.d)),0,True)
        # The legacy route constructs its normal local meters, but their
        # every payment is now globally accounted. Restore even on failure.
        old=U.Meter;U.Meter=self.meter
        try:
            while self.queue and self.paid<self.cap and time.monotonic()<self.deadline and self.result is None:
                _,_,j=heapq.heappop(self.queue)
                if j.status!='ready' or j.node.status!='open':continue
                self.current=j;self.slice_end=self.paid+self.quantum;before=self.paid
                if j.gr is None:j.gr=greenlet(lambda _:self.body(j),parent=self.parent);self.event('started',j)
                else:self.event('resumed',j)
                msg=j.gr.switch(j.inbox);j.inbox=None
                delta=self.paid-before;j.spent+=delta
                # Bias toward the least estimated viable candidate while
                # retaining weaker candidates. This avoids expending a
                # nearly complete proof's entire replay budget on ties.
                rank=sum(1 for q in j.node.jobs if q is not j and (q.base,q.idx)<(j.base,j.idx))
                weight=max(1,8/(1+rank)**2)
                j.v+=max(1,delta)/weight;typ=msg[0]
                if typ in ('yield','request'):
                    if typ=='request':j.v+=msg[1]
                    self.event('suspended',j);self.push(j);continue
                if typ=='need':
                    _,kind,data,key=msg
                    self.event('open_hole',j)
                    if not self.reuse:key=(key,next(self.ids))
                    n=self.nodes.get(key)
                    if n is not None and n.status=='solved':
                        self.event('reused_subproof',j,source=n.idx);self.ready_waiter(j,('ok',n.result));continue
                    if n is not None and n.status=='open':
                        # Strict structural transformation should decrease
                        # a denotation or replace its representation. Reject
                        # an accidental cyclic dependency.
                        stack=[n];seen=set();cycle=False
                        while stack:
                            q=stack.pop()
                            if q is j.node:cycle=True;break
                            if q in seen:continue
                            seen.add(q);stack.extend(w.waiting for w in q.jobs if w.waiting is not None)
                        if cycle:self.ready_waiter(j,('error','cyclic obligation'));continue
                        self.event('shared_open_obligation',j,source=n.idx)
                    else:
                        # Active-state memory guard is independent of the
                        # proof language/arity/depth; all work remains metered.
                        if len(self.queue)>2048:
                            self.ready_waiter(j,('error','agenda capacity'));continue
                        n=self.open(kind,data,key,j.v)
                    n.waiters.add(j);j.waiting=n;j.status='waiting';continue
                j.status='done';j.node.jobs.discard(j);j.gr=None;j.fn=None
                if typ=='error':
                    self.rule_stats['failed:'+j.rule]+=1;self.errors[j.rule+': '+msg[1]]+=1
                    self.event('failed_candidate',j,reason=msg[1]);self.fail_node(j.node);continue
                val=msg[1];self.rule_stats['completed:'+j.rule]+=1;self.event('completed_candidate',j)
                if j.rule=='expand':self.launch_rules(j.node,val,j.v);self.fail_node(j.node);continue
                if j.rule=='legacy':
                    if val.get('verified'):self.result=val;self.event('accepted_legacy',j);break
                    self.errors['legacy: '+str(val.get('reason','unresolved'))]+=1;self.fail_node(j.node);continue
                if j.rule=='check':
                    self.result=val;self.event('accepted_program',j);break
                if j.rule=='local_check':self.settle(j.node,val)
                elif j.node.root:self.check_job(j.node,val,j.v)
                else:self.local_check(j.node,val)
        finally:
            U.Meter=old
            # Dropping suspended greenlets discards private continuations.
            for n in list(self.nodes.values()):
                for j in sorted(n.jobs,key=lambda w:w.idx):self.cancel(j)
        r=self.result or dict(status='unresolved',verified=False,chosen='discover',task_digest=M.digest(self.d),reason='paid cap' if self.paid>=self.cap else 'wall deadline' if time.monotonic()>=self.deadline else 'agenda exhausted')
        r.update(total_paid=self.paid,agenda=dict(stats=dict(self.stats),rules=dict(self.rule_stats),errors=dict(self.errors.most_common(20)),trace=self.trace,counts=dict(self.count),quantum=self.quantum,reuse=self.reuse))
        return r

def verify(d,cert,cap,deadline,meter=None,memo=None):
    d=M.normalize(d)
    if cert.get('kind')!='v191_discovery' or cert.get('task_digest')!=M.digest(d):raise K.Invalid('certificate binding')
    m=PlainMeter(cap,deadline) if meter is None else meter
    checker=A.Checker(m,memo);v,_=checker.closed(R.decode(d['term']),d['parameters'],cert['program'])
    if R.encode(v)!=cert['value']:raise K.Invalid('certificate value')
    return v,m.paid,checker.hits

def solve(d,cap=300000,seconds=6,catalogue=None,quantum=1024,reuse=True,library=()):
    d=M.normalize(d);start=time.monotonic()
    if d['kind']!='evaluate':return V.solve(d,cap,seconds,catalogue=catalogue)
    a=Agenda(d,cap,start+seconds,catalogue,quantum,reuse,library);r=a.run(R.decode(d['term']),d['parameters'])
    r['elapsed']=time.monotonic()-start;return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--seconds',type=float,default=6);ap.add_argument('--catalogue');ap.add_argument('--quantum',type=int,default=1024);ap.add_argument('--no-reuse',action='store_true');ap.add_argument('--library');ap.add_argument('--out',required=True);a=ap.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,a.quantum,not a.no_reuse,E.read(a.library) if a.library else []))
if __name__=='__main__':main()
