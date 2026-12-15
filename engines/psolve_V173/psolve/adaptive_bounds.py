"""V159: budgeted acquisition of existing V158 bound proofs.
The policy is an opt-in controller, not a new mathematical inference rule.
Local evidence is reusable only under exact positional conflict identity.
"""
from dataclasses import dataclass
from collections import Counter
from copy import deepcopy
from . import bound_composition as B, projection as P, task_population as Q, terms as T, reasoning as R

def key(n,es):
    return 'pattern_'+B.digest([n,list(B.normalized(n,es))])

@dataclass(frozen=True)
class Budget:
    table_entries:int=32768
    search_nodes:int=100000
    assignments:int=600000
    candidate_cap:int=6
    quantum:int=8192
    proof_limit:int=100000
    def __post_init__(self):
        for field,hi in [('table_entries',B.TABLE_ENTRY_CAP),('search_nodes',P.MAX_NODES),('assignments',P.MAX_ASSIGNMENTS),
                         ('candidate_cap',B.COVER_CAP),('quantum',P.MAX_NODES),('proof_limit',P.MAX_NODES)]:
            B.integer(getattr(self,field),1 if field in ('candidate_cap','quantum','proof_limit') else 0,hi,field)

class Exhausted(Exception):pass

def choice_query():
    x=T.var('_offer')
    return T.minimum(x,T.param('_offers'),x)

class Catalog:
    """Actual population capability for staging existing table/search workers."""
    def __init__(self,runtime):
        self.runtime=runtime;self.pop=runtime.pop
        if 'local_bound' in self.pop.handlers:raise ValueError('catalog already installed')
        self.pop.handlers['local_bound']=self.step
        self.tasks={};self.prepared={};self.proofs={};self.replayed_nodes=0
    def prepare(self,n,es,g,limit,quantum):
        k=key(n,es)
        if k in self.tasks:return self.tasks[k],0
        if n<=B.BLOCK_CAP:entries=1<<n;cert=None
        else:
            defs=B.partitions(g,B.BLOCK_CAP,12)
            # Compute actual setup size without constructing any tables.
            sizes={key(len(vs),B.induced(vs,es)):len(vs) for _,rows in defs for vs,_ in rows}
            entries=sum(1<<x for x in sizes.values());cert=defs
        d=Q.descriptor('local_bound',options={'pattern':k,'size':n,'edges':es,'ground':tuple(g),
                                              'limit':limit,'quantum':quantum},depth=1)
        return d,entries
    def submit(self,n,es,g,limit,quantum,remaining):
        k=key(n,es)
        if k in self.tasks:return self.tasks[k],0
        d,entries=self.prepare(n,es,g,limit,quantum)
        if entries>remaining:raise Exhausted('table entries')
        i=self.pop.submit(d);self.tasks[k]=i
        return i,entries
    def step(self,d,ins,state,spent):
        o=dict(d[Q.OPTIONS]);n=o['size'];es=o['edges'];k=o['pattern']
        if k!=key(n,es) or len(o['ground'])!=n:raise ValueError('foreign worker')
        if n<=B.BLOCK_CAP:
            p=B.local_pattern(n,es);B.check_pattern(p)
            return Q.Step('done',1<<n,result=p,public=(k,'table',p['table'][-1]))
        if state is None:
            c=B.conflict_certificate(n,es,B.partitions(o['ground'],B.BLOCK_CAP,12))
            s=B.CoveredMaximumSession(n,es,B.verify_conflicts(n,es,c))
            state=(c,s)
        c,s=state
        end=min(o['limit'],s.nodes+o['quantum'])
        before=s.nodes;z=s.advance(end);work=s.nodes-before
        if z['proved_relaxation']:
            p=B.search_proof(n,es,c,o['limit'],z);u=B.verify_search_proof(p)
            self.replayed_nodes+=z['expanded']
            return Q.Step('done',work,state,result=p,public=(k,'search',u))
        if end==o['limit']:
            return Q.Step('failed',work,state,result={'interval':[z['relaxation_lower'],z['upper']]},public=(k,'cutoff',z['upper']))
        return Q.Step('pending',work,state,public=(k,'pending',z['upper']))
    def proof(self,k):
        if k not in self.tasks:return None
        r=self.pop.records[self.tasks[k]]
        return r.result if r.status=='done' else None
    def status(self,k):
        return self.pop.records[self.tasks[k]].status if k in self.tasks else 'new'
    def select(self,rows):
        rows=tuple(rows)
        if not rows:return None,None
        task,v=self.runtime.term(choice_query(),{'_offers':rows})
        if v!=min(rows):raise ValueError('symbolic policy disagrees with literal control')
        return task,v

