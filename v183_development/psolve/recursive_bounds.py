"""V160: strictly descending, named and replay-checked proof DAGs.
One opt-in population capability wraps existing local tables, coverage and
retained search. Estimates never enter proof evidence. The host recursively
orchestrates existing workers; symbolic terms select candidate offers.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from itertools import combinations
from copy import deepcopy
from . import bound_composition as B,adaptive_bounds as A,projection as P,terms as T,reasoning as R,task_population as Q,resumable_optimization as O

MAX_LOCAL=P.MAX_GROUND
MAX_PROOFS=256
MAX_COVERS=B.COVER_CAP

def binding(n,es):return {'kind':'conflicts','digest':B.digest([n,list(B.normalized(n,es))])}
def identity(n,es):return A.key(n,es)
def named(body):return dict(name='dag_'+B.digest(body),**body)
def rows_data(covers):
    return [{'denominator':d,'blocks':[{'vertices':list(vs),'weight':w,'ref':ref} for vs,w,ref in rows]} for d,rows in covers]
def rows_value(covers):
    return tuple((c['denominator'],tuple((tuple(b['vertices']),b['weight'],b['ref']) for b in c['blocks'])) for c in covers)

def partitions(g,size,cap):
    """Same coordinate-fiber/index-chunk grammar as V158, with larger
    budgets for exact local projections. No field-specific operation."""
    if size<=B.SEARCH_BLOCK_CAP:return B.partitions(g,size,cap)
    B.integer(size,1,MAX_LOCAL,'block size');B.integer(cap,1,MAX_COVERS,'candidate cap')
    n=len(g);candidates=[]
    if all(type(v) is tuple and len(v)==len(g[0]) for v in g) and 1<=len(g[0])<=8:
        for take in range(1,len(g[0])+1):
            for free in combinations(range(len(g[0])),take):
                groups=defaultdict(list)
                for i,v in enumerate(g):groups[tuple(v[j] for j in range(len(v)) if j not in free)].append(i)
                blocks=tuple(sorted(tuple(v) for v in groups.values()))
                if max(map(len,blocks))<=size:candidates.append((-sum(len(b)**2 for b in blocks),len(blocks),free,blocks))
    out=[]
    for _,_,_,blocks in sorted(candidates):
        d=(1,tuple((b,1) for b in blocks))
        if d not in out:out.append(d)
        if len(out)>=cap:return tuple(out)
    import random
    for order in (list(range(n)),random.Random(0).sample(range(n),n)):
        if len(out)>=cap:break
        blocks=tuple(sorted(tuple(sorted(order[i:i+size])) for i in range(0,n,size)))
        d=(1,tuple((b,1) for b in blocks))
        if d not in out:out.append(d)
    return tuple(out)

@dataclass(frozen=True)
class Budget:
    table_entries:int=32768
    search_nodes:int=112000
    assignments:int=2000000
    candidate_cap:int=6
    large_candidates:int=1
    source_candidate_cap:int=2
    local_limit:int=100000
    quantum:int=8192
    max_local:int=96
    projection_cap:int=600000
    def __post_init__(self):
        for k,lo,hi in [('table_entries',0,B.TABLE_ENTRY_CAP),('search_nodes',0,2000000),('assignments',0,P.MAX_ASSIGNMENTS),
                        ('candidate_cap',1,MAX_COVERS),('source_candidate_cap',1,MAX_COVERS),('large_candidates',1,MAX_COVERS),('local_limit',1,P.MAX_NODES),
                        ('quantum',1,P.MAX_NODES),('max_local',B.SEARCH_BLOCK_CAP,MAX_LOCAL),('projection_cap',1,P.MAX_ASSIGNMENTS)]:
            B.integer(getattr(self,k),lo,hi,k)

class MixedBound:
    """Same weighted-cover inequality, mixed exact tables/scalar bounds.
    Missing proof is ONLY the cardinality bound of the residual block."""
    def __init__(self,n,relations,bind):
        self.n=n;self.binding=deepcopy(bind);self.covers=[];self.evidence=[];self.calls=0
        for den,rows,env in relations:
            compiled=[];facts=[]
            for vs,w,u,p in rows:
                bits=tuple(1<<v for v in vs);m=sum(bits);lut=None
                if p is not None:
                    a=[0]*(1<<len(vs));lut={0:p['table'][0]}
                    for j in range(1,len(a)):
                        bit=j&-j;a[j]=a[j^bit]|bits[bit.bit_length()-1];lut[a[j]]=p['table'][j]
                compiled.append((w,m,u,lut));facts.append((w,u))
            self.covers.append((den,tuple(compiled)))
            se={'_bounds':tuple(facts),'_denominator':den};upper=sum(w*u for w,u in facts)//den
            if T.fast(B.sum_query())(se)!=upper:raise ValueError('cover sum mismatch')
            self.evidence.append(dict(coverage_env=env,sum_env=se,root_upper=upper))
        self.root_upper=min([n]+[e['root_upper'] for e in self.evidence])
    def upper(self,mask):
        if type(mask) is not int or not 0<=mask<1<<self.n:raise ValueError('invalid residual')
        self.calls+=1
        return min([mask.bit_count()]+[sum(w*(lut[mask&m] if lut is not None else min(u,(mask&m).bit_count())) for w,m,u,lut in rows)//d for d,rows in self.covers])

def session(n,es,b):
    if b is None:return O.MaximumSession(n,es,32,0)
    if type(b) in (B.Bound,B.SearchBound,B.CombinedBound):return B.CoveredMaximumSession(n,es,b)
    return MixedSession(n,es,b)
class MixedSession(B.CoveredMaximumSession):
    def __init__(self,n,es,b):
        if type(b) is not MixedBound or b.binding!=binding(n,es):raise ValueError('foreign mixed bound')
        self.bound=b;O.MaximumSession.__init__(self,n,es,32,0)

class Verifier:
    """Session-local memo of verified content-addressed evidence.
    Even a cache hit checks the supplied content name, child names and exact
    induced relation. An independent new verifier replays all reachable nodes.
    No persistence of trusted status across processes."""
    def __init__(self):
        self.memo={};self.usage=Counter();self.source_cache={}
    def compile(self,n,lookup,bind,covers,nodes,strict=False,stack=()):
        if type(covers) is not list or len(covers)>MAX_COVERS:raise ValueError('cover count')
        if not covers:return None
        relations=[];all_tables=True;all_scalar=True;lookups={}
        for c in covers:
            if type(c) is not dict or set(c)!={'denominator','blocks'} or type(c['blocks']) is not list:raise ValueError('cover schema')
            rows=[]
            for b in c['blocks']:
                if type(b) is not dict or set(b)!={'vertices','weight','ref'} or type(b['vertices']) is not list or type(b['ref']) is not str:raise ValueError('block schema')
                rows.append((tuple(b['vertices']),b['weight']))
            env=B.coverage(n,c['denominator'],tuple(rows),MAX_LOCAL);local=[]
            for (vs,w),b in zip(rows,c['blocks']):
                if strict and len(vs)>=n:raise ValueError('non-descending proof block')
                ref=b['ref'];p=None;u=len(vs)
                if ref:
                    if ref not in nodes:raise ValueError('missing named child')
                    child=nodes[ref]
                    if vs not in lookups:lookups[vs]=lookup(vs)
                    if child.get('size')!=len(vs) or child.get('edges')!=list(lookups[vs]):raise ValueError('foreign induced relation')
                    u=self.check(ref,nodes,stack)
                    if 'table' in child:p=child
                all_tables&=p is not None;all_scalar&=p is None
                local.append((vs,w,u,p))
            relations.append((c['denominator'],local,env))
        if all_tables:return B.Bound(n,[(d,[(vs,w,p) for vs,w,u,p in rs],e) for d,rs,e in relations],bind)
        if all_scalar:return B.SearchBound(n,[(d,[(w,sum(1<<v for v in vs),u) for vs,w,u,p in rs],e) for d,rs,e in relations],bind)
        return MixedBound(n,relations,bind)
    def check(self,name,nodes,stack=()):
        if name in stack or len(stack)>MAX_LOCAL:raise ValueError('cyclic or excessive proof')
        if name not in nodes or len(nodes)>MAX_PROOFS:raise ValueError('proof dictionary cap or missing node')
        p=nodes[name]
        if type(p) is not dict or p.get('name')!=name:raise ValueError('foreign proof key')
        n=B.integer(p.get('size'),1,MAX_LOCAL,'local size');es=B.normalized(n,p.get('edges',()))
        if p['edges']!=list(es):raise ValueError('noncanonical conflicts')
        if 'table' in p:
            if set(p)!={'name','size','edges','table'} or name!='local_'+B.digest({'size':n,'edges':list(es)}):raise ValueError('foreign table identity')
            # V158 table name hashes relation only; bind cached status to
            # entire table body, not just its semantic name.
            digest=B.digest(p)
            if name in self.memo:
                if self.memo[name][0]!=digest:raise ValueError('cached proof content mismatch')
                self.usage['cache_hits']+=1;return self.memo[name][1]
            B.check_pattern(p);u=p['table'][-1];self.usage['replay_entries']+=len(p['table'])
        else:
            if set(p)!={'name','kind','size','edges','covers','limit','result'} or p['kind']!='recursive_local_v1' or name!=named({k:v for k,v in p.items() if k!='name'})['name']:raise ValueError('foreign recursive identity')
            digest=B.digest(p);lim=B.integer(p['limit'],0,P.MAX_NODES,'proof node limit')
            # Check descendants and exact relation on every use, but do not
            # replay verified search or recompile covers on memo hits.
            if name in self.memo:
                if self.memo[name][0]!=digest:raise ValueError('cached proof content mismatch')
                for c in p['covers']:
                    for row in c['blocks']:
                        ref=row['ref'];vs=tuple(row['vertices'])
                        if ref:
                            ch=nodes.get(ref,{})
                            if ch.get('size')!=len(vs) or ch.get('edges')!=list(B.induced(vs,es)):raise ValueError('foreign cached child')
                            self.check(ref,nodes,stack+(name,))
                self.usage['cache_hits']+=1;return self.memo[name][1]
            b=self.compile(n,lambda vs:B.induced(vs,es),binding(n,es),p['covers'],nodes,True,stack+(name,))
            if lim:
                s=session(n,es,b);z=s.advance(lim)
                if B.canonical(z)!=B.canonical(p['result']):raise ValueError('search snapshot did not replay')
                self.usage['replay_nodes']+=z['expanded'];u=z['upper']
            else:
                u=b.root_upper if b else n
                if p['result']!={'upper':u}:raise ValueError('cover-only upper mismatch')
        self.memo[name]=(digest,u);self.usage['verified_nodes']+=1
        return u
    def verify_source(self,t,p,cert,projection_cap=600000):
        B.integer(projection_cap,1,P.MAX_ASSIGNMENTS,'projection cap')
        g=B.source_ground(t,p);bind={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)}
        if type(cert) is not dict or set(cert)!={'kind','binding','n','covers','nodes'} or cert['kind']!='recursive_source_v1' or cert['binding']!=bind or type(cert['n']) is not int or cert['n']!=len(g):raise ValueError('foreign source certificate')
        if set(reachable(cert['covers'],cert['nodes']))!=set(cert['nodes']):raise ValueError('unused proof evidence')
        def lookup(vs):
            k=(B.digest(bind),vs)
            if k not in self.source_cache:
                c=len(vs)**len(P.inspect(P.descriptor(B.restricted(t,g,vs),p))[3])
                if c>projection_cap:raise ValueError('source recheck cap')
                self.source_cache[k]=B.source_lookup(t,p,g,vs,projection_cap)
                self.usage['recheck_assignments']+=c
            return self.source_cache[k]
        b=self.compile(len(g),lookup,bind,cert['covers'],cert['nodes'])
        if b is None:raise ValueError('empty source cover')
        return b

def reachable(covers,nodes):
    seen=set();todo=[b['ref'] for c in covers for b in c['blocks'] if b['ref']]
    while todo:
        k=todo.pop()
        if k in seen:continue
        if k not in nodes or len(seen)>=MAX_PROOFS:raise ValueError('invalid reachable proof')
        seen.add(k)
        todo.extend(b['ref'] for c in nodes[k].get('covers',[]) for b in c['blocks'] if b['ref'])
    return seen

class Controller:
    """One catalog, one ledger, one actual task population. The generator
    yields after each paid worker quantum, retaining its recursive stack."""
    def __init__(self,runtime,budget=Budget()):
        self.runtime=runtime;self.pop=runtime.pop;self.budget=budget
        if 'recursive_bound' in self.pop.handlers:raise ValueError('controller already installed')
        self.pop.handlers['recursive_bound']=self.worker
        self.nodes={};self.jobs={};self.verifier=Verifier();self.usage=Counter();self.events=[];self.bound=None
    def select(self,rows):
        if not rows:return None
        task,v=self.runtime.term(A.choice_query(),{'_offers':tuple(rows)})
        if v!=min(rows):raise ValueError('symbolic offer mismatch')
        self.events.append(dict(event='selection',task=task,offer=list(v)));return v
    def candidates(self,g,lookup,local):
        n=len(g);defs=[]
        cap0=self.budget.source_candidate_cap if local is None else self.budget.candidate_cap
        for size,cap in ((B.BLOCK_CAP,cap0),(B.SEARCH_BLOCK_CAP,cap0),(self.budget.max_local,self.budget.large_candidates)):
            if size>n and not local:size=min(size,n)
            defs.extend(partitions(g,size,cap))
        if local is not None and local:defs.append(B.edge_cover(n,local))
        seen=set();out=[]
        for d,rows in defs:
            if (d,rows) in seen or len(rows)>B.BLOCKS_PER_COVER or any(len(vs)>=n for vs,w in rows):continue
            seen.add((d,rows));B.coverage(n,d,rows,MAX_LOCAL)
            try:items=tuple((vs,w,lookup(vs)) for vs,w in rows)
            except A.Exhausted:
                self.events.append(dict(event='probe_cutoff'));continue
            out.append((d,items))
        return out
    def planning(self,g,lookup,local):
        # One best candidate per size band, plus free alternative covers
        # requiring only the selected dependency names. Best predicted root
        # (greedy for unknown; exact checked upper for known), then cost.
        candidates=self.candidates(g,lookup,local);groups=defaultdict(list);patterns={}
        for j,(d,rs) in enumerate(candidates):
            total=0;missing=set();tier=0
            for vs,w,es in rs:
                k=identity(len(vs),es);patterns[k]=(tuple(g[i] for i in vs),es)
                tier=max(tier,0 if len(vs)<=B.BLOCK_CAP else 1 if len(vs)<=B.SEARCH_BLOCK_CAP else 2)
                if k in self.jobs:
                    name=self.jobs[k][1];u=self.verifier.memo[name][1]
                else:
                    u=P._greedy(len(vs),es,8,0).bit_count();missing.add(k)
                total+=w*u
            cost=sum((1<<len(patterns[k][0])) if len(patterns[k][0])<=B.BLOCK_CAP else self.budget.local_limit for k in missing)
            if total//d>=len(g):continue
            groups[tier].append((total//d,cost,len(rs),j))
        chosen=[];need=set()
        for tier,offers in sorted(groups.items()):
            if tier and self.usage['search_nodes']>=self.budget.search_nodes and any(row[1] for row in offers):
                offers=[row for row in offers if not row[1]]
            best=self.select(offers)
            if best is None:continue
            d,rs=candidates[best[-1]];ks={identity(len(vs),es) for vs,_,es in rs};need|=ks
            chosen.append((d,rs))
            # Reuse alternative covers at no additional local proof cost.
            for row in sorted(offers):
                if row==best or row[0]!=best[0]:continue
                c=candidates[row[-1]]
                if {identity(len(vs),es) for vs,_,es in c[1]}<=need and len(chosen)<MAX_COVERS:chosen.append(c)
        return chosen,patterns,need
    def covers(self,g,lookup,es=None):
        choices,patterns,need=self.planning(g,lookup,es)
        # Smaller child tasks first; strict cardinality descent.
        for k in sorted(need,key=lambda k:(len(patterns[k][0]),k)):
            if k in self.jobs:
                self.usage['name_reuses']+=1;continue
            cg,ce=patterns[k];yield from self.solve(cg,ce,self.budget.local_limit)
        out=[];deps=set()
        for d,rs in choices:
            rows=[]
            for vs,w,ce in rs:
                value=self.jobs.get(identity(len(vs),ce))
                if value:deps.add(value[0]);ref=value[1]
                else:ref='' # only cardinality of block, never estimate
                rows.append((vs,w,ref))
            out.append((d,tuple(rows)))
        return tuple(out),tuple(sorted(deps))
    def worker(self,d,ins,state,spent):
        o=dict(d[Q.OPTIONS]);phase=o['phase']
        if phase=='source':
            t=Q.decode_goal(d);p=dict(d[Q.ENV]);g=B.source_ground(t,p);cs=rows_data(o['covers'])
            refs={b['ref'] for c in cs for b in c['blocks'] if b['ref']}
            if refs!={i.result['name'] for i in ins}:raise ValueError('foreign source dependencies')
            ns={k:deepcopy(self.nodes[k]) for k in reachable(cs,self.nodes)}
            cert=dict(kind='recursive_source_v1',n=len(g),binding={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)},covers=cs,nodes=ns)
            b=self.verifier.verify_source(t,p,cert,self.budget.projection_cap);self.bound=b
            return Q.Step('done',1,result=cert,public=('checked_source',b.root_upper))
        n=o['size'];es=o['edges'];k=identity(n,es)
        if phase=='table':
            if ins or o['covers']:raise ValueError('unexpected leaf dependency')
            node=B.local_pattern(n,es);name=node['name'];self.nodes[name]=node;u=self.verifier.check(name,self.nodes)
            return Q.Step('done',1<<n,result={'name':name},public=(k,u,True))
        cs=rows_data(o['covers'])
        refs={b['ref'] for c in cs for b in c['blocks'] if b['ref']}
        if refs!={i.result['name'] for i in ins}:raise ValueError('foreign local dependencies')
        limit=o['limit']
        if state is None:
            b=self.verifier.compile(n,lambda vs:B.induced(vs,es),binding(n,es),cs,self.nodes,True)
            state=(b,session(n,es,b) if limit else None)
        b,s=state
        if limit:
            before=s.nodes;end=min(limit,before+o['quantum']);z=s.advance(end);work=s.nodes-before
            if not z['proved_relaxation'] and end<limit:return Q.Step('pending',work,state,public=(k,z['upper'],False))
        else:z={'upper':b.root_upper if b else n};work=0
        node=named(dict(kind='recursive_local_v1',size=n,edges=list(es),covers=cs,limit=end if limit else 0,result=z))
        name=node['name'];self.nodes[name]=node;u=self.verifier.check(name,self.nodes)
        return Q.Step('done',work,state,result={'name':name},public=(k,u,bool(z.get('proved_relaxation',False))))
    def solve(self,g,es,limit=None):
        n=len(g);es=B.normalized(n,es);k=identity(n,es)
        if k in self.jobs:self.usage['name_reuses']+=1;return self.jobs[k]
        if n>self.budget.max_local:raise ValueError('local cap')
        if n<=B.BLOCK_CAP:
            if self.usage['table_entries']+(1<<n)>self.budget.table_entries:return None
            phase='table';cs=();deps=();lim=0
        else:
            phase='search';cs,deps=yield from self.covers(g,lambda vs:B.induced(vs,es),es)
            lim=min(self.budget.local_limit if limit is None else limit,self.budget.search_nodes-self.usage['search_nodes'])
        d=Q.descriptor('recursive_bound',options={'phase':phase,'size':n,'edges':es,'covers':cs,'limit':lim,'quantum':self.budget.quantum},deps=deps,depth=1)
        tid=self.pop.submit(d);r=self.pop.records[tid]
        while r.status=='pending':
            before=r.spent;self.pop.step(tid);work=r.spent-before
            self.usage['table_entries' if phase=='table' else 'search_nodes']+=work
            e=dict(event='worker',task=tid,size=n,phase=phase,status=r.status,work=work,spent=r.spent,dependencies=list(deps))
            self.events.append(e);yield e
        if r.status!='done':raise ValueError('worker failed')
        self.jobs[k]=(tid,r.result['name']);return self.jobs[k]
    def source(self,t,p):
        g=B.source_ground(t,p);lookup_cache={}
        def lookup(vs):
            if vs not in lookup_cache:
                cost=len(vs)**len(P.inspect(P.descriptor(B.restricted(t,g,vs),p))[3])
                if cost>self.budget.projection_cap or self.usage['assignments']+cost>self.budget.assignments:raise A.Exhausted('assignment cap')
                lookup_cache[vs]=B.source_lookup(t,p,g,vs,self.budget.projection_cap);self.usage['assignments']+=cost
            return lookup_cache[vs]
        cs,deps=yield from self.covers(g,lookup)
        if not cs:return None
        d=Q.descriptor('recursive_bound',t,env=p,options={'phase':'source','covers':cs},deps=deps,depth=1)
        tid=self.pop.submit(d);r=self.pop.records[tid]
        self.pop.step(tid);self.events.append(dict(event='source',task=tid,dependencies=list(deps),upper=r.public[-1]))
        yield self.events[-1]
        return r.result
    def stats(self):
        return dict(usage=dict(self.usage),verification=dict(self.verifier.usage),jobs=len(self.jobs),events=deepcopy(self.events))

def drain(gen):
    while True:
        try:next(gen)
        except StopIteration as e:return e.value
