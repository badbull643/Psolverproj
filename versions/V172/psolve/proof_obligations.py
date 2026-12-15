"""V171: interval-derived obligations over existing checked evidence workers.

The new host adapters are explicit supplied mathematics, not inferred policy.
No new acceptance rule; all final evidence uses the inherited checker.
"""
from copy import deepcopy
from collections import Counter
from . import (bound_composition as B, recursive_bounds as D, evidence_allocation as E,
               scoped_preferences as S, costed_bounds as C, terms as T,
               projection as P, reachability as X)

def goals(runtime,lower,upper):
    if not 0<=lower<=upper:raise ValueError('checked interval')
    # Each row is a threshold obligation; 0 = witness >= threshold,
    # 1 = verified upper <= threshold. No obligation when exact.
    x=T.var('_goal')
    rows=((0,lower+1),(1,upper-1))
    task,value=runtime.term(T.setof(x,T.wrap(rows),T.if_(x[0]==0,x[1]<=upper,x[1]>=lower)),{})
    expected=frozenset(rows) if lower<upper else frozenset()
    if value!=expected:raise ValueError('threshold query')
    return dict(task=task,interval=[lower,upper],required=sorted(value),
                impossible=[[0,upper+1],[1,lower-1]])

def components(n,es):
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    work=0
    for e in es:
        vs=[i for i in range(n) if e>>i&1];work+=n
        a=root(vs[0])
        for i in vs[1:]:parent[root(i)]=a
    groups={}
    for i in range(n):groups.setdefault(root(i),[]).append(i)
    blocks=tuple(sorted(tuple(vs) for vs in groups.values()))
    masks=[sum(1<<i for i in vs) for vs in blocks]
    if any(sum(e&m==e for m in masks)!=1 for e in es):raise ValueError('crossing component')
    return blocks,work+len(es)*len(blocks)

def table_witness(table):
    m=len(table)-1;opt=table[m]
    checks=0
    while m.bit_count()>opt:
        for b in P.bits(m):
            checks+=1
            if table[m^b]==opt:m^=b;break
        else:raise ValueError('inconsistent exact table')
    return m,checks

def envelope(n,es):
    # Explicit feasible deletion witness and disjoint conflict pack.
    mask=(1<<n)-1
    for e in es:
        if mask&e==e:mask^=e&-e
    pack=X.packed((1<<n)-1,es)
    return mask.bit_count(),n-len(pack),mask,pack

def cover_plan(c,controller,target):
    den,rows=c;patterns={};detail=[];lo=hi=0;meta=0
    for vs,w,es in rows:
        n=len(vs);key=D.identity(n,es);job=controller.jobs.get(key)
        if job:
            ref=job[1];a=b=controller.verifier.memo[ref][1]
            detail.append(dict(vertices=vs,weight=w,key=key,ref=ref,edges=es,lower=a,upper=b))
        else:
            a,b,mask,pack=envelope(n,es);meta+=2*len(es)+1
            patterns[key]=n
            detail.append(dict(vertices=vs,weight=w,key=key,edges=es,lower=a,upper=b,witness=mask,pack=pack))
        lo+=w*a;hi+=w*b
    entries=sum(1<<n for n in patterns.values() if n<=B.BLOCK_CAP)
    exact=all(n<=B.BLOCK_CAP for n in patterns.values())
    affordable=(exact and entries+controller.usage['table_entries']<=controller.budget.table_entries
                and 2*entries<=controller.remaining()
                and len(controller.nodes)+len(patterns)+2<=D.MAX_PROOFS)
    # Cached bounds are fixed for THIS acquisition route. Missing lower
    # bounds constrain any sound upper on those children, not other routes.
    status='excluded' if lo//den>target else 'guaranteed' if affordable and hi//den<=target else 'unresolved'
    return dict(denominator=den,blocks=detail,lower=lo//den,upper=hi//den,
                target=target,status=status,entries=entries,work=2*entries,
                exact_workers=exact,affordable=affordable,missing=len(patterns),meta=meta)

