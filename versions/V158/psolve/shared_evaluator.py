"""V153 opt-in exact finite evaluation regions, using existing T codegen.

A region's key is its exact portable syntax plus all lexical free variable
and parameter values. No equivalence, new mathematical opcode, or mutable
task-result claim. Unsupported syntax/inputs use ordinary fresh T.fast.
"""
from collections import Counter
from fractions import Fraction
import time
from . import terms as T, spaces as SP, task_population as Q, reasoning as R, compositional_objects as C, structural_identity as I

DOMAINS=frozenset('dom_'+x for x in ('integers','cells','subsets','sequences','tuples','permutations','functions','colourings'))
PURE=frozenset(T.ARITH)|frozenset(T.BINDERS)|DOMAINS|frozenset(('const','param','var','and','or','not','neg','abs','index','tuple','member','card','singleton','if','named','byscore'))

class ObservedValues(C.Objects):
    """V152 structural objects with observational set enumeration order.

    Python's pick/short-circuit/set-construction behavior can observe
    enumeration order even for mathematically equal sets. Use the ordered
    observed child sequence for evaluation keys; do not export these as
    portable identities. Actual values are never substituted in evaluation.
    """
    def _intern(self,value):
        if type(value) is not frozenset:return super()._intern(value)
        self.counts['visits']+=1
        known=self._canonical.get(id(value))
        if known is not None and self.resolve(known) is value:self.counts['object_hits']+=1;return known
        a=self._aliases.get(id(value))
        if a is not None and a[0] is value:self.counts['object_hits']+=1;return a[1]
        children=tuple(self._intern(x) for x in value)
        ref=self._add(('observed_set',tuple(x.slot for x in children)),value,children)
        self._remember(value,ref);return ref
    def identity(self,ref):raise ValueError('observational tokens are not portable identities')
    def encoding(self,ref):raise ValueError('observational tokens are not portable encodings')

def inputs(t):
    return tuple(sorted(T.free_vars(t))),tuple(sorted({x.args[0] for x in T.walk(t) if x.op=='param'}))

def immutable(value):
    if value is None or type(value) in (bool,int,str,Fraction):return True
    if type(value) in (tuple,frozenset):return all(immutable(x) for x in value)
    return False

def contains_set(value):
    return type(value) is frozenset or type(value) is tuple and any(contains_set(x) for x in value)

def observed_equal(a,b):
    if type(a) is not type(b):return False
    if type(a) in (tuple,frozenset):
        return len(a)==len(b) and all(observed_equal(x,y) for x,y in zip(a,b))
    return a==b

def pure(t):
    if not isinstance(t,T.Node):return False
    for x in T.walk(t):
        if x.op not in PURE:return False
        if x.op=='const' and not immutable(x.args[0]):return False
        if x.op=='dom_integers' and not T._finite_static(x):return False
    return T._finite_static(t)

class _Gen(T._Gen):
    """Use T._Gen expressions and evaluation order, replacing only its
    memo boundary. The helper root is always inlined into its own plan."""
    def __init__(self,engine,root,regions):
        super().__init__(skip=root);self.engine=engine;self.root=root;self.regions=regions
    def expr(self,t,bound):
        if t is not self.root and (t.op in T.CACHED or id(t) in self.regions):
            helper=self.engine.helper(t,self.regions)
            if helper is not None:
                fn,fv,ps=helper;self.cached.append(fn)
                args=[self.name('v',v) for v in fv]+[self.name('p',p) for p in ps]
                return f'_C[{len(self.cached)-1}]('+', '.join(args)+')'
        # Do not accidentally use T's broader untyped cache at this
        # boundary, including when structural capacity prevents a helper.
        previous=self.skip
        if t.op in T.CACHED:self.skip=t
        try:return super().expr(t,bound)
        finally:self.skip=previous

