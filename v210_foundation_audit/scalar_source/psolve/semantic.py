"""V206 exact local semantics. No solver/rule selection or recursive proof search.
Finite carriers are explicit, scalar evaluation never descends under a binder.
The two-phase expansion returns immediate tasks, not answers to those tasks.
"""
import operator
from fractions import Fraction as F
from . import base_objects as O, base_engine as B, residual_unified as U
Invalid=B.Invalid
BINDERS=('count','total','minimum','maximum','exists','forall','setof','image')

def task(a,t,e):return B.req(a,'semantic',t,e)
def root(a,t):
    x,e=O.need(t,'task/evaluate',2)
    return task(a,x,e)

def exact_op(o,v,m):
    if o.startswith('dom_'):raise U.Unsupported('carrier semantics disabled in scalar arm')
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

