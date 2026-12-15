"""V158 checked local cardinality bounds and positive integer coverage.

Opt-in only. A local table is exact over a finite conflict family.
For any feasible S and block B, |S intersect B| <= local_bound(B).
Nonnegative weighted coverage combines these into global bounds.
No change to historical engine, branch choice or certificate checker.
"""
from collections import defaultdict
from itertools import combinations, product
from hashlib import sha256
from copy import deepcopy
import random,time,math
from . import projection as P, terms as T, reasoning as R, resumable_optimization as O, task_population as Q

BLOCK_CAP=12
COVER_CAP=24
BLOCKS_PER_COVER=512
TABLE_ENTRY_CAP=262144
LARGE_GROUND_CAP=256
SEARCH_BLOCK_CAP=32
SEARCH_LOCAL_ASSIGNMENT_CAP=32768
LOCAL_ASSIGNMENT_CAP=4096

def canonical(x):return P.canonical(x)
def digest(x):return sha256(canonical(x).encode()).hexdigest()
def integer(x,lo,hi,label):
    if type(x) is not int or not lo<=x<=hi:raise ValueError('invalid '+label)
    return x
def normalized(n,edges):
    integer(n,0,LARGE_GROUND_CAP,'ground size')
    a=tuple(edges)
    if any(type(e) is not int or not 0<e<(1<<n) for e in a):raise ValueError('invalid conflict mask')
    return tuple(sorted(set(a),key=lambda e:(e.bit_count(),e)))
def local_pattern(n,edges):
    """Construct all-mask optimal bounds using the existing conflict branch law.
    Every feasible subset of a conflicting mask omits some member of its edge.
    """
    integer(n,1,BLOCK_CAP,'block size');edges=normalized(n,edges)
    table=[0]*(1<<n)
    for m in range(1,1<<n):
        e=next((e for e in edges if m&e==e),0)
        table[m]=max(table[m^b] for b in P.bits(e)) if e else m.bit_count()
    key={'size':n,'edges':list(edges)}
    return dict(name='local_'+digest(key),**key,table=table)
def check_pattern(p):
    """Independent check: enumerate all feasible local masks, then perform
    a max-over-subsets transform. Unlike the producer no conflict branching.
    """
    if type(p) is not dict or set(p)!= {'name','size','edges','table'}:raise ValueError('invalid local pattern schema')
    n=integer(p['size'],1,BLOCK_CAP,'block size');es=normalized(n,p['edges'])
    if list(es)!=p['edges'] or p['name']!='local_'+digest({'size':n,'edges':list(es)}):raise ValueError('noncanonical local identity')
    if type(p['table']) is not list or len(p['table'])!=1<<n or any(type(x) is not int or not 0<=x<=n for x in p['table']):
        raise ValueError('bad local bound table')
    u=[m.bit_count() if not any(m&e==e for e in es) else 0 for m in range(1<<n)]
    for j in range(n):
        b=1<<j
        for m in range(1<<n):
            if m&b:u[m]=max(u[m],u[m^b])
    if u!=p['table']:raise ValueError('local bound does not replay')
    return True

def induced(vertices,edges):
    mask=sum(1<<v for v in vertices)
    return normalized(len(vertices),(sum(1<<i for i,v in enumerate(vertices) if e>>v&1) for e in edges if e&mask==e))

def coverage_query():
    """Ordinary T proof of integer weighted coverage over all ground indices."""
    x,r=map(T.var,('_index','_block'));rows=T.param('_blocks')
    return T.forall(x,T.integers(0,T.param('_n')-1),
                    T.total(r,rows,r[1],T.member(x,r[0]))>=T.param('_denominator'))
def sum_query():
    r=T.var('_bound_row')
    return T.total(r,T.param('_bounds'),r[0]*r[1])//T.param('_denominator')

