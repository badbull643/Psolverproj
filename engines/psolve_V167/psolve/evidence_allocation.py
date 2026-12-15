"""V162: competing lower/upper evidence tasks for finite maximum avoidance.
No new mathematical primitive. Existing greedy, cover and branch workers,
existing elementary symbolic offer minimization, existing proof DAG replay.
Root branch observations are provisional until a deterministic checkpoint
replays; witnesses are checked against the exact normalized relation.
"""
from dataclasses import dataclass
from copy import deepcopy
from . import costed_bounds as C, recursive_bounds as D, bound_composition as B, projection as P, task_population as Q

@dataclass(frozen=True)
class Policy:
    initial_nodes:int=32
    initial_restarts:int=64
    restart_cap:int=1024
    def __post_init__(self):
        B.integer(self.initial_nodes,1,P.MAX_NODES,'initial nodes')
        B.integer(self.initial_restarts,1,256,'initial restarts')
        B.integer(self.restart_cap,0,100000,'restart cap')

def witness_certificate(n,es,mask):
    es=B.normalized(n,es)
    if type(mask) is not int or not 0<=mask<1<<n or any(mask&e==e for e in es):
        raise ValueError('infeasible witness')
    return dict(kind='finite_feasible_v1',binding=D.binding(n,es),mask=mask,lower=mask.bit_count())

def verify(n,es,cert):
    """Standalone combined evidence; no empirical estimate or live state trusted."""
    es=B.normalized(n,es)
    if type(cert) is not dict or set(cert)!={'kind','root','nodes','witness'} or cert['kind']!='finite_evidence_v1':
        raise ValueError('combined evidence schema')
    w=cert['witness']
    if type(w) is not dict or B.canonical(w)!=B.canonical(witness_certificate(n,es,w.get('mask'))):
        raise ValueError('foreign witness')
    if type(cert['nodes']) is not dict or type(cert['root']) is not str:raise ValueError('proof dictionary schema')
    node=cert['nodes'].get(cert['root'],{})
    if node.get('size')!=n or node.get('edges')!=list(es):
        raise ValueError('foreign root')
    v=D.Verifier();upper=v.check(cert['root'],cert['nodes'])
    if w['lower']>upper:raise ValueError('inconsistent interval')
    return dict(lower=w['lower'],upper=upper,exact=w['lower']==upper,replay=dict(v.usage))