class Controller(S.Controller):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.obligation_trace=[];self.component_trace=None;self.meta=Counter();self.root_candidates=[]
    def candidates(self,g,lookup,local):
        rows=super().candidates(g,lookup,local)
        if len(g)==self.n and local==self.es:self.root_candidates=rows
        return rows
    def decide(self,rows,context):
        if context['kind']!='joint_evidence':return super().decide(rows,context)
        goal=goals(self.runtime,context['lower'],context['checked_upper'])
        target=min(context['checked_upper'],context['provisional_upper'])-1
        plans={}
        for i,*_ in rows:
            if i>=0:
                p=cover_plan(self.root_candidates[i],self,target);plans[i]=p
                self.meta['cover_edge_ops']+=p['meta']
        frame=dict(goals=goal,target=target,context=context,rows=rows,plans=plans,paid=self.paid(),remaining=self.remaining())
        guaranteed=[(p['work'],p['upper'],i) for i,p in plans.items() if p['status']=='guaranteed']
        if guaranteed:
            x=T.var('_proof_route');task,best=self.runtime.term(T.minimum(x,T.wrap(tuple(guaranteed)),x),{})
            if best!=min(guaranteed):raise ValueError('proof route minimum')
            i=best[-1];frame.update(route='guaranteed',task=task,chosen=i)
            self.decisions.append(dict(task=task,context=context,rows=[list(r) for r in rows],chosen=i,paid=self.paid(),remaining=self.remaining(),policy='checked_obligation'))
        else:
            keep=[r for r in rows if r[0] not in plans or plans[r[0]]['status']!='excluded']
            # The inherited dispatcher has no stop token. Preserve it if
            # the entire menu consists of excluded routes.
            i=super().decide(keep or rows,context)
            frame.update(route='fallback' if keep else 'all_excluded_fallback',chosen=i)
        self.obligation_trace.append(frame)
        return i
    def optimize(self,g,es,limit=100000):
        self.n=len(g);self.es=B.normalized(self.n,es)
        n=self.n;es=self.es
        B.integer(n,1,self.budget.max_local,'root size')
        B.integer(limit,0,P.MAX_NODES,'root allowance')
        if self.root_started or self.reserve:raise ValueError('one root')
        blocks,work=components(n,es);self.meta['component_checks']+=work
        trace=dict(blocks=blocks,binding=D.binding(n,es),status='unresolved')
        self.component_trace=trace
        if len(blocks)>1 and len(blocks)<=B.BLOCKS_PER_COVER and max(map(len,blocks))<=B.BLOCK_CAP:
            c=(1,tuple((vs,1,B.induced(vs,es)) for vs in blocks))
            self.meta['component_induced_scans']+=len(blocks)*len(es)
            # Charge witness recovery and verification in inherited witness
            # ledger using a conservative preflight bound on operations.
            keys={D.identity(len(vs),ce):len(vs) for vs,_,ce in c[1]}
            entries=sum(1<<k for k in keys.values());over=sum(len(vs)**2 for vs in blocks)+len(es)
            trace.update(unique_patterns=len(keys),entries=entries,work_bound=2*entries+over)
            if (entries<=self.budget.table_entries and 2*entries+over<=self.remaining()
                and len(keys)+2<=D.MAX_PROOFS):
                self.root_started=True;self.seal(n,es,[],set())
                trace['goals']=goals(self.runtime,0,n)
                # Named exact requirements are executable existing local
                # table tasks; minimum over their de-duplicated costs is
                # unnecessary because this partition has one fixed route.
                global_mask=0;checks=0
                for vs,_,ce in c[1]:
                    job=yield from C.Controller.solve(self,tuple(g[i] for i in vs),ce)
                    if job is None:raise ValueError('admitted table missing')
                    table=self.nodes[job[1]]['table'];m,count=table_witness(table);checks+=count
                    global_mask|=sum(1<<v for i,v in enumerate(vs) if m>>i&1)
                w=E.witness_certificate(n,es,global_mask)
                self.usage['root_witness_checks']+=checks+len(es)
                cover,deps,u=self.completed_cover(c)
                if u!=w['lower']:raise ValueError('exact independent union')
                job=self.seal(n,es,[cover],deps);self.jobs[D.identity(n,es)]=job
                trace.update(status='closed',lower=u,upper=u,actual_work=self.paid(),witness_recovery_checks=checks,
                             pattern_refs=[self.jobs[D.identity(len(vs),ce)][1] for vs,_,ce in c[1]])
                return dict(kind='finite_evidence_v1',root=job[1],nodes=deepcopy(self.nodes),witness=w)
            trace['reason']='budget_or_catalog'
        else:trace['reason']='connected_or_unsupported_component_size'
        return (yield from super().optimize(g,es,limit))