def coverage(n,den,blocks,block_cap=BLOCK_CAP):
    integer(n,1,LARGE_GROUND_CAP,'ground size');integer(den,1,512,'denominator')
    if not 1<=len(blocks)<=BLOCKS_PER_COVER:raise ValueError('block count cap')
    counts=[0]*n;rows=[]
    for vs,w in blocks:
        if type(vs) is not tuple or not 1<=len(vs)<=block_cap or any(type(v) is not int or not 0<=v<n for v in vs) or tuple(sorted(set(vs)))!=vs:
            raise ValueError('invalid block vertices')
        integer(w,1,512,'weight')
        rows.append((frozenset(vs),w))
        for v in vs:counts[v]+=w
    env={'_n':n,'_blocks':tuple(rows),'_denominator':den}
    direct=all(c>=den for c in counts)
    if bool(T.fast(coverage_query())(env))!=direct or not direct:raise ValueError('missing weighted coverage')
    return env

def partitions(ground,max_block=BLOCK_CAP,cap=12,seed=0):
    """Supplied generic candidate grammar: coordinate fibers of tuple
    values and contiguous/random index chunks. No source predicate labels.
    Prefer larger fibers, then fewer blocks and deterministic axis order.
    """
    integer(max_block,1,SEARCH_BLOCK_CAP,'block size');integer(cap,1,COVER_CAP,'cover cap')
    g=tuple(ground);n=integer(len(g),1,LARGE_GROUND_CAP,'ground size')
    candidates=[]
    if all(type(v) is tuple and len(v)==len(g[0]) for v in g) and 1<=len(g[0])<=8:
        d=len(g[0])
        for take in range(1,d+1):
            for free in combinations(range(d),take):
                groups=defaultdict(list)
                for i,v in enumerate(g):groups[tuple(v[j] for j in range(d) if j not in free)].append(i)
                blocks=tuple(sorted(tuple(x) for x in groups.values()))
                if max(map(len,blocks))<=max_block:
                    candidates.append(((-sum(len(b)**2 for b in blocks),len(blocks),free),blocks))
    seen=set();out=[]
    for _,blocks in sorted(candidates):
        if blocks not in seen:
            seen.add(blocks);out.append((1,tuple((b,1) for b in blocks)))
            if len(out)>=cap:break
    # Reserve generic chunk controls when requested capacity allows.
    for order in (list(range(n)),random.Random(seed).sample(range(n),n)):
        if len(out)>=cap:break
        blocks=tuple(sorted(tuple(sorted(order[j:j+max_block])) for j in range(0,n,max_block)))
        if blocks not in seen:
            seen.add(blocks);out.append((1,tuple((b,1) for b in blocks)))
    return tuple(out)

def edge_cover(n,edges):
    """An overlapping cover control: conflict blocks and singleton slack.
    Regular pair conflicts can give odd-cycle rounding; no graph special case.
    """
    es=normalized(n,edges);blocks=[tuple(b.bit_length()-1 for b in P.bits(e)) for e in es if e.bit_count()<=BLOCK_CAP]
    counts=[0]*n
    for b in blocks:
        for v in b:counts[v]+=1
    d=min((c for c in counts if c),default=1)
    return d,tuple([(b,1) for b in blocks]+[((i,),d) for i,c in enumerate(counts) if not c])

def _make(n,definitions,lookup,binding):
    integer(n,1,LARGE_GROUND_CAP,'ground size')
    if not 1<=len(definitions)<=COVER_CAP:raise ValueError('cover count cap')
    patterns={};covers=[];slots=0
    for den,blocks in definitions:
        coverage(n,den,blocks);out=[]
        for vs,w in blocks:
            es=lookup(vs);key={'size':len(vs),'edges':list(es)}
            name='local_'+digest(key)
            if name not in patterns:
                slots+=1<<len(vs)
                if slots>TABLE_ENTRY_CAP:raise ValueError('local table budget')
                patterns[name]=local_pattern(len(vs),es)
            out.append(dict(vertices=list(vs),weight=w,pattern=name))
        covers.append(dict(denominator=den,blocks=out))
    return dict(kind='weighted_local_bounds_v1',n=n,binding=binding,patterns=patterns,covers=covers)

