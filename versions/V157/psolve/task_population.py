"""V146 opt-in symbolic task objects. No new T term or proof rule.

Descriptors are portable values; execution state is owned by the bounded
runtime. IDs assert exact structural request identity, not semantic equality.
A queue is a query over a relation; it is not the authoritative state.
"""
from dataclasses import dataclass
from hashlib import sha256
import time,json
from . import terms as T, reasoning as R, compose_agenda as A

# Symbolic snapshot row schema. Descriptor is itself a nested portable tuple.
ID,DESC,STATUS,SPENT,LAST,ORDER,PUBLIC=range(7)
KIND,GOAL,ENV,OPTIONS,DEPS,LOCKS,DEPTH=range(7)

def freeze(x):
    if isinstance(x,list):return tuple(freeze(v) for v in x)
    if type(x) is tuple:return tuple(freeze(v) for v in x)
    return x

def term_data(t):
    return freeze(R.encode(t))

def digest(x):
    return sha256(A.canonical(R.encode(x)).encode()).hexdigest()

def result_digest(x):
    return sha256(A.canonical(x).encode()).hexdigest()

def descriptor(kind,goal=None,env=(),options=(),deps=(),locks=(),depth=0):
    """A closed, finite, portable *value*, not Python executable code."""
    return (kind,term_data(goal),tuple(sorted(dict(env).items())),tuple(sorted(dict(options).items())),
            tuple(deps),frozenset(locks),depth)

def decode_goal(d):
    return R.decode(d[GOAL])

def ready_query(scope=None):
    x,y,k=map(T.var,('_task','_dependency','_key'))
    pop=T.param('_population')
    allowed=T.wrap(True) if scope is None else T.member(x[ID],T.wrap(frozenset(scope)))
    ready=(x[STATUS]=='pending')&allowed&T.forall(k,x[DESC][DEPS],T.exists(y,pop,(y[ID]==k)&(y[STATUS]=='done')))
    return T.setof(x,pop,ready)

def choice_query(scope=None):
    x=T.var('_ready');d=ready_query(scope)
    return T.minimum(x,d,T.wrap((x[LAST],x[ORDER],x[ID])))

def choose(rows,scope=None):
    env={'_population':rows};q=choice_query(scope);v=T.fast(q)(env)
    w=T.var('_chosen')
    witness=T.exists(w,ready_query(scope),T.wrap((w[LAST],w[ORDER],w[ID]))==T.wrap(v))
    # Independently check the chosen identifier occurs in the eligible set.
    if (v is not None)!=bool(T.fast(witness)(env)):raise ValueError('selection witness mismatch')
    return None if v is None else v[2]

def direct_ready(rows,scope=None):
    done={r[ID] for r in rows if r[STATUS]=='done'}
    return tuple(r for r in rows if r[STATUS]=='pending' and (scope is None or r[ID] in scope)
                 and all(k in done for k in r[DESC][DEPS]))

def batch_problem(rows):
    """Reify an admitted maximum-subset problem from *actual* ready tasks.
    No conflict supports supplied: ordinary membership in exclusive claims
    defines the source predicate. The inner ambient domain is static.
    """
    g=frozenset((r[ID],r[DESC][LOCKS]) for r in rows)
    resources=frozenset(k for _,ls in g for k in ls)
    s,a,b,k=map(T.var,('_batch','_left','_right','_resource'))
    clash=(a[0]!=b[0])&T.exists(k,T.wrap(resources),T.member(k,a[1])&T.member(k,b[1]))
    return T.maximum(s,T.subsets(T.wrap(g)),T.card(s),T.forall(a,s,T.forall(b,s,~clash)))

@dataclass
class Record:
    spec:tuple
    order:int
    status:str='pending'
    spent:int=0
    last:int=-1
    public:object=None
    result:object=None
    continuation:object=None

@dataclass(frozen=True)
class Input:
    result:object
    public:object

@dataclass
class Step:
    status:str
    work:int
    continuation:object=None
    result:object=None
    public:object=None
    emit:tuple=()

