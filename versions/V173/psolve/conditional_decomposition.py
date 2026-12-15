"""V172: bounded separator discovery and checked conditional exact composition.

Host rules supplied explicitly. No learned separator or new trusted table
worker. The independent checker reconstructs every assignment/restriction.
"""
from collections import Counter
from copy import deepcopy
from itertools import permutations,product
from math import factorial,prod
from . import (proof_obligations as O, scoped_preferences as S, costed_bounds as C,
               recursive_bounds as D,bound_composition as B,evidence_allocation as E,
               projection as P,terms as T)

WIDTH=3
PERMUTATION_CAP=64
PLAN_CAP=80000

class Cutoff(Exception):pass
class Meter:
    def __init__(self,cap):
        self.cap=cap;self.counts=Counter();self.work=0
    def tick(self,k,n=1):
        if n<0:raise ValueError('negative charge')
        if self.work+n>self.cap:
            self.counts[k]+=self.cap-self.work;self.work=self.cap;raise Cutoff
        self.counts[k]+=n;self.work+=n

def indices(m):
    return tuple(b.bit_length()-1 for b in P.bits(m))

def mask(vs):return sum(1<<i for i in vs)

def primal(n,es,meter):
    adj=[0]*n;meter.tick('adjacency',n)
    for e in es:
        vs=indices(e);meter.tick('adjacency',1+len(vs))
        for i in vs:adj[i]|=e^(1<<i)
    return adj

def groups(adj,active,meter):
    out=[];left=active
    while left:
        todo=left&-left;seen=todo
        while todo:
            b=todo&-todo;todo^=b
            meter.tick('connectivity')
            more=adj[b.bit_length()-1]&active&~seen
            todo|=more;seen|=more
        left&=~seen;out.append(seen)
    return tuple(sorted(out,key=lambda m:(-m.bit_count(),m)))

def discover(n,es,meter):
    """No hints. Greedy oversized-component degree first; if unresolved,
    bounded immediate split-quality search. Incompleteness is explicit."""
    adj=primal(n,es,meter);full=(1<<n)-1;initial=groups(adj,full,meter)
    if initial[0].bit_count()<=B.BLOCK_CAP:return None,'already_small_components'
    for mode in ('degree','split'):
        sep=0;gg=initial
        for _ in range(WIDTH):
            active=full^sep;large=gg[0];vs=indices(large)
            if mode=='degree':
                meter.tick('separator_candidates',len(vs))
                i=min(vs,key=lambda i:(-(adj[i]&large).bit_count(),i))
            else:
                options=[]
                for i in vs:
                    trial=groups(adj,active^(1<<i),meter)
                    sizes=[m.bit_count() for m in trial]
                    meter.tick('separator_candidates')
                    key=(max(sizes,default=0),sum(k for k in sizes if k>B.BLOCK_CAP),-(adj[i]&large).bit_count(),i)
                    options.append(key)
                i=min(options)[-1]
            sep|=1<<i;gg=groups(adj,full^sep,meter)
            if max((m.bit_count() for m in gg),default=0)<=B.BLOCK_CAP:
                return (indices(sep),tuple(sorted(indices(m) for m in gg))),mode
    return None,'width_or_search_unresolved'

def relabel(n,es,order,meter):
    inv={old:new for new,old in enumerate(order)}
    meter.tick('relabel',n+sum(1+e.bit_count() for e in es))
    return B.normalized(n,(sum(1<<inv[i] for i in indices(e)) for e in es))

def canonical(n,es,meter,enabled=True):
    """Exact transport, not an assumption of isomorphism. Refine incidence
    colors then enumerate at most PERMUTATION_CAP residual permutations.
    If beyond cap, return positional form without asserting equivalence."""
    es=B.normalized(n,es);identity=tuple(range(n))
    if not enabled:return es,identity,'positional'
    members=[indices(e) for e in es];inc=[[] for _ in range(n)]
    meter.tick('color',n+sum(1+len(vs) for vs in members))
    for j,vs in enumerate(members):
        for v in vs:inc[v].append(j)
    col=(0,)*n
    for _ in range(n+1):
        labels=[tuple(sorted(col[v] for v in vs)) for vs in members]
        sig=[(col[i],tuple(sorted(labels[j] for j in inc[i]))) for i in range(n)]
        meter.tick('color',n+sum(1+2*len(vs) for vs in members))
        ids={x:i for i,x in enumerate(sorted(set(sig)))}
        new=tuple(ids[z] for z in sig)
        if new==col:break
        col=new
    else:raise ValueError('non-stabilizing incidence refinement')
    cells=[tuple(i for i in range(n) if col[i]==c) for c in sorted(set(col))]
    if prod(factorial(len(vs)) for vs in cells)>PERMUTATION_CAP:
        return es,identity,'permutation_cap'
    best=None
    for p in product(*(permutations(vs) for vs in cells)):
        order=tuple(i for vs in p for i in vs)
        key=(relabel(n,es,order,meter),order)
        if best is None or key<best:best=key
    return best[0],best[1],'canonical'