def _check(cert,n,lookup,binding):
    if type(cert) is not dict or set(cert)!= {'kind','n','binding','patterns','covers'} or cert['kind']!='weighted_local_bounds_v1' or type(cert['n']) is not int or cert['n']!=n or cert['binding']!=binding:
        raise ValueError('foreign bound context')
    ps=cert['patterns'];covers=cert['covers']
    if type(ps) is not dict or type(covers) is not list or not 1<=len(covers)<=COVER_CAP:raise ValueError('invalid certificate collections')
    slots=0
    for name,p in ps.items():
        if name!=p['name']:raise ValueError('foreign pattern key')
        integer(p['size'],1,BLOCK_CAP,'block size');slots+=1<<p['size']
        if slots>TABLE_ENTRY_CAP:raise ValueError('local table budget')
        check_pattern(p)
    used=set();relations=[];cache={}
    for c in covers:
        if set(c)!= {'denominator','blocks'}:raise ValueError('invalid cover schema')
        den=c['denominator'];blocks=c['blocks'];rows=[]
        if type(blocks) is not list:raise ValueError('invalid blocks')
        for b in blocks:
            if set(b)!= {'vertices','weight','pattern'} or type(b['vertices']) is not list or b['pattern'] not in ps:raise ValueError('bad block')
            rows.append((tuple(b['vertices']),b['weight']))
        env=coverage(n,den,tuple(rows))
        local=[]
        for (vs,w),b in zip(rows,blocks):
            p=ps[b['pattern']];used.add(b['pattern'])
            if vs not in cache:cache[vs]=lookup(vs)
            if p['size']!=len(vs) or p['edges']!=list(cache[vs]):raise ValueError('local pattern not induced by source')
            local.append((vs,w,p))
        relations.append((den,local,env))
    if set(ps)!=used:raise ValueError('unused pattern evidence')
    return relations

