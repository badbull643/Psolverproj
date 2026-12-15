"""V161: self-application to the value and cost of acquiring evidence.
Opt-in controller over V160, no change to proof checkers or branch law.
Cost units are explicit proxies, not seconds: 32 per branch expansion,
1 per table entry or restricted assignment, including checked replay.
"""
from collections import Counter,defaultdict
from copy import deepcopy
from dataclasses import dataclass
from . import recursive_bounds as D,bound_composition as B,adaptive_bounds as A,projection as P,resumable_optimization as O,terms as T,task_population as Q

SCALE=1000000000
@dataclass(frozen=True)
class Cost:
    work_cap:int=8000000
    node_weight:int=32
    pilot_nodes:int=128
    cold_source_probes:int=1
    def __post_init__(self):
        B.integer(self.work_cap,0,1000000000,'work cap')
        B.integer(self.node_weight,1,1000000,'node weight')
        B.integer(self.pilot_nodes,1,P.MAX_NODES,'pilot nodes')
        B.integer(self.cold_source_probes,0,D.MAX_COVERS,'cold exploration cap')

def score_query():
    """Use elementary T arithmetic and optimization over actual offer rows:
    (id, predicted gain, estimated cost, predicted upper). Lower is better."""
    x=T.var('_action')
    return T.minimum(x,T.param('_actions'),T.wrap((-(x[1]*SCALE//x[2]),x[3],x[2],x[0])))

def literal_score(row):
    i,g,c,u=row
    return (-(g*SCALE//c),u,c,i)

def choose(runtime,rows):
    rows=tuple(rows)
    if not rows or any(len(r)!=4 or any(type(x) is not int for x in r) or r[1]<0 or r[2]<1 for r in rows):
        raise ValueError('invalid acquisition offers')
    if len({r[0] for r in rows})!=len(rows):raise ValueError('duplicate action')
    task,score=runtime.term(score_query(),{'_actions':rows})
    expected=min(map(literal_score,rows))
    if score!=expected:raise ValueError('symbolic score mismatch')
    return task,score[-1]

def metrics(usage,verification,w=32):
    return w*(usage.get('search_nodes',0)+verification.get('replay_nodes',0))+usage.get('table_entries',0)+verification.get('replay_entries',0)+usage.get('assignments',0)+verification.get('recheck_assignments',0)

class Controller(D.Controller):
    def __init__(self,runtime,budget=D.Budget(),cost=Cost()):
        super().__init__(runtime,budget);self.cost=cost;self.reserve=0;self.feedback=defaultdict(list);self.decisions=[];self.root_jobs=[]
    def paid(self):return metrics(self.usage,self.verifier.usage,self.cost.node_weight)
    def remaining(self):return self.cost.work_cap-self.paid()-self.reserve
    def band(self,n):return 0 if n<=B.BLOCK_CAP else 1 if n<=B.SEARCH_BLOCK_CAP else 2
    def observed(self,n,guess,upper,work):
        self.feedback[self.band(n)].append((upper-guess,work))
    def predict(self,n,es):
        k=D.identity(n,es)
        if k in self.jobs:return self.verifier.memo[self.jobs[k][1]][1],0
        g=P._greedy(n,es,8,0).bit_count();pack=P._upper((1<<n)-1,es)
        prior=self.feedback[self.band(n)]
        # Calibrate the optimistic feasible-set estimate by observed error,
        # never derive proof status from an empirical prediction.
        err=sum(x[0] for x in prior)//len(prior) if prior else 0
        upper=min(pack,max(g,g+err))
        if n<=B.BLOCK_CAP:cost=2*(1<<n)
        else:
            cap=min(self.budget.local_limit,self.budget.search_nodes-self.usage['search_nodes'])
            cost=2*self.cost.node_weight*max(1,cap)
            if prior:cost=min(cost,max(1,sum(x[1] for x in prior)//len(prior)))
        return upper,cost
    def decide(self,rows,context):
        task,i=choose(self.runtime,rows)
        self.decisions.append(dict(task=task,context=context,rows=[list(x) for x in rows],chosen=i,paid=self.paid(),remaining=self.remaining()))
        return i
    def candidate_info(self,c,g):
        d,rs=c;deps={};total=0
        for vs,w,es in rs:
            k=D.identity(len(vs),es);u,cost=self.predict(len(vs),es)
            deps[k]=(tuple(g[i] for i in vs),es,cost);total+=w*u
        return total//d,sum(x[2] for x in deps.values()),deps
    def completed_cover(self,c):
        d,rs=c;rows=[];deps=set();total=0
        for vs,w,es in rs:
            k=D.identity(len(vs),es);job=self.jobs.get(k)
            if job:
                deps.add(job[0]);ref=job[1];u=self.verifier.memo[ref][1]
            else:ref='';u=len(vs)
            total+=w*u;rows.append((vs,w,ref))
        return (d,tuple(rows)),deps,total//d
    def submit(self,n,es,cs,deps,limit,quantum,phase='search'):
        return self.pop.submit(Q.descriptor('recursive_bound',options={'phase':phase,'size':n,'edges':es,'covers':cs,'limit':limit,'quantum':quantum},deps=deps,depth=1))
    def dispatch(self,tid,phase,n):
        r=self.pop.records[tid];before=r.spent
        self.pop.step(tid);used=r.spent-before
        self.usage['table_entries' if phase=='table' else 'search_nodes']+=used
        if self.remaining()<0:raise ValueError('paid work exceeded reserved budget')
        e=dict(event='worker',task=tid,size=n,phase=phase,status=r.status,work=used,spent=r.spent,dependencies=list(r.spec[Q.DEPS]),paid=self.paid())
        self.events.append(e);return e
    def finish(self,tid,n,es,phase):
        r=self.pop.records[tid]
        if r.status!='done':raise ValueError('uncompleted proof task')
        k=D.identity(n,es);self.jobs[k]=(tid,r.result['name']);return self.jobs[k]
    def allowed_nodes(self,limit):
        return max(0,min(limit,self.budget.search_nodes-self.usage['search_nodes'],self.remaining()//(2*self.cost.node_weight)))
    def solve(self,g,es,limit=None):
        n=len(g);es=B.normalized(n,es);k=D.identity(n,es)
        if k in self.jobs:self.usage['name_reuses']+=1;return self.jobs[k]
        if n>self.budget.max_local:raise ValueError('local cap')
        guess=P._greedy(n,es,8,0).bit_count();before=self.paid()
        if n<=B.BLOCK_CAP:
            entries=1<<n
            if entries+self.usage['table_entries']>self.budget.table_entries or 2*entries>self.remaining():return None
            tid=self.submit(n,es,(),(),0,1,'table')
            yield self.dispatch(tid,'table',n);job=self.finish(tid,n,es,'table')
            self.observed(n,guess,self.verifier.memo[job[1]][1],self.paid()-before)
            return job
        lim0=self.budget.local_limit if limit is None else B.integer(limit,0,P.MAX_NODES,'target node cap')
        direct_lim=self.allowed_nodes(lim0)
        pilot=None;lower=P._greedy(n,es,32,0).bit_count();initial=P._upper((1<<n)-1,es);current=max(initial,lower)
        pilot_upper=current;pilot_gain=0;pilot_work=1
        if direct_lim:
            # Direct action starts as an actual retained task. If it wins
            # the comparison, it is continued, not restarted.
            pilot=self.submit(n,es,(),(),direct_lim,min(self.cost.pilot_nodes,direct_lim))
            e=self.dispatch(pilot,'search',n);yield e
            r=self.pop.records[pilot]
            if r.status=='done':
                job=self.finish(pilot,n,es,'search');self.observed(n,guess,self.verifier.memo[job[1]][1],self.paid()-before);return job
            q=r.continuation[1].snapshot();lower=q['relaxation_lower'];pilot_upper=q['upper'];current=pilot_upper
            pilot_gain=max(0,initial-pilot_upper);pilot_work=max(1,2*self.cost.node_weight*r.spent)
        # Exact induced data for already-projected conflict graphs are cheap
        # relative to source projection; count lookups separately.
        look={}
        def lookup(vs):
            if vs not in look:look[vs]=B.induced(vs,es);self.usage['induced_blocks']+=1
            return look[vs]
        candidates=self.candidates(g,lookup,es);selected=[];deps=set();used=set()
        while current>lower:
            rows=[(-1,pilot_gain if current>=pilot_upper else 0,pilot_work,current)]
            for j,c in enumerate(candidates):
                if j in used:continue
                u,cost,patterns=self.candidate_info(c,g)
                if u>=current or cost>self.remaining():continue
                # Preserve the configured branch allowance; a child may
                # still return a replay-checked partial upper when cut off.
                rows.append((j,current-u,max(1,cost),u))
            i=self.decide(rows,dict(kind='conflict',size=n,upper=current,lower=lower,pilot_upper=pilot_upper))
            if i<0:break
            used.add(i);c=candidates[i];pred,estimated,patterns=self.candidate_info(c,g);start=self.paid()
            for key,(cg,ce,cost) in sorted(patterns.items(),key=lambda x:(len(x[1][0]),x[0])):
                if key in self.jobs:self.usage['name_reuses']+=1;continue
                yield from self.solve(cg,ce,self.budget.local_limit)
            cover,ds,u=self.completed_cover(c)
            self.events.append(dict(event='acquisition_outcome',size=n,predicted=pred,actual=u,estimated_cost=estimated,measured_cost=self.paid()-start,improved=u<current))
            if u>=current:continue
            selected.append(cover);deps|=ds;current=u
            # Alternative equal-strength covers are free in proof generation
            # once all of their exact induced dependencies are verified.
            for j,alt in enumerate(candidates):
                if j in used or len(selected)>=D.MAX_COVERS:continue
                au,ac,ps=self.candidate_info(alt,g)
                if ac==0 and au<=current:
                    cc,dd,checked=self.completed_cover(alt)
                    if checked<=current:selected.append(cc);deps|=dd;used.add(j)
        if not selected and pilot is not None:
            r=self.pop.records[pilot]
            # No extra acquisition work => original reservation still fits.
            # When failed acquisitions did spend work, do not overshoot:
            # keep the live pilot as a recorded non-proof and run a new
            # bounded direct worker with the remaining allowance.
            need=2*self.cost.node_weight*(direct_lim-r.spent)+self.cost.node_weight*r.spent
            if need<=self.remaining() and direct_lim-r.spent<=self.budget.search_nodes-self.usage['search_nodes']:
                while r.status=='pending':yield self.dispatch(pilot,'search',n)
                job=self.finish(pilot,n,es,'search');self.observed(n,guess,self.verifier.memo[job[1]][1],self.paid()-before);return job
        if pilot is not None:self.events.append(dict(event='pilot_deferred',task=pilot,spent=self.pop.records[pilot].spent,size=n))
        lim=self.allowed_nodes(lim0)
        tid=self.submit(n,es,tuple(selected),tuple(sorted(deps)),lim,self.budget.quantum)
        r=self.pop.records[tid]
        while r.status=='pending':yield self.dispatch(tid,'search',n)
        job=self.finish(tid,n,es,'search');self.observed(n,guess,self.verifier.memo[job[1]][1],self.paid()-before);return job
    def source(self,t,p):
        # Cheap structural candidate summaries before ANY source assignment
        # enumeration. Known same-size evidence is a hypothesis ONLY; it
        # must match the actual restricted conflict relation afterwards.
        g=B.source_ground(t,p);n=len(g);lookup={};defs=[]
        for size,cap in ((B.BLOCK_CAP,self.budget.source_candidate_cap),(B.SEARCH_BLOCK_CAP,self.budget.source_candidate_cap),(self.budget.max_local,self.budget.large_candidates)):
            defs.extend(D.partitions(g,min(size,n),cap))
        defs=list(dict.fromkeys((d,rows) for d,rows in defs if len(rows)<=B.BLOCKS_PER_COVER and all(len(vs)<n for vs,w in rows)))
        if not defs:return None
        arity=len(P.inspect(P.descriptor(B.restricted(t,g,defs[0][1][0][0]),p))[3])
        chosen=[];deps=set();used=set();current=n;cert=None;explored=0
        while True:
            bysize=defaultdict(list)
            for k,(tid,name) in self.jobs.items():
                q=self.nodes[name];bysize[q['size']].append(self.verifier.memo[name][1])
            offers=[(-2,0,1,current)]
            for j,(d,rows) in enumerate(defs):
                if j in used:continue
                # No theorem of equivalence is assumed at the estimate stage.
                guess=sum(w*min(bysize[len(vs)],default=len(vs)) for vs,w in rows)//d
                if not any(bysize.values()) and explored<self.cost.cold_source_probes:
                    # One explicitly budgeted exploratory probe on a cold
                    # source. A hypothetical unit gain, never evidence.
                    guess=current-1
                costs={vs:len(vs)**arity for vs,w in rows if vs not in lookup}
                probe=sum(costs.values());rough=2*probe
                if guess>=current or any(c>self.budget.projection_cap for c in costs.values()) or probe+self.usage['assignments']>self.budget.assignments or rough>self.remaining():continue
                offers.append((j,current-guess,max(1,rough),guess))
            i=self.decide(offers,dict(kind='source_probe',size=n,upper=current,arity=arity))
            if i<0:break
            used.add(i);d,rows=defs[i]
            if not any(bysize.values()):explored+=1;self.events.append(dict(event='cold_source_exploration',candidate=i))
            B.coverage(n,d,rows,D.MAX_LOCAL);start=self.paid()
            # Reserve the worst-case cost of verifying all selected blocks.
            # Cached source restrictions need no replay; conservatively
            # reserve again for blocks already probed but not yet promoted.
            reserve=sum(len(vs)**arity for vs in {vs for vs,w in rows})
            new=sum(len(vs)**arity for vs in {vs for vs,w in rows if vs not in lookup})
            if reserve+new>self.remaining():continue
            self.reserve+=reserve
            try:
                items=[]
                for vs,w in rows:
                    if vs not in lookup:
                        lookup[vs]=B.source_lookup(t,p,g,vs,self.budget.projection_cap);self.usage['assignments']+=len(vs)**arity
                    items.append((vs,w,lookup[vs]))
                c=(d,tuple(items))
                _,_,patterns=self.candidate_info(c,g)
                for k,(cg,ce,cost) in sorted(patterns.items(),key=lambda x:(len(x[1][0]),x[0])):
                    if k in self.jobs:self.usage['name_reuses']+=1
                    else:yield from self.solve(cg,ce,self.budget.local_limit)
                cover,ds,u=self.completed_cover(c)
            finally:self.reserve-=reserve
            self.events.append(dict(event='source_outcome',candidate=i,actual=u,measured_cost=self.paid()-start,improved=u<current))
            if u>=current:continue
            chosen.append(cover);deps|=ds
            tid=self.pop.submit(Q.descriptor('recursive_bound',t,env=p,options={'phase':'source','covers':tuple(chosen)},deps=tuple(sorted(deps)),depth=1))
            self.pop.step(tid);r=self.pop.records[tid]
            if r.status!='done' or self.remaining()<0:raise ValueError('source promotion failed or exceeded work cap')
            current=self.bound.root_upper;cert=r.result
            e=dict(event='source',task=tid,upper=current,paid=self.paid(),dependencies=sorted(deps));self.events.append(e);yield e
        return cert
    def stats(self):
        z=super().stats();z.update(paid=self.paid(),cost=vars(self.cost),decisions=deepcopy(self.decisions),feedback={str(k):v for k,v in self.feedback.items()});return z