class Evaluator:
    def __init__(self,mode='shared',syntax_cap=32768,value_cap=65536,memo_cap=32768,plan_cap=2048,min_nodes=5):
        if mode not in ('shared','plan','root','recompute','all','coarse','coarse_plan'):raise ValueError('unknown evaluation mode')
        if any(type(v) is not int or v<0 for v in (syntax_cap,value_cap,memo_cap,plan_cap,min_nodes)):raise ValueError('invalid evaluation limits')
        self.mode=mode;self.memo_cap=memo_cap;self.plan_cap=plan_cap;self.min_nodes=min_nodes
        self.syntax=C.Objects(syntax_cap,syntax_cap,0)
        self.values=ObservedValues(value_cap,value_cap,0)
        self.plans={};self.helpers={};self.memo={};self.local={};self.counts=Counter();self.regions=Counter()
        self.cpu_ns=0;self.compile_cpu_ns=0

    def _ref(self,arena,value):
        try:return arena._intern(value)
        except (I.ArenaFull,TypeError):return None

    def _region_ids(self,t):
        out=set()
        for u in T.walk(t):
            if self.mode in ('coarse','coarse_plan'):
                if u.op in T.BINDERS:out.add(id(u))
                continue
            if self.mode=='all':
                if u.op not in ('const','param','var') and sum(1 for _ in T.walk(u))>=self.min_nodes:out.add(id(u))
            if u.op in T.BINDERS or u.op=='byscore':
                for body in u.args[2:]:
                    if isinstance(body,T.Node) and sum(1 for _ in T.walk(body))>=self.min_nodes:out.add(id(body))
        return out

    def _compile(self,t,fv,ps,regions):
        g=_Gen(self,t,regions);body=g.expr(t,frozenset(fv))
        names=[f'v_{v}' for v in fv]+[f'p_{p}' for p in ps]
        src='def _f('+', '.join(names)+'):\n    return '+body+'\n'
        from .unbsearch import unbounded as _UNB
        ns=dict(_K=g.consts,_C=g.cached,_div=T._div,_best=T._best,_dom=T._dom,frozenset=frozenset,Fraction=Fraction,_B=g.bounders,_UNB=_UNB)
        exec(compile(src,'<shared-term>','exec'),ns)
        return ns['_f']

    def helper(self,t,regions):
        ref=self._ref(self.syntax,Q.term_data(t))
        if ref is None:return None
        if ref in self.helpers:self.counts['helper_plan_hits']+=1;return self.helpers[ref]
        if len(self.helpers)>=self.plan_cap:return None
        fv,ps=inputs(t);fn=self._compile(t,fv,ps,regions)
        def call(*args):return self._call(ref,fn,args,t.op,False)
        result=(call,fv,ps);self.helpers[ref]=result;self.counts['helper_plans']+=1
        return result

    def _call(self,ref,fn,args,op,root):
        self.counts['requests']+=1
        refs=tuple(self._ref(self.values,x) for x in args)
        if any(x is None for x in refs):
            self.counts['unkeyed']+=1;self.counts['computations']+=1;self.regions[(op,'computations')]+=1
            return fn(*args)
        key=(ref,refs)
        cross=self.mode in ('shared','all','coarse') or root and self.mode=='root'
        if cross and key in self.memo:
            self.counts['cross_hits']+=1;self.regions[(op,'cross_hits')]+=1;return self.memo[key]
        if self.mode!='recompute' and key in self.local:
            self.counts['local_hits']+=1;self.regions[(op,'local_hits')]+=1;return self.local[key]
        self.counts['computations']+=1;self.regions[(op,'computations')]+=1
        val=fn(*args)
        # Only exact immutable portable results cross invocation boundaries.
        vr=self._ref(self.values,val)
        if vr is not None:
            if cross and len(self.memo)<self.memo_cap:self.memo[key]=val
            elif self.mode!='recompute' and len(self.local)<self.memo_cap:self.local[key]=val
            else:self.counts['unretained']+=1
        # Generated finite domain/order objects are private to a single
        # pure evaluation; do not persist mutable Space/list objects.
        elif not root and (op in DOMAINS or op=='byscore') and ((isinstance(val,SP.Space) and val.finite) or type(val) is list) and len(self.local)<self.memo_cap:
            self.local[key]=val
        else:self.counts['unretained']+=1
        return val

    def evaluate_wire(self,wire,env):
        start=time.process_time_ns();self.counts['evaluations']+=1;self.local={}
        try:
            ref=self._ref(self.syntax,wire)
            p=None if ref is None else self.plans.get(ref)
            if p is None:
                t=R.decode(wire)
                if ref is None or not pure(t) or len(self.plans)>=self.plan_cap:
                    self.counts['fallback']+=1;return T.fast(t)(env)
                fv,ps=inputs(t)
                if any(self._ref(self.values,env[x]) is None for x in fv+ps):
                    self.counts['fallback']+=1;return T.fast(t)(env)
                ts=time.process_time_ns();fn=self._compile(t,fv,ps,self._region_ids(t));self.compile_cpu_ns+=time.process_time_ns()-ts
                p=(fn,fv,ps,t.op);self.plans[ref]=p;self.counts['root_plans']+=1
            else:self.counts['root_plan_hits']+=1
            fn,fv,ps,op=p;args=tuple(env[x] for x in fv+ps)
            if any(self._ref(self.values,x) is None for x in args):
                self.counts['fallback']+=1;return T.fast(R.decode(wire))(env)
            return self._call(ref,fn,args,op,True)
        finally:self.local={};self.cpu_ns+=time.process_time_ns()-start

    def evaluate(self,t,env):
        start=time.process_time_ns()
        # A raw Node is not the decoded portable task descriptor. Encoding
        # a set literal can reorder it, observable by a tied min/max or
        # short-circuit. Never silently change the old raw-T semantics.
        supported=pure(t)
        if supported:
            for x in T.walk(t):
                if x.op=='const' and contains_set(x.args[0]):
                    v=x.args[0]
                    if not observed_equal(v,R.decode(R.encode(v))):
                        supported=False;break
        if not supported:
            self.counts['evaluations']+=1;self.counts['fallback']+=1
            try:return T.fast(t)(env)
            finally:self.cpu_ns+=time.process_time_ns()-start
        wire=Q.term_data(t)
        self.cpu_ns+=time.process_time_ns()-start
        return self.evaluate_wire(wire,env)

    def report(self):
        return dict(mode=self.mode,counts=dict(self.counts),regions=[(o,k,n) for (o,k),n in sorted(self.regions.items())],
            retained=len(self.memo),memo_cap=self.memo_cap,plans=len(self.plans),helper_plans=len(self.helpers),plan_cap=self.plan_cap,
            syntax=self.syntax.report(),values=self.values.report(),cpu_ns=self.cpu_ns,compile_cpu_ns=self.compile_cpu_ns)