class Bound:
    """Validated, compiled mask lookups. Tables are not proof until checked."""
    def __init__(self,n,relations,binding):
        self.n=n;self.binding=deepcopy(binding);self.calls=0;self.covers=[];self.evidence=[];maps={}
        for den,local,env in relations:
            compiled=[];facts=[]
            for vs,w,p in local:
                key=(vs,p['name'])
                if key not in maps:
                    global_bits=[1<<v for v in vs];mapping={0:p['table'][0]};masks=[0]*(1<<len(vs))
                    for m in range(1,1<<len(vs)):
                        b=m&-m;masks[m]=masks[m^b]|global_bits[b.bit_length()-1];mapping[masks[m]]=p['table'][m]
                    maps[key]=(sum(global_bits),mapping)
                mask,lut=maps[key];compiled.append((w,mask,lut));facts.append((w,p['table'][-1]))
            self.covers.append((den,tuple(compiled)))
            direct=sum(w*b for w,b in facts)//den
            sumenv={'_bounds':tuple(facts),'_denominator':den}
            if T.fast(sum_query())(sumenv)!=direct:raise ValueError('sum composition mismatch')
            self.evidence.append(dict(coverage_env=env,sum_env=sumenv,root_upper=direct))
        self.root_upper=min(e['root_upper'] for e in self.evidence)
    def upper(self,mask):
        if type(mask) is not int or not 0<=mask<1<<self.n:raise ValueError('bad residual mask')
        self.calls+=1
        return min(sum(w*lut[mask&m] for w,m,lut in blocks)//den for den,blocks in self.covers)

def conflict_certificate(n,edges,definitions):
    es=normalized(n,edges);return _make(n,definitions,lambda vs:induced(vs,es),{'kind':'conflicts','digest':digest([n,list(es)])})
def verify_conflicts(n,edges,cert):
    es=normalized(n,edges);b={'kind':'conflicts','digest':digest([n,list(es)])};r=_check(cert,n,lambda vs:induced(vs,es),b)
    return Bound(n,r,b)

class CoveredMaximumSession(O.MaximumSession):
    """Same existing retained search, only the offer-bound strengthened."""
    def __init__(self,n,edges,bound,restarts=32,seed=0):
        if type(bound) not in (Bound,SearchBound,CombinedBound) or bound.n!=n or bound.binding!={'kind':'conflicts','digest':digest([n,list(normalized(n,edges))])}:raise ValueError('foreign bound context')
        self.bound=bound
        super().__init__(n,edges,restarts,seed)
    def _offer(self,mask,active):
        if not active:
            if mask.bit_count()>self.best.bit_count():self.best=mask
            return
        u=min(P._upper(mask,active),self.bound.upper(mask))
        if u>self.best.bit_count():
            import heapq
            self.serial+=1;heapq.heappush(self.heap,(-u,-mask.bit_count(),self.serial,mask,active))

def size_bounded(t,p):
    """Static finite-ground preflight using historical syntax/_static, but
    a separate explicit local-cover cap. Never alters P.MAX_GROUND.
    """
    if t.op=='dom_integers':
        lo,hi=map(lambda x:P._static(x,p),t.args);n=max(0,hi-lo+1)
    elif t.op=='dom_cells':
        a,b=map(lambda x:P._static(x,p),t.args);n=max(0,a)*max(0,b)
    elif t.op=='dom_sequences':
        a,k=t.args;k=P._static(k,p);integer(k,0,16,'sequence length');n=size_bounded(a,p)**k
    elif t.op=='dom_tuples':n=math.prod(size_bounded(x,p) for x in t.args)
    elif t.op=='const' and type(t.args[0]) in (tuple,frozenset,str):n=len(t.args[0])
    else:raise P.Unsupported('ground not admitted by local cover')
    if n>LARGE_GROUND_CAP:raise P.Unsupported('local cover ground cap')
    return n
def source_ground(t,p):
    # No assumption on source outside the admitted unrestricted cardinal
    # max shape. P.inspect on each restriction checks all quantifiers.
    if t.op!='maximum' or t.args[0].op!='var' or t.args[1].op!='dom_subsets' or not R.same(t.args[2],T.card(t.args[0])):
        raise P.Unsupported('not unrestricted cardinal maximum')
    g,k=t.args[1].args
    if not (k.op=='const' and k.args[0] is None):raise P.Unsupported('restricted subset cardinality')
    P.descriptor(t,p);n=size_bounded(g,p);vs=tuple(T.fast(g)(p))
    if not n or len(vs)!=n or len(set(vs))!=n:raise P.Unsupported('invalid ground')
    R.encode(vs);return vs
def restricted(t,g,vs):
    return T.Node(t.op,t.args[0],T.subsets(T.wrap(tuple(g[i] for i in vs))),*t.args[2:])
def source_lookup(t,p,g,vs,cap=LOCAL_ASSIGNMENT_CAP):
    c=P.projection(P.descriptor(restricted(t,g,vs),p),cap)
    if not c['complete'] or R.decode(c['ground'])!=tuple(g[i] for i in vs):raise ValueError('incomplete restricted projection')
    # Independent check of original restricted literal predicate on each
    # forbidden support. Replay projection supplies exact restricted family.
    P.check_projection(c,False)
    return normalized(len(vs),(r['mask'] for r in c['conflicts']))
def source_certificate(t,p,definitions):
    g=source_ground(t,p)
    b={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)}
    cache={}
    def lookup(vs):
        if vs not in cache:cache[vs]=source_lookup(t,p,g,vs)
        return cache[vs]
    return _make(len(g),definitions,lookup,b)
def verify_source(t,p,cert):
    g=source_ground(t,p)
    b={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)}
    return Bound(len(g),_check(cert,len(g),lambda vs:source_lookup(t,p,g,vs),b),b)

def greedy_source(t,p,certificate,restarts=4,seed=0,deadline_ns=None):
    """Large-ground feasible incumbent only. Generic universal increment:
    test assignments containing the newly offered point, then recheck the
    whole original predicate. Does not produce a global conflict family.
    """
    integer(restarts,1,32,'restarts');g=source_ground(t,p)
    first=tuple(certificate['covers'][0]['blocks'][0]['vertices'])
    _,_,name,names,body,cond,_,_=P.inspect(P.descriptor(restricted(t,g,first),p))
    pred=T.fast(body);full=T.fast(cond);rng=random.Random(seed)
    best=frozenset();attempts=0;started=0;done=0
    for k in range(restarts):
        order=list(g);started+=1;offered=0
        if k:rng.shuffle(order)
        selected=[]
        for v in order:
            if deadline_ns is not None and time.monotonic_ns()>=deadline_ns:break
            attempts+=1;offered+=1;a=tuple(selected)+(v,);ok=True
            env=dict(p)
            for j in range(len(names)):
                for row in product(a,repeat=len(names)-1):
                    env.update(zip(names,row[:j]+(v,)+row[j:]))
                    if pred(env) is not True:ok=False;break
                if not ok:break
            if ok:selected.append(v)
        w=frozenset(selected)
        if not full(dict(p,**{name:w})):raise ValueError('invalid original incumbent')
        if len(w)>len(best):best=w
        done+=int(offered==len(order))
        if deadline_ns is not None and time.monotonic_ns()>=deadline_ns:break
    return dict(lower=len(best),witness=R.encode(best),attempted_vertices=attempts,restarts_started=started,restarts_completed=done)