class Population:
    """Only the capability interface is trusted to execute; no generic
    scheduler branch for mathematical task kinds. Dependencies are exact
    immutable successful results. No cycles: an input must already exist.
    A descriptor's cap is part of its options/identity. Dispatcher can
    pause and resume between paid step boundaries.
    """
    def __init__(self,handlers,max_objects=64,max_depth=2,max_steps=512):
        self.handlers=dict(handlers);self.max_objects=max_objects;self.max_depth=max_depth;self.max_steps=max_steps
        self.records={};self.events=[];self.tick=0;self.duplicates=0;self.work={};self.cpu={}
    def identity(self,d):
        return digest(d)
    def prepare_descriptor(self,d):
        return d
    def same_descriptor(self,a,b):
        return a==b
    def project(self,ids):
        rows={r[ID]:r for r in self.snapshot()}
        return tuple(rows[i] for i in ids)
    def _validate(self,d,available):
        if type(d) is not tuple or len(d)!=7 or d[KIND] not in self.handlers:raise ValueError('bad task descriptor/capability')
        if type(d[DEPTH]) is not int or not 0<=d[DEPTH]<=self.max_depth:raise ValueError('depth cap')
        if type(d[DEPS]) is not tuple or any(type(k) is not str or k not in available for k in d[DEPS]):raise ValueError('missing dependency')
        if type(d[LOCKS]) is not frozenset or any(type(k) not in (int,str) for k in d[LOCKS]):raise ValueError('invalid claims')
        for i in (ENV,OPTIONS):
            if type(d[i]) is not tuple or any(type(x) is not tuple or len(x)!=2 or type(x[0]) is not str for x in d[i]) or tuple(sorted(dict(d[i]).items()))!=d[i]:raise ValueError('noncanonical bindings')
        goal=decode_goal(d)
        if goal is not None:
            if not isinstance(goal,T.Node) or T.free_vars(goal) or any(x.op=='opaque' for x in T.walk(goal)):raise ValueError('not a closed portable term')
            params=set(dict(d[ENV]));inputs=dict(d[OPTIONS]).get('input_names',())
            if type(inputs) is not tuple or any(type(k) is not str for k in inputs) or len(set(inputs))!=len(inputs) or params.intersection(inputs):raise ValueError('invalid input bindings')
            if inputs and len(inputs)!=len(d[DEPS]):raise ValueError('input count mismatch')
            if any(x.op=='param' and x.args[0] not in params.union(inputs) for x in T.walk(goal)):raise ValueError('missing parameter')
        return self.identity(d)
    def submit_many(self,ds,parent=None):
        # Atomic admission: validate the whole emission before mutation.
        available=set(self.records);new={};ids=[]
        for d in ds:
            d=self.prepare_descriptor(d)
            i=self._validate(d,available)
            if parent is not None and d[DEPTH]<=self.records[parent].spec[DEPTH]:raise ValueError('emission depth must increase')
            if i in self.records and not self.same_descriptor(self.records[i].spec,d) or i in new and not self.same_descriptor(new[i],d):raise ValueError('identity collision')
            if i not in available:new[i]=d;available.add(i)
            ids.append(i)
        if len(available)>self.max_objects:raise ValueError('population cap')
        for i,d in new.items():self.records[i]=Record(d,len(self.records))
        self.duplicates+=len(ids)-len(new)
        return tuple(ids)
    def submit(self,d):
        return self.submit_many((d,))[0]
    def snapshot(self):
        return tuple((i,r.spec,r.status,r.spent,r.last,r.order,r.public) for i,r in self.records.items())
    def ready(self,scope=None):
        rows=self.snapshot();q=ready_query(scope);r=T.fast(q)({'_population':rows})
        if r!=frozenset(direct_ready(rows,scope)):raise ValueError('ready relation mismatch')
        return tuple(sorted(r,key=lambda row:row[ORDER]))
    def step(self,i):
        if self.tick>=self.max_steps:raise ValueError('transition cap')
        r=self.records[i]
        if not any(x[ID]==i for x in self.ready((i,))):raise ValueError('not ready')
        ins=tuple(Input(self.records[k].result,self.records[k].public) for k in r.spec[DEPS])
        t=time.process_time_ns()
        ans=self.handlers[r.spec[KIND]](r.spec,ins,r.continuation,r.spent)
        elapsed=time.process_time_ns()-t
        if ans.status not in ('pending','done','failed') or type(ans.work) is not int or ans.work<0:raise ValueError('invalid capability result')
        if ans.status=='pending' and ans.work==0:raise ValueError('nonprogressing capability')
        if ans.status!='done' and ans.emit:raise ValueError('only completed task can emit')
        # Result/evidence is a canonical record; public projection portable.
        if ans.result is not None:A.canonical(ans.result)
        R.encode(ans.public)
        admitted=()
        if ans.emit:
            try:admitted=self.submit_many(ans.emit,parent=i)
            except (ValueError,TypeError,KeyError) as exc:
                ans=Step('failed',ans.work,result={'error':str(exc)},public=('failed',str(exc)))
        r.status=ans.status;r.spent+=ans.work;r.last=self.tick;r.continuation=ans.continuation;r.result=ans.result;r.public=ans.public
        k=r.spec[KIND];self.work[k]=self.work.get(k,0)+ans.work;self.cpu[k]=self.cpu.get(k,0)+elapsed
        self.events.append(dict(tick=self.tick,id=i,kind=k,status=r.status,work=ans.work,spent=r.spent,
                                public=R.encode(r.public),emitted=list(admitted),result_digest=result_digest(r.result)))
        self.tick+=1
    def advance(self,ceiling,scope=None,symbolic=True):
        if type(ceiling) is not int or not self.tick<=ceiling<=self.max_steps:raise ValueError('invalid cumulative transition ceiling')
        while self.tick<ceiling:
            rows=self.snapshot();eligible=direct_ready(rows,scope)
            direct=min(eligible,key=lambda r:(r[LAST],r[ORDER],r[ID]))[ID] if eligible else None
            i=choose(rows,scope) if symbolic else direct
            if i!=direct:raise ValueError('symbolic selection differs from literal control')
            if i is None:return 'quiescent'
            self.step(i)
        return 'transition_cutoff'
    def apply_batch(self,rows,result_id):
        """Apply a *checked* batch result only to the same ready snapshot.
        Serial one-step dispatch, not concurrent execution."""
        current=self.ready(tuple(r[ID] for r in rows))
        if current!=tuple(rows):raise ValueError('stale ready snapshot')
        source=batch_problem(rows)
        # A certificate is necessary; rederive the exact result from its
        # source and witness. Bounds rely on verified session adapter.
        from . import compose_agenda as C
        record=self.records[result_id]
        if record.status!='done' or record.spec[KIND]!='optimize':raise ValueError('completed optimization task required')
        result=record.result
        cert=result['certificate'];C.verify(cert)
        if not R.same(R.decode(cert['source']),source) or cert['parameters']!={}:raise ValueError('foreign scheduling certificate')
        sol=result['solve'];w=R.decode(sol['witness'])
        if w is None or not T.fast(source.args[-1])({'_batch':w}):raise ValueError('invalid scheduling witness')
        g=T.fast(source.args[1].args[0])({})
        if not w<=frozenset(g) or sol['lower']!=len(w):raise ValueError('foreign witness')
        # Independently validate selection by membership and readiness.
        chosen={x[0] for x in w}
        claimed=set()
        for row in rows:
            if row[ID] in chosen:
                ls=row[DESC][LOCKS]
                if claimed.intersection(ls):raise ValueError('overlapping claims')
                claimed.update(ls)
        if len(chosen)>self.max_steps-self.tick:raise ValueError('transition cap')
        for row in rows:
            if row[ID] in chosen:self.step(row[ID])
        return tuple(r[ID] for r in rows if r[ID] in chosen)