class Controller(C.Controller):
    def __init__(self,runtime,budget=D.Budget(),cost=C.Cost(),policy=Policy()):
        super().__init__(runtime,budget,cost)
        self.policy=policy;self.root_decisions=[];self.root_started=False
        self.pop.handlers['evidence_lane']=self.lane
        self.pop.handlers['evidence_checkpoint']=self.checkpoint
    def paid(self):
        return super().paid()+self.usage['root_greedy_offers']+self.usage['root_witness_checks']
    def lane(self,d,ins,state,spent):
        o=dict(d[Q.OPTIONS]);n=o['size'];es=o['edges']
        if o['phase']=='witness':
            if ins or state is not None:raise ValueError('invalid witness task')
            w=witness_certificate(n,es,P._greedy(n,es,o['restarts'],o['seed']))
            work=n*o['restarts']+len(es)
            return Q.Step('done',work,result=w,public=('lower',w['lower']))
        cs=D.rows_data(o['covers'])
        refs={r['ref'] for c in cs for r in c['blocks'] if r['ref']}
        if refs!={i.result['name'] for i in ins}:raise ValueError('wrong branch dependencies')
        if state is None:
            b=self.verifier.compile(n,lambda vs:B.induced(vs,es),D.binding(n,es),cs,self.nodes,True)
            s=D.session(n,es,b);requested=0;quantum=self.policy.initial_nodes
        else:s,requested,quantum=state
        # The budget calculation includes payment for a future replay of
        # the retained frontier. No change to the actual branching law.
        cap=self.next_nodes(n,es,d,state)
        if cap<=0:raise ValueError('unaffordable branch step')
        before=s.nodes;requested=min(o['limit'],before+cap);z=s.advance(requested)
        done=z['proved_relaxation'] or requested==o['limit']
        new=(s,requested,min(self.budget.quantum,max(1,quantum*2)))
        return Q.Step('done' if done else 'pending',s.nodes-before,new,
                      result={'snapshot':z} if done else None,
                      public=('provisional_upper',z['upper'],z['relaxation_lower']))
    def next_nodes(self,n,es,d,state):
        o=dict(d[Q.OPTIONS])
        if state is None:used=0;q=self.policy.initial_nodes;over=64*n+len(es)
        else:used=state[0].nodes;q=state[2];over=len(es)
        return max(0,min(q,o['limit']-used,self.budget.search_nodes-self.usage['search_nodes'],
                         (self.remaining()-over)//(2*self.cost.node_weight)))
    def checkpoint(self,d,ins,state,spent):
        o=dict(d[Q.OPTIONS]);n=o['size'];es=o['edges'];cs=D.rows_data(o['covers'])
        if {r['ref'] for c in cs for r in c['blocks'] if r['ref']}!={i.result['name'] for i in ins}:
            raise ValueError('wrong checkpoint dependencies')
        node=D.named(dict(kind='recursive_local_v1',size=n,edges=list(es),covers=cs,
                          limit=o['limit'],result=dict(o['snapshot'])))
        name=node['name'];self.nodes[name]=node
        u=self.verifier.check(name,self.nodes)
        return Q.Step('done',0,result={'name':name},public=('upper',u))
    def branch(self,n,es,covers,deps,limit):
        return self.pop.submit(Q.descriptor('evidence_lane',options=dict(phase='branch',size=n,edges=es,
                         covers=tuple(covers),limit=limit),deps=tuple(sorted(deps)),depth=1))
    def step_branch(self,tid,n,es):
        r=self.pop.records[tid];cold=r.continuation is None;before=r.spent
        self.pop.step(tid);used=r.spent-before
        self.usage['search_nodes']+=used
        if cold:
            self.usage['root_greedy_offers']+=32*n
            self.reserve+=32*n # replay initialization
        self.reserve+=used*self.cost.node_weight
        z=r.continuation[0].snapshot()
        w=witness_certificate(n,es,z['best_mask'])
        self.usage['root_witness_checks']+=len(es)
        if self.remaining()<0:raise ValueError('branch reservation exceeded')
        self.events.append(dict(event='branch_quantum',task=tid,work=used,spent=r.spent,
                                status=r.status,lower=w['lower'],provisional_upper=z['upper'],
                                paid=self.paid(),reserved=self.reserve))
        return w,z
    def seal(self,n,es,covers,deps,tid=None):
        if tid is None:z={'upper':n};limit=0
        else:
            r=self.pop.records[tid];s,limit,_=r.continuation;z=s.snapshot()
        if tid is None and covers:
            b=self.verifier.compile(n,lambda vs:B.induced(vs,es),D.binding(n,es),D.rows_data(tuple(covers)),self.nodes,True)
            z={'upper':b.root_upper}
        i=self.pop.submit(Q.descriptor('evidence_checkpoint',options=dict(size=n,edges=es,covers=tuple(covers),
                        limit=limit,snapshot=tuple(sorted(z.items()))),deps=tuple(sorted(deps)),depth=1))
        # Reserved root replay work is converted to measured work only here.
        if tid is not None:
            r=self.pop.records[tid];self.reserve-=32*n+r.spent*self.cost.node_weight
            self.usage['root_greedy_offers']+=32*n
        self.pop.step(i);q=self.pop.records[i];name=q.result['name']
        if self.remaining()<0:raise ValueError('checkpoint exceeded budget')
        self.events.append(dict(event='checkpoint',task=i,branch=tid,upper=self.verifier.memo[name][1],paid=self.paid()))
        return i,name
    def optimize(self,g,es,limit=100000):
        """Root agenda, one population. Child acquisition and source
        representation remain V161 orchestration; no expected optimum."""
        n=len(g);B.integer(n,1,self.budget.max_local,'root size')
        es=B.normalized(n,es);B.integer(limit,0,P.MAX_NODES,'root allowance')
        if self.reserve or self.root_started:raise ValueError('one root per V162 controller')
        self.root_started=True
        witness=witness_certificate(n,es,0)
        # A trivial upper is verified even with zero budget.
        covers=[];deps=set();job=self.seal(n,es,covers,deps);upper=n
        tid=None;branch_upper=n;last_gain=0;attempts=0;seed=0;failures=0;branch_disabled=False
        candidate_cache={};used=set()
        candidates=self.candidates(g,lambda vs:B.induced(vs,es),es)
        def activate():
            return self.branch(n,es,covers,deps,limit)
        def attach(new):
            nonlocal witness
            if new['lower']>witness['lower']:witness=new
        # Short initial direct probe. Every later length/dispatch competes
        # with lower-bound and acquisition offers.
        if limit:
            trial=activate();r=self.pop.records[trial]
            if self.next_nodes(n,es,r.spec,None):
                tid=trial;w,z=self.step_branch(tid,n,es);attach(w)
                branch_upper=z['upper'];last_gain=n-branch_upper;yield self.events[-1]
        while min(upper,branch_upper)>witness['lower']:
            lower=witness['lower'];current=min(upper,branch_upper);gap=current-lower
            rows=[];info={}
            if tid is None and limit>0 and not branch_disabled:
                trial=activate();r=self.pop.records[trial]
            elif tid is not None:r=self.pop.records[tid];trial=tid
            else:r=None;trial=None
            if r is not None and r.status=='pending':
                q=self.next_nodes(n,es,r.spec,r.continuation)
                if q:
                    cost=2*self.cost.node_weight*q+len(es)+(64*n if r.continuation is None else 0)
                    gain=min(gap*1000,max(1000,last_gain*1000))
                    rows.append((-1,gain,cost,current));info[-1]=dict(kind='upper_search',task=trial,quantum=q)
            batch=min(256,self.policy.initial_restarts*(2**min(failures,3)),self.policy.restart_cap-attempts,
                      max(0,(self.remaining()-len(es))//n))
            if batch>0:
                cost=n*batch+len(es)
                gain=max(1,1000//(gap*(1+failures)))
                rows.append((-2,gain,cost,current));info[-2]=dict(kind='lower_search',restarts=batch,seed=seed)
            for j,c in enumerate(candidates):
                if j in used or len(covers)>=D.MAX_COVERS:continue
                k=(j,len(self.jobs),sum(map(len,self.feedback.values())))
                if k not in candidate_cache:candidate_cache[k]=self.candidate_info(c,g)
                u,cost,patterns=candidate_cache[k]
                if u>=current or cost>self.remaining():continue
                rows.append((j,(current-u)*1000,max(1,cost),u));info[j]=dict(kind='acquire_cover',predicted=u)
            if not rows:
                # A replay hold is not evidence. If it blocks every remaining
                # affordable task and the held frontier has no stronger upper,
                # retire that offer and reconsider with the actual free work.
                if tid is not None and branch_upper>=upper:
                    held=self.pop.records[tid]
                    self.reserve-=32*n+held.spent*self.cost.node_weight
                    self.events.append(dict(event='branch_deferred',task=tid,spent=held.spent,reason='redundant_replay_hold'))
                    tid=None;branch_upper=upper;last_gain=0;branch_disabled=True
                    yield self.events[-1]
                    continue
                break
            i=self.decide(rows,dict(kind='joint_evidence',size=n,lower=lower,checked_upper=upper,provisional_upper=branch_upper))
            self.root_decisions.append(dict(chosen=i,offers=deepcopy(info),lower=lower,upper=current,paid=self.paid()))
            if i==-1:
                tid=trial;previous=branch_upper;w,z=self.step_branch(tid,n,es);attach(w)
                branch_upper=z['upper'];last_gain=max(0,previous-branch_upper)
                yield self.events[-1]
            elif i==-2:
                j=self.pop.submit(Q.descriptor('evidence_lane',options=dict(phase='witness',size=n,edges=es,restarts=batch,seed=seed),depth=1))
                self.pop.step(j);w=self.pop.records[j].result
                self.usage['root_greedy_offers']+=n*batch;self.usage['root_witness_checks']+=len(es)
                attempts+=batch;seed+=1;attach(w);failures=0 if witness['lower']>lower else failures+1
                self.events.append(dict(event='witness_batch',task=j,restarts=batch,seed=seed-1,
                                        lower=witness['lower'],gain=witness['lower']-lower,paid=self.paid()))
                yield self.events[-1]
            else:
                used.add(i);u,estimated,patterns=candidate_cache[(i,len(self.jobs),sum(map(len,self.feedback.values())))]
                start=self.paid()
                for key,(cg,ce,cost) in sorted(patterns.items(),key=lambda x:(len(x[1][0]),x[0])):
                    if key in self.jobs:self.usage['name_reuses']+=1
                    else:yield from super().solve(cg,ce,self.budget.local_limit)
                cover,ds,actual=self.completed_cover(candidates[i])
                self.events.append(dict(event='cover_outcome',predicted=u,actual=actual,measured_cost=self.paid()-start))
                if actual>=current:continue
                # A stronger checked cover dominates the old provisional
                # upper. Its frontier may be abandoned, but all cost remains.
                if tid is not None:
                    r=self.pop.records[tid];self.reserve-=32*n+r.spent*self.cost.node_weight
                    self.events.append(dict(event='branch_deferred',task=tid,spent=r.spent))
                    tid=None
                covers.append(cover);deps|=ds
                for j,c in enumerate(candidates):
                    if j in used or len(covers)>=D.MAX_COVERS:continue
                    au,ac,_=self.candidate_info(c,g)
                    if ac==0 and au<=actual:
                        cc,dd,checked=self.completed_cover(c)
                        if checked<=actual:covers.append(cc);deps|=dd;used.add(j)
                job=self.seal(n,es,covers,deps);upper=self.verifier.memo[job[1]][1]
                branch_upper=upper;last_gain=0;branch_disabled=False
                yield self.events[-1]
            if self.remaining()<0:raise ValueError('work cap exceeded')
        if tid is not None:
            r=self.pop.records[tid]
            if branch_upper<upper:
                job=self.seal(n,es,covers,deps,tid)
                upper=self.verifier.memo[job[1]][1]
            else:
                self.reserve-=32*n+r.spent*self.cost.node_weight
                self.events.append(dict(event='branch_deferred',task=tid,spent=r.spent))
        if not witness['lower']<=upper or self.reserve or self.remaining()<0:raise ValueError('invalid final accounting')
        self.jobs[D.identity(n,es)]=job
        return dict(kind='finite_evidence_v1',root=job[1],nodes=deepcopy(self.nodes),witness=witness)