def term_evidence(runtime,bound):
    """Actual ordinary term task checks for coverage and root composition."""
    out=[]
    for e in bound.evidence:
        c,v=runtime.term(coverage_query(),e['coverage_env']);s,u=runtime.term(sum_query(),e['sum_env'])
        if v is not True or u!=e['root_upper']:raise ValueError('symbolic bound evidence mismatch')
        out.append(dict(coverage_task=c,sum_task=s,upper=u))
    return out

def search_proof(n,edges,cover_certificate,limit,result,restarts=32,seed=0):
    """Name the exact search proof from a completed bounded run.
    The consumer MUST replay it before using the upper bound.
    """
    integer(n,1,SEARCH_BLOCK_CAP,'search block size')
    integer(limit,1,P.MAX_NODES,'search proof node limit')
    if result['upper']!=result['relaxation_lower'] or result['proved_relaxation'] is not True:raise ValueError('unresolved subproblem')
    body=dict(kind='exact_local_search_v1',size=n,edges=list(normalized(n,edges)),cover=deepcopy(cover_certificate),
              limit=limit,restarts=restarts,seed=seed,result=deepcopy(result))
    return dict(name='search_'+digest(body),**body)

def verify_search_proof(proof):
    fields={'name','kind','size','edges','cover','limit','restarts','seed','result'}
    if type(proof) is not dict or set(proof)!=fields or proof['kind']!='exact_local_search_v1':raise ValueError('invalid local search proof')
    if proof['name']!='search_'+digest({k:v for k,v in proof.items() if k!='name'}):raise ValueError('foreign search name')
    n=integer(proof['size'],1,SEARCH_BLOCK_CAP,'search block size');es=normalized(n,proof['edges'])
    limit=integer(proof['limit'],1,P.MAX_NODES,'search proof limit')
    integer(proof['restarts'],1,256,'search proof restarts')
    if type(proof['seed']) is not int or list(es)!=proof['edges']:raise ValueError('bad search proof options')
    bound=verify_conflicts(n,es,proof['cover'])
    s=CoveredMaximumSession(n,es,bound,proof['restarts'],proof['seed']);z=s.advance(limit)
    if canonical(z)!=canonical(proof['result']) or not z['proved_relaxation'] or z['upper']!=z['relaxation_lower'] or any(e&z['best_mask']==e for e in es):raise ValueError('exact subproblem search did not replay')
    return z['upper']

def _search_covers(n,definitions,lookup,binding,proofs):
    """Propose only covers for which every block matches a supplied proof.
    An unmatched local restriction never inherits the claimed optimum.
    """
    if not 1<=len(definitions)<=COVER_CAP:raise ValueError('cover count cap')
    if not 1<=len(proofs)<=COVER_CAP:raise ValueError('search proof count cap')
    index={(p['size'],tuple(p['edges'])):p['name'] for p in proofs};lookup_cache={}
    out=[];used=set()
    for den,rows in definitions:
        coverage(n,den,rows,SEARCH_BLOCK_CAP);blocks=[]
        for vs,w in rows:
            if vs not in lookup_cache:lookup_cache[vs]=lookup(vs)
            name=index.get((len(vs),lookup_cache[vs]))
            if name is None:break
            blocks.append(dict(vertices=list(vs),weight=w,proof=name))
        else:
            out.append(dict(denominator=den,blocks=blocks));used.update(b['proof'] for b in blocks)
    if not out:raise ValueError('no matching complete search cover')
    return dict(kind='named_search_cover_v1',n=n,binding=binding,covers=out,proofs={p['name']:p for p in proofs if p['name'] in used})