class Acquisition:
    """One target; staged candidate discovery, symbolic selection, checked promotion.
    Budgets count new construction only; replay is reported separately.
    """
    def __init__(self,catalog,ground,edges=None,source=None,parameters=None,budget=Budget()):
        self.catalog=catalog;self.g=tuple(ground);self.n=len(ground);self.budget=budget
        self.es=None if edges is None else B.normalized(self.n,edges)
        self.source=source;self.parameters=parameters
        if self.es is None:
            if source is None or self.g!=B.source_ground(source,parameters):raise ValueError('foreign source ground')
            self.binding={'kind':'source_restrictions','descriptor':P.descriptor(source,parameters),'ground':R.encode(self.g)}
        else:self.binding={'kind':'conflicts','digest':B.digest([self.n,list(self.es)])}
        self.blocks={};self.patterns={};self.candidates=[];self.history=[];self.usage=Counter()
        self.certificates={};self.bounds={};self.evidence={};self.best={'table':self.n,'search':self.n}
        self.replay_start=catalog.replayed_nodes;self.discover()
    def lookup(self,vs):
        if vs in self.blocks:return self.blocks[vs]
        if self.es is not None:
            es=B.induced(vs,self.es);self.usage['induced_blocks']+=1
        else:
            desc=P.descriptor(B.restricted(self.source,self.g,vs),self.parameters)
            arity=len(P.inspect(desc)[3]);cost=len(vs)**arity
            if cost>B.SEARCH_LOCAL_ASSIGNMENT_CAP or self.usage['assignments']+cost>self.budget.assignments:raise Exhausted('restricted assignments')
            es=B.source_lookup(self.source,self.parameters,self.g,vs,B.SEARCH_LOCAL_ASSIGNMENT_CAP)
            self.usage['assignments']+=cost
        k=key(len(vs),es);self.blocks[vs]=k
        if k not in self.patterns:
            # This is a feasible size, NOT an upper bound. Ranking only.
            estimate=P._greedy(len(vs),es,8,0).bit_count()
            self.patterns[k]=(len(vs),es,tuple(self.g[i] for i in vs),estimate)
        return k
    def discover(self):
        # Interleave sizes; reserve space for both small and large restrictions.
        defs=[]
        for size in (B.BLOCK_CAP,B.SEARCH_BLOCK_CAP):
            defs.extend(B.partitions(self.g,size,self.budget.candidate_cap))
        if self.es is not None and self.es:defs.append(B.edge_cover(self.n,self.es))
        for den,rows in dict.fromkeys(defs):
            sizes={len(vs)>B.BLOCK_CAP for vs,_ in rows}
            # Existing V158 certificate schemas are homogeneous.
            if len(sizes)!=1 or len(rows)>B.BLOCKS_PER_COVER:continue
            kind='search' if True in sizes else 'table'
            B.coverage(self.n,den,rows,B.SEARCH_BLOCK_CAP)
            try:blocks=tuple((vs,w,self.lookup(vs)) for vs,w in rows)
            except Exhausted as e:
                self.history.append({'event':'probe_cutoff','reason':str(e),'kind':kind});continue
            self.candidates.append((kind,den,blocks))
        self.usage['candidates']=len(self.candidates)
    def estimate(self,c):
        kind,den,rows=c
        cost=0;total=0;missing=set();failed=False
        for vs,w,k in rows:
            n,es,g,guess=self.patterns[k];p=self.catalog.proof(k)
            if p is not None:guess=p['table'][-1] if n<=B.BLOCK_CAP else p['result']['upper']
            else:
                missing.add(k);failed|=self.catalog.status(k)=='failed'
            total+=w*guess
        for k in missing:
            n,es,g,_=self.patterns[k]
            if n<=B.BLOCK_CAP:cost+=1<<n
            else:
                i=self.catalog.tasks.get(k)
                cost+=self.budget.proof_limit-(self.catalog.pop.records[i].spent if i else 0)
        return total//den,cost,missing,failed
    def promote(self,c):
        kind,den,rows=c
        ps={};blocks=[]
        for vs,w,k in rows:
            p=self.catalog.proof(k)
            if p is None:raise ValueError('unproved local obligation')
            ps[p['name']]=deepcopy(p);blocks.append(dict(vertices=list(vs),weight=w,**{('pattern' if kind=='table' else 'proof'):p['name']}))
        cert=dict(kind='weighted_local_bounds_v1' if kind=='table' else 'named_search_cover_v1',n=self.n,binding=self.binding,
                  covers=[dict(denominator=den,blocks=blocks)],**{('patterns' if kind=='table' else 'proofs'):ps})
        if self.es is not None:
            b=(B.verify_conflicts if kind=='table' else B.verify_conflict_search)(self.n,self.es,cert)
        else:b=(B.verify_source if kind=='table' else B.verify_source_search)(self.source,self.parameters,cert)
        if kind=='search':self.usage['promotion_replay_nodes']+=sum(p['result']['expanded'] for p in ps.values())
        else:self.usage['promotion_replay_entries']+=sum(len(p['table']) for p in ps.values())
        # Source rechecks restrictions, separately from acquisition assignments.
        if self.es is None:
            self.usage['promotion_recheck_assignments']+=sum(len(vs)**len(P.inspect(P.descriptor(B.restricted(self.source,self.g,vs),self.parameters))[3]) for vs in {vs for vs,_,_ in rows})
        self.certificates[kind]=cert;self.bounds[kind]=b;self.best[kind]=b.root_upper
        self.evidence[kind]=B.term_evidence(self.catalog.runtime,b)
        self.history.append(dict(event='promoted',kind=kind,upper=b.root_upper,patterns=len(ps),blocks=len(rows)))
    def run(self,search_allowance=None):
        """A cumulative allowance permits additional quanta later, not a restart."""
        cap=self.budget.search_nodes if search_allowance is None else B.integer(search_allowance,0,self.budget.search_nodes,'search allowance')
        while True:
            offers=[]
            for j,c in enumerate(self.candidates):
                kind,_,_=c;guess,cost,missing,failed=self.estimate(c)
                gain=self.best[kind]-guess
                if failed or gain<=0:continue
                if not missing:offers.append((0,-gain,0,j,''));continue
                # Acquire tables before spending branch nodes. Order remaining
                # covers by estimated gain per unit work; tie by predicted end.
                for k in sorted(missing):
                    n,es,g,_=self.patterns[k]
                    if n<=B.BLOCK_CAP:
                        if self.usage['table_entries']+(1<<n)>self.budget.table_entries:continue
                    else:
                        if self.usage['search_nodes']>=cap:continue
                        if k not in self.catalog.tasks:
                            _,entries=self.catalog.prepare(n,es,g,self.budget.proof_limit,self.budget.quantum)
                            if self.usage['table_entries']+entries>self.budget.table_entries:continue
                        # Each dispatch has a fixed quantum; don't overshoot.
                        i=self.catalog.tasks.get(k);spent=self.catalog.pop.records[i].spent if i else 0
                        if min(self.budget.quantum,self.budget.proof_limit-spent)>cap-self.usage['search_nodes']:continue
                    offers.append((1 if n<=B.BLOCK_CAP else 2,-(gain*1000000//max(1,cost)),guess,j,k))
            task,row=self.catalog.select(offers)
            if row is None:break
            _,_,_,j,k=row;c=self.candidates[j]
            if not k:self.promote(c);continue
            n,es,g,_=self.patterns[k]
            i,entries=self.catalog.submit(n,es,g,self.budget.proof_limit,self.budget.quantum,self.budget.table_entries-self.usage['table_entries'])
            self.usage['table_entries']+=entries
            r=self.catalog.pop.records[i];before=r.spent
            self.catalog.pop.step(i)
            if n>B.BLOCK_CAP:self.usage['search_nodes']+=r.spent-before
            if r.status=='done':self.usage['new_proofs']+=1
            self.history.append(dict(event='dispatch',selection_task=task,task=i,pattern=k,size=n,phase=r.status,
                                     work=r.spent-before,spent=r.spent,cover=j,table_entries=entries))
        return self.summary()
    def bound(self):
        bs=tuple(self.bounds.values())
        return B.CombinedBound(*bs) if len(bs)>1 else bs[0] if bs else None
    def summary(self):
        return dict(usage=dict(self.usage),best=dict(self.best),root_upper=min(self.best.values()),
                    acquisition_replay_nodes=self.catalog.replayed_nodes-self.replay_start,
                    catalog_size=sum(self.catalog.proof(k) is not None for k in self.catalog.tasks),
                    candidates=[dict(kind=c[0],blocks=len(c[2]),unique_patterns=len({k for _,_,k in c[2]}),
                                     estimate=self.estimate(c)[0],unresolved=len(self.estimate(c)[2])) for c in self.candidates],
                    history=list(self.history),evidence=deepcopy(self.evidence))
