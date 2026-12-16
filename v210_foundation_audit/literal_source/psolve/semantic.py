"""V206 exact local semantics. No solver/rule selection or recursive proof search.
Finite carriers are explicit, scalar evaluation never descends under a binder.
The two-phase expansion returns immediate tasks, not answers to those tasks.
"""
import itertools, math, operator
from fractions import Fraction as F
from . import base_objects as O, base_engine as B, residual_unified as U
from .finite_map import FrozenMap
Invalid=B.Invalid
BINDERS=('count','total','minimum','maximum','exists','forall','setof','image')

def task(a,t,e):return B.req(a,'semantic',t,e)
def root(a,t):
    x,e=O.need(t,'task/evaluate',2)
    return task(a,x,e)

def expand_domain(o,vs,m):
    def cost(n):
        if type(n)is not int or n<0:raise Invalid('invalid carrier size')
        m.pay('semantic_carrier',n)
    if o=='dom_integers':
        l,h=vs
        if type(l)is not int or type(h)is not int:raise U.Unsupported('nonfinite integer domain')
        cost(max(0,h-l+1));return tuple(range(l,h+1))
    if o=='dom_tuples':
        cost(math.prod(len(x) for x in vs));return tuple(itertools.product(*vs))
    if o=='dom_cells':
        r,c=vs;cost(max(0,r)*max(0,c));return tuple(itertools.product(range(1,r+1),range(1,c+1)))
    if o=='dom_sequences':
        d,n=vs
        if type(n)is not int or n<0:raise Invalid('sequence length')
        cost(len(d)**n);return tuple(itertools.product(d,repeat=n))
    if o=='dom_permutations':
        d,=vs;cost(math.factorial(len(d)));return tuple(itertools.permutations(d))
    if o=='dom_subsets':
        d,n=vs;d=tuple(dict.fromkeys(d));rs=range(len(d)+1) if n is None else (n,)
        cost(sum(math.comb(len(d),k) for k in rs if 0<=k<=len(d)))
        return tuple(frozenset(x) for k in rs if 0<=k<=len(d) for x in itertools.combinations(d,k))
    if o in ('dom_functions','dom_colourings'):
        keys=tuple(vs[0]);vals=tuple(vs[1]) if o=='dom_functions' else range(vs[1])
        cost(len(vals)**len(keys))
        return tuple(FrozenMap(zip(keys,v)) for v in itertools.product(vals,repeat=len(keys)))
    raise U.Unsupported('unsupported finite carrier '+o)

def exact_op(o,v,m):
    if o.startswith('dom_'):return expand_domain(o,v,m)
    if o=='tuple':return tuple(v)
    if o=='singleton':return frozenset(v)
    if o=='card':return len(v[0])
    if o=='member':return v[0] in v[1]
    if o=='index':return v[0][v[1]]
    if o=='if':return v[1] if v[0] else v[2]
    if o=='and':return bool(v[0]) and bool(v[1])
    if o=='or':return bool(v[0]) or bool(v[1])
    if o=='div':return F(v[0])/F(v[1])
    if o=='pow':
        if type(v[1]) is not int or abs(v[1])>4096:raise U.Unsupported('noninteger or large scalar power')
        m.pay('semantic_power',1+abs(v[1]))
        if v[1]<0:return F(v[0])**v[1]
        return v[0]**v[1]
    ops={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'mod':operator.mod,'floordiv':operator.floordiv,
         'eq':operator.eq,'ne':operator.ne,'lt':operator.lt,'le':operator.le,'neg':operator.neg,'abs':abs,'not':operator.not_}
    if o not in ops:raise U.Unsupported('unknown scalar operation '+o)
    return ops[o](*v)

def scalar(a,x,e,m):
    m.pay('semantic_scalar')
    if x.kind!='apply' or not x.op.startswith('term/'):raise Invalid('not a term')
    o=x.op[5:];z=x.args
    if o=='const':return a.value(z[0])
    if o in ('var','param'):return e[z[0].atom]
    if o in BINDERS:raise U.Unsupported('binder requires child proofs')
    if o=='if':return scalar(a,z[1] if scalar(a,z[0],e,m) else z[2],e,m)
    if o=='and':return bool(scalar(a,z[0],e,m)) and bool(scalar(a,z[1],e,m))
    if o=='or':return bool(scalar(a,z[0],e,m)) or bool(scalar(a,z[1],e,m))
    return exact_op(o,[scalar(a,c,e,m) for c in z],m)

def has_binder(t):
    return t.op is not None and (t.op[5:] in BINDERS or any(has_binder(c) for c in t.args))

def prepare(a,t):
    x,e=O.need(t,'task/semantic',2);o=x.op[5:];z=x.args
    if not has_binder(x):raise U.Unsupported('local scalar')
    if o in BINDERS:return a.seq(task(a,z[1],e))
    if o in ('if','and','or'):return a.seq(task(a,z[0],e))
    return a.seq(*(task(a,c,e) for c in z))

def complete(a,t,first,m):
    x,e=O.need(t,'task/semantic',2);o=x.op[5:];z=x.args
    v=[a.value(y) for y in first.args]
    if o in BINDERS:
        name=O.need(z[0],'term/var',1)[0].atom;dom=v[0]
        if type(dom) not in (tuple,frozenset,str):raise Invalid('not finite carrier')
        m.pay('semantic_rows',len(dom))
        # Explicit binder semantics. No row value evaluated here.
        if o in ('total','minimum','maximum'):
            row=a.call('term/if',z[3],z[2],a.call('term/const',a.atom(None)))
        else:row=z[2]
        env=a.value(e)
        return a.seq(*(task(a,row,a.datum({**env,name:i})) for i in dom))
    if o=='if':return a.seq(task(a,z[1] if v[0] else z[2],e))
    if o=='and':return a.seq(task(a,z[1],e)) if v[0] else a.seq()
    if o=='or':return a.seq() if v[0] else a.seq(task(a,z[1],e))
    return a.seq()

def finish(a,t,first,second,m):
    x,e=O.need(t,'task/semantic',2);o=x.op[5:]
    v=[a.value(y) for y in first.args];w=[a.value(y) for y in second.args]
    m.pay('semantic_fold',1+len(v)+len(w))
    if o=='count':return sum(bool(i) for i in w)
    if o=='exists':return any(w)
    if o=='forall':return all(w)
    if o=='total':return sum(i for i in w if i is not None)
    if o in ('minimum','maximum'):
        valid=[i for i in w if i is not None]
        if not valid:raise U.Unsupported('empty optimum')
        return (min if o=='minimum' else max)(valid)
    if o=='setof':return frozenset(i for i,j in zip(v[0],w) if j)
    if o=='image':return frozenset(w)
    if o=='if':return w[0]
    if o=='and':return bool(v[0]) and bool(w[0])
    if o=='or':return bool(v[0]) or bool(w[0])
    return exact_op(o,v,m)