def verify_charge(n,es,sep,blocks):
    # Conservative structural-scan proxy: separator partition, all branches,
    # induced relation of every block and full witness validation. Counts are
    # not Python instruction counts. Internal table replay already charged.
    return n+len(es)*len(blocks)+(1<<len(sep))*(n+len(es)*(len(blocks)+1))+len(es)

def condition(es,sep,chosen):
    outside=[];excluded=None;omitted=sep^chosen
    for e in es:
        if e&omitted:continue
        rem=e&~sep
        if not rem:excluded=e;break
        outside.append(rem)
    return excluded,tuple(outside)

def prepare(n,es,sep,blocks,meter,use_canonical):
    sm=mask(sep);bm=[mask(vs) for vs in blocks];loc={}
    for j,vs in enumerate(blocks):
        loc.update({v:(j,i) for i,v in enumerate(vs)})
    meter.tick('assignment',n)
    raw_cache={};patterns={};branches=[];counts=Counter()
    for j in range(1<<len(sep)):
        chosen=mask(v for i,v in enumerate(sep) if j>>i&1)
        meter.tick('assignment',len(es)+len(sep))
        forbidden,residual=condition(es,sm,chosen)
        if forbidden is not None:
            branches.append(dict(chosen=chosen,conflict=forbidden));continue
        locals_=[[] for _ in blocks]
        for e in residual:
            vs=indices(e);q=loc[vs[0]][0]
            meter.tick('projection',1+len(vs))
            if e&bm[q]!=e:raise ValueError('conditional crossing block')
            locals_[q].append(sum(1<<loc[v][1] for v in vs))
        parts=[]
        for vs,local in zip(blocks,locals_):
            k=len(vs);le=B.normalized(k,local);raw=(k,le)
            meter.tick('pattern_lookup',1+len(le))
            if raw not in raw_cache:
                ce,p,kind=canonical(k,le,meter,use_canonical)
                raw_cache[raw]=(ce,p);counts[kind]+=1
            ce,p=raw_cache[raw];key=D.identity(k,ce)
            patterns[key]=(k,ce)
            parts.append((tuple(vs[i] for i in p),key))
        branches.append(dict(chosen=chosen,parts=parts))
    return branches,patterns,dict(raw_patterns=len(raw_cache),unique_patterns=len(patterns),
        pattern_occurrences=sum(len(z.get('parts',())) for z in branches),canonical_modes=dict(counts))

def verify(n,es,cert,live=None):
    """Independent checker: exhaustive separator assignments, induced
    residual conflicts, permutation transport, existing table verification.
    Does NOT trust discovery, canonicalization, cost or predicted scores."""
    es=B.normalized(n,es)
    if set(cert)!={'kind','binding','separator','blocks','branches','tables','witness'} or cert['kind']!='conditional_exact_v1' or cert['binding']!=D.binding(n,es):
        raise ValueError('conditional certificate binding')
    sep=tuple(cert['separator']);blocks=tuple(tuple(vs) for vs in cert['blocks'])
    if not 1<=len(sep)<=WIDTH or tuple(sorted(set(sep)))!=sep or any(type(v) is not int for v in sep):
        raise ValueError('separator')
    if tuple(sorted(blocks))!=blocks or any(tuple(sorted(set(vs)))!=vs or not 1<=len(vs)<=B.BLOCK_CAP or any(type(v) is not int for v in vs) for vs in blocks):
        raise ValueError('block schema')
    if sorted([*sep,*(v for vs in blocks for v in vs)])!=list(range(n)):
        raise ValueError('nonpartition')
    sm=mask(sep);bm=[mask(vs) for vs in blocks]
    for e in es:
        rem=e&~sm
        if rem and sum(rem&b==rem for b in bm)!=1:raise ValueError('crossing separator')
    tables=cert['tables'];branches=cert['branches']
    if type(tables) is not dict or len(tables)>D.MAX_PROOFS or len(branches)!=1<<len(sep):raise ValueError('branch or table count')
    verifier=D.Verifier() if live is None else live
    refs=set();scores=[]
    for j,r in enumerate(branches):
        chosen=mask(v for i,v in enumerate(sep) if j>>i&1)
        if r.get('chosen')!=chosen:raise ValueError('missing assignment')
        if 'conflict' in r:
            if set(r)!={'chosen','conflict'} or r['conflict'] not in es or r['conflict']&chosen!=r['conflict']:
                raise ValueError('invalid excluded assignment')
            continue
        if set(r)!={'chosen','parts','upper'} or len(r['parts'])!=len(blocks):raise ValueError('branch schema')
        # Independent conditional restriction: remove any edge meeting an
        # omitted separator vertex; strip selected separator vertices.
        if any(e&chosen==e for e in es):raise ValueError('infeasible branch not excluded')
        residual=tuple(e&~sm for e in es if not e&(sm^chosen))
        score=chosen.bit_count()
        for vs,p in zip(blocks,r['parts']):
            if set(p)!={'order','ref'} or tuple(sorted(p['order']))!=vs:raise ValueError('foreign permutation')
            ref=p['ref'];node=tables.get(ref)
            if not isinstance(node,dict) or 'table' not in node or node['size']!=len(vs) or node['edges']!=list(B.induced(tuple(p['order']),residual)):
                raise ValueError('foreign conditional table')
            score+=verifier.check(ref,tables);refs.add(ref)
        if type(r['upper']) is not int or r['upper']!=score:raise ValueError('wrong conditional sum')
        scores.append(score)
    if refs!=set(tables) or not scores:raise ValueError('unused tables or no feasible assignment')
    w=cert['witness']
    if w!=E.witness_certificate(n,es,w.get('mask')) or w['lower']!=max(scores):
        raise ValueError('not exact conditional witness')
    return dict(lower=w['lower'],upper=max(scores),exact=True,replay=dict(verifier.usage),
                structural_replay_proxy=verify_charge(n,es,sep,blocks))