def _verify_search_cover(n,cert,lookup,binding):
    if type(cert) is not dict or set(cert)!= {'kind','n','binding','covers','proofs'} or type(cert['n']) is not int or cert['n']!=n or cert['kind']!='named_search_cover_v1' or cert['binding']!=binding:
        raise ValueError('foreign search cover context')
    if type(cert['proofs']) is not dict or not 1<=len(cert['proofs'])<=COVER_CAP or type(cert['covers']) is not list or not 1<=len(cert['covers'])<=COVER_CAP:raise ValueError('invalid search covers')
    bounds={}
    for name,p in cert['proofs'].items():
        if name!=p['name']:raise ValueError('foreign proof key')
        bounds[name]=verify_search_proof(p)
    relations=[];used=set();cache={}
    for c in cert['covers']:
        if set(c)!= {'denominator','blocks'} or type(c['blocks']) is not list:raise ValueError('invalid search cover schema')
        den=c['denominator'];rows=[]
        for b in c['blocks']:
            if set(b)!= {'vertices','weight','proof'} or type(b['vertices']) is not list or b['proof'] not in bounds:raise ValueError('bad search block')
            rows.append((tuple(b['vertices']),b['weight']))
        env=coverage(n,den,tuple(rows),SEARCH_BLOCK_CAP);local=[]
        for (vs,w),b in zip(rows,c['blocks']):
            name=b['proof'];p=cert['proofs'][name];used.add(name)
            if vs not in cache:cache[vs]=lookup(vs)
            if p['size']!=len(vs) or tuple(p['edges'])!=cache[vs]:raise ValueError('search proof does not match restriction')
            local.append((w,sum(1<<v for v in vs),bounds[name]))
        relations.append((den,tuple(local),env))
    if used!=set(bounds):raise ValueError('unused search evidence')
    return SearchBound(n,relations,binding)

class SearchBound:
    """Replay-verified larger-block root bounds, inherited by every residual
    subset through monotonicity. No exponential residual table at this size.
    """
    def __init__(self,n,relations,binding):
        self.n=n;self.binding=deepcopy(binding);self.calls=0;self.covers=[];self.evidence=[]
        for den,rows,env in relations:
            self.covers.append((den,rows));facts=tuple((w,b) for w,_,b in rows);u=sum(w*b for w,b in facts)//den
            sumenv={'_bounds':facts,'_denominator':den}
            if T.fast(sum_query())(sumenv)!=u:raise ValueError('search cover sum mismatch')
            self.evidence.append(dict(coverage_env=env,sum_env=sumenv,root_upper=u))
        self.root_upper=min(e['root_upper'] for e in self.evidence)
    def upper(self,mask):
        if type(mask) is not int or not 0<=mask<1<<self.n:raise ValueError('bad residual mask')
        self.calls+=1
        return min(sum(w*min(b,(mask&m).bit_count()) for w,m,b in rows)//den for den,rows in self.covers)

class CombinedBound:
    def __init__(self,*bounds):
        if not bounds or any(type(b) not in (Bound,SearchBound) for b in bounds):raise ValueError('checked bounds required')
        self.n=bounds[0].n;self.binding=deepcopy(bounds[0].binding)
        if any(b.n!=self.n or b.binding!=self.binding for b in bounds):raise ValueError('foreign bound combination')
        self.bounds=bounds;self.root_upper=min(b.root_upper for b in bounds);self.evidence=[e for b in bounds for e in b.evidence];self.calls=0
    def upper(self,mask):
        self.calls+=1;return min(b.upper(mask) for b in self.bounds)

def conflict_search_certificate(n,edges,definitions,proofs):
    es=normalized(n,edges);b={'kind':'conflicts','digest':digest([n,list(es)])}
    return _search_covers(n,definitions,lambda vs:induced(vs,es),b,proofs)
def verify_conflict_search(n,edges,cert):
    es=normalized(n,edges);b={'kind':'conflicts','digest':digest([n,list(es)])}
    return _verify_search_cover(n,cert,lambda vs:induced(vs,es),b)
def source_search_certificate(t,p,definitions,proofs):
    g=source_ground(t,p);b={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)}
    return _search_covers(len(g),definitions,lambda vs:source_lookup(t,p,g,vs,SEARCH_LOCAL_ASSIGNMENT_CAP),b,proofs)