def verify_any(n,es,cert):
    return verify(n,es,cert) if cert.get('kind')=='conditional_exact_v1' else E.verify(n,es,cert)

class ComponentOnly(O.Controller):
    """V171 component-only control, bypass only the neutral offered-cover planner."""
    def decide(self,rows,context):return S.Controller.decide(self,rows,context)

class Controller(O.Controller):
    def __init__(self,*args,canonicalize=True,**kwargs):
        super().__init__(*args,**kwargs)
        self.canonicalize=canonicalize;self.conditional_trace=None
    def paid(self):
        return super().paid()+self.usage['conditional_planning']+self.usage['conditional_check']
    def optimize(self,g,es,limit=100000):
        n=len(g);es=B.normalized(n,es)
        B.integer(n,1,self.budget.max_local,'root size');B.integer(limit,0,P.MAX_NODES,'root allowance')
        if self.root_started or self.reserve:raise ValueError('one root')
        meter=Meter(min(PLAN_CAP,self.remaining()//2))
        tr=dict(status='unresolved',canonicalize=self.canonicalize,binding=D.binding(n,es))
        self.conditional_trace=tr
        route=None;plan=None
        try:
            route,reason=discover(n,es,meter);tr['reason']=reason
            if route is not None:
                sep,blocks=route;tr.update(separator=sep,blocks=blocks)
                plan=prepare(n,es,sep,blocks,meter,self.canonicalize)
        except Cutoff:tr['reason']='planning_cap'
        self.usage['conditional_planning']+=meter.work;tr.update(planning=meter.work,planning_counts=dict(meter.counts))
        if plan is not None:
            branches,patterns,detail=plan;tr.update(detail)
            entries=sum(1<<k for k,ce in patterns.values())
            check=verify_charge(n,es,sep,blocks);recover=sum(len(vs)**2 for vs in blocks)+len(es)
            needed=2*entries+check+recover
            tr.update(entries=entries,check_proxy=check,work_bound=meter.work+needed)
            if (entries<=self.budget.table_entries and len(patterns)<=D.MAX_PROOFS and needed<=self.remaining()):
                self.root_started=True;tr['goals']=O.goals(self.runtime,0,n)
                refs={}
                for key,(k,ce) in sorted(patterns.items()):
                    job=yield from C.Controller.solve(self,tuple(range(k)),ce)
                    if job is None:raise ValueError('admitted table missing')
                    refs[key]=job[1]
                out=[];scores=[]
                for j,r in enumerate(branches):
                    if 'conflict' in r:out.append(r);continue
                    parts=[dict(order=order,ref=refs[key]) for order,key in r['parts']]
                    u=r['chosen'].bit_count()+sum(self.nodes[p['ref']]['table'][-1] for p in parts)
                    out.append(dict(chosen=r['chosen'],parts=parts,upper=u));scores.append((u,-j))
                x=T.var('_conditional');task,best=self.runtime.term(T.maximum(x,T.wrap(tuple(scores)),x),{})
                if best!=max(scores):raise ValueError('symbolic conditional maximum mismatch')
                selected=out[-best[1]];w=selected['chosen'];checks=0
                for p in selected['parts']:
                    m,k=O.table_witness(self.nodes[p['ref']]['table']);checks+=k
                    w|=mask(v for i,v in enumerate(p['order']) if m>>i&1)
                w=E.witness_certificate(n,es,w)
                self.usage['root_witness_checks']+=checks+len(es)
                self.usage['conditional_check']+=check
                cert=dict(kind='conditional_exact_v1',binding=D.binding(n,es),separator=sep,blocks=blocks,
                          branches=out,tables=deepcopy(self.nodes),witness=w)
                # JSON wire format, independent of live tuple representation.
                import json
                cert=json.loads(json.dumps(cert))
                verified=verify(n,es,cert,self.verifier)
                if not verified['exact'] or self.remaining()<0:raise ValueError('conditional accounting')
                # All occurrences after the first are checked name transports.
                self.usage['conditional_name_reuses']+=detail['pattern_occurrences']-len(patterns)
                tr.update(status='closed',reason='checked_exact',maximum_task=task,best_assignment=selected['chosen'],actual_work=self.paid(),witness_checks=checks,lower=w['lower'],upper=w['lower'])
                return cert
            tr['reason']='table_or_total_budget'
        return (yield from super().optimize(g,es,limit))