def verify_source_search(t,p,cert):
    g=source_ground(t,p);b={'kind':'source_restrictions','descriptor':P.descriptor(t,p),'ground':R.encode(g)}
    return _verify_search_cover(len(g),cert,lambda vs:source_lookup(t,p,g,vs,SEARCH_LOCAL_ASSIGNMENT_CAP),b)

class TaskBounds:
    """Opt-in adapter for the existing optimize task, registered against a
    positive V157 singleton transport proof ID. No new task kind.
    """
    def __init__(self,runtime):
        self.runtime=runtime;self.pop=runtime.pop;self.registry={}
        self.original=self.pop.handlers['optimize'];self.pop.handlers['optimize']=self.optimize
    def register(self,proof_id,table_cert,search_cert=None):
        _,cert,_,_=self.runtime.checked(proof_id)
        base=O.VerifiedMaximumSession(cert,self.runtime.limits['restarts'],self.runtime.limits['seed'])
        if base.session is None:raise ValueError('empty conflict: existing infeasibility route')
        n,edges=base.session.n,base.session.edges
        bound=verify_conflicts(n,edges,table_cert)
        if search_cert is not None:bound=CombinedBound(bound,verify_conflict_search(n,edges,search_cert))
        evidence=term_evidence(self.runtime,bound)
        name='bound_'+digest([proof_id,table_cert,search_cert])
        self.registry[name]=(proof_id,Q.result_digest(cert),bound)
        return name,evidence
    def optimize(self,d,ins,continuation,spent):
        opt=dict(d[Q.OPTIONS]);name=opt.get('bounds')
        if name is None:return self.original(d,ins,continuation,spent)
        try:
            proof_id,seal,bound=self.registry[name]
            if d[Q.DEPS]!=(proof_id,) or len(ins)!=1:raise ValueError('foreign bound dependency')
            _,cert,_,_=self.runtime.checked(proof_id)
            if ins[0].public!=self.pop.records[proof_id].public or Q.result_digest(cert)!=seal or not R.same(R.decode(cert['source']),Q.decode_goal(d)) or cert['parameters']!=dict(d[Q.ENV]):
                raise ValueError('foreign bound certificate')
            limit=integer(opt['limit'],1,P.MAX_NODES,'node allowance');quantum=integer(opt['quantum'],1,limit,'quantum')
            if continuation is None:
                s=O.VerifiedMaximumSession(cert,self.runtime.limits['restarts'],self.runtime.limits['seed'])
                initial=s.session
                if initial is None:raise ValueError('empty conflict')
                # Reuse exactly the existing verified greedy incumbent and
                # root, not another greedy run. The frontier is unopened.
                b=deepcopy(bound);b.calls=0
                if b.binding!={'kind':'conflicts','digest':digest([initial.n,list(normalized(initial.n,initial.edges))])} or initial.nodes or initial.pops:
                    raise ValueError('foreign or noninitial frontier')
                q=object.__new__(CoveredMaximumSession);q.__dict__=initial.__dict__.copy()
                q.bound=b;q.heap=[];q.seen=set(initial.seen);q.serial=0;q._offer((1<<q.n)-1,q.edges);s.session=q
            else:s=continuation
        except (ValueError,KeyError,TypeError) as e:
            return Q.Step('failed',0,result={'error':str(e)},public=('unsupported',))
        cap=min(limit,spent+quantum);res=s.advance(cap);used=s.session.nodes-spent
        done=res['status']!='bounded_unresolved' or spent+used>=limit or s.session.stop=='exhausted'
        public=('optimize',res['status'],res['lower'],res['upper'])
        result=dict(certificate=cert,solve=res,cap=cap,bound_name=name,bound_calls=s.session.bound.calls) if done else None
        return Q.Step('done' if done else 'pending',used,s,result,public)
