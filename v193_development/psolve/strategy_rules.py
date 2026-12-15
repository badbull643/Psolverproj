"""Elementary, guarded B transformations. No strategy sequences here.
Proof replay applies the same local semantic laws, not the search algorithm.
Every rule relates equal values on integer interval domains, including empties.
"""
import math
from fractions import Fraction as F
from . import base_engine as B,base_objects as O,base_ring as P,terms as T
Invalid=B.Invalid
def call(a,o,*xs):return a.call('term/'+o,*xs)
def lit(t):return O.need(t,'term/const',1)[0].atom
def integer(t):
    v=lit(t)
    if type(v) is not int:raise Invalid('integer required')
    return v
def interval(a,t,m):
    x,dom,body,g=O.need(t,'term/total',4);v,=O.need(x,'term/var',1)
    if v.kind!='atom' or type(v.atom) is not str:raise Invalid('binder')
    l,h=O.need(dom,'term/dom_integers',2)
    lo,hi=(P.numeric(P.polynomial(z,frozenset(),m)) for z in (l,h))
    if type(lo) is not int or type(hi) is not int:raise Invalid('closed integer bounds')
    return x,v.atom,lo,hi,body,g
def total(a,x,l,h,b,g):return call(a,'total',x,call(a,'dom_integers',P.const(a,l),P.const(a,h)),b,g)
def flatten(g,m):
    m.pay('guard_scan')
    if g.op=='term/and':
        x,y=O.need(g,'term/and',2);return flatten(x,m)+flatten(y,m)
    return [g]
def conj(a,gs):
    if not gs:return P.const(a,True)
    r=gs[0]
    for z in gs[1:]:r=call(a,'and',r,z)
    return r
def int_expr(t,v,m):
    """Conservative total-defined integer syntax; no reordering partial guards."""
    m.pay('guard_type');o=t.op
    if o=='term/const':integer(t);return
    if o=='term/var':
        x,=O.need(t,o,1)
        if x.atom!=v:raise Invalid('guard has another free variable')
        return
    if o=='term/neg':int_expr(O.need(t,o,1)[0],v,m);return
    if o in ('term/add','term/sub','term/mul'):
        for z in O.need(t,o,2):int_expr(z,v,m)
        return
    if o in ('term/mod','term/floordiv','term/pow'):
        x,y=O.need(t,o,2);int_expr(x,v,m);n=integer(y)
        if n<0 or (o!='term/pow' and not n):raise Invalid('partial integer operation')
        return
    raise Invalid('not total integer guard expression')
def bool_expr(t,v,m):
    m.pay('guard_type');o=t.op
    if o=='term/const':
        if type(lit(t)) is not bool:raise Invalid('nonboolean guard')
    elif o in ('term/eq','term/ne','term/lt','term/le'):
        for z in O.need(t,o,2):int_expr(z,v,m)
    elif o in ('term/and','term/or'):
        for z in O.need(t,o,2):bool_expr(z,v,m)
    elif o=='term/not':bool_expr(O.need(t,o,1)[0],v,m)
    else:raise Invalid('not total Boolean guard')
def substitute(a,t,v,q,m):
    """Same-variable affine substitution, respects lexical binder shadowing.
    The replacement has no other free variables, so no capture is introduced."""
    m.pay('strategy_substitute')
    if t.op=='term/var':return q if O.need(t,t.op,1)[0].atom==v else t
    if t.op in ('term/const','term/param'):return t
    if t.kind!='apply' or not t.op.startswith('term/'):raise Invalid('not term')
    if t.op[5:] in T.BINDERS:
        x,d,*body=t.args
        d=substitute(a,d,v,q,m)
        if O.need(x,'term/var',1)[0].atom==v:return a.call(t.op,x,d,*body)
        return a.call(t.op,x,d,*(substitute(a,y,v,q,m) for y in body))
    return a.call(t.op,*(substitute(a,z,v,q,m) for z in t.args))
def affine(a,t,v,m):
    d=P.polynomial(t,{v},m)
    if any(k not in ((),(v,)) for k in d):raise Invalid('not affine')
    aa,bb=d.get((v,),F(0)),d.get((),F(0))
    if aa.denominator!=1 or bb.denominator!=1:raise Invalid('noninteger affine coefficients')
    return int(aa),int(bb)
def ceildiv(n,d):return -((-n)//d)
def predicate(a,t,v,m):
    x,y=O.need(t,t.op,2)
    return affine(a,call(a,'sub',x,y),v,m)
def count(a,t,i,m):
    if i!=0:raise Invalid('count selector')
    x,d,g=O.need(t,'term/count',3);O.need(d,'term/dom_integers',2)
    return call(a,'total',x,d,P.const(a,1),g)
def quantifier(a,t,i,m):
    if i!=0 or t.op not in ('term/exists','term/forall'):raise Invalid('quantifier selector')
    x,d,g=O.need(t,t.op,3);O.need(d,'term/dom_integers',2)
    q=call(a,'count',x,d,g)
    if t.op=='term/exists':return call(a,'ne',q,P.const(a,0))
    return call(a,'eq',q,call(a,'count',x,d,P.const(a,True)))
def clip(a,t,i,m):
    x,v,l,h,b,g=interval(a,t,m);bool_expr(g,v,m);gs=flatten(g,m);q=gs.pop(i)
    if q.op not in ('term/le','term/lt','term/eq','term/ne'):raise Invalid('not affine comparison')
    aa,bb=predicate(a,q,v,m)
    if not aa:
        yes={'term/le':bb<=0,'term/lt':bb<0,'term/eq':bb==0,'term/ne':bb!=0}[q.op]
        return total(a,x,l,h,b,conj(a,gs)) if yes else P.const(a,0)
    if q.op in ('term/le','term/lt'):
        rhs=-bb-(q.op=='term/lt')
        if aa>0:h=min(h,rhs//aa)
        else:l=max(l,ceildiv(rhs,aa))
        return total(a,x,l,h,b,conj(a,gs))
    if (-bb)%aa:
        return P.const(a,0) if q.op=='term/eq' else total(a,x,l,h,b,conj(a,gs))
    k=(-bb)//aa
    if q.op=='term/eq':return total(a,x,max(l,k),min(h,k),b,conj(a,gs))
    # Disjoint partition, both children subject to remaining guard.
    c=conj(a,gs)
    return call(a,'add',total(a,x,l,min(h,k-1),b,c),total(a,x,max(l,k+1),h,b,c))
def residue(a,t,i,m):
    x,v,l,h,b,g=interval(a,t,m);bool_expr(g,v,m);gs=flatten(g,m);q=gs.pop(i)
    u,r=O.need(q,'term/eq',2)
    if r.op=='term/mod':u,r=r,u
    z,n=O.need(u,'term/mod',2);n=integer(n);r=integer(r)
    if n<=0:raise Invalid('positive modulus required')
    if not 0<=r<n:return P.const(a,0)
    aa,bb=affine(a,z,v,m)
    if not aa:return total(a,x,l,h,b,conj(a,gs)) if bb%n==r else P.const(a,0)
    d=math.gcd(aa,n)
    if (r-bb)%d:return P.const(a,0)
    step=n//d;m.pay('residue_bits',max(1,step.bit_length()))
    origin=((r-bb)//d*pow(aa//d,-1,step))%step
    q=call(a,'add',call(a,'mul',P.const(a,step),x),P.const(a,origin))
    return total(a,x,ceildiv(l-origin,step),(h-origin)//step,substitute(a,b,v,q,m),substitute(a,conj(a,gs),v,q,m))
def boolean(a,t,i,m):
    x,v,l,h,b,g=interval(a,t,m);bool_expr(g,v,m);gs=flatten(g,m);q=gs.pop(i)
    if q.op!='term/const' or type(lit(q)) is not bool:raise Invalid('nonliteral guard')
    if not lit(q):return P.const(a,0)
    if not gs:raise Invalid('already unconditional')
    return total(a,x,l,h,b,conj(a,gs))
def disjunction(a,t,i,m):
    x,v,l,h,b,g=interval(a,t,m);bool_expr(g,v,m);gs=flatten(g,m);q=gs.pop(i)
    u,w=O.need(q,'term/or',2)
    # Inclusion-exclusion is a value identity; guard totality established.
    # Only evaluates the body on points already included in original sum.
    p=total(a,x,l,h,b,conj(a,[*gs,u]));r=total(a,x,l,h,b,conj(a,[*gs,w]));s=total(a,x,l,h,b,conj(a,[*gs,u,w]))
    return call(a,'sub',call(a,'add',p,r),s)
# Only primitive semantic laws; execution order, placements, multiplicities,
# and composition are generated by the strategy search.
RULES={'count-indicator':count,'quantifier-cardinality':quantifier,'affine-restrict':clip,'affine-residue':residue,'boolean-identity':boolean,'union-inclusion-exclusion':disjunction}
RULE_INPUTS={name:('term/count',) if name=='count-indicator' else ('term/exists','term/forall') if name=='quantifier-cardinality' else ('term/total',) for name in RULES}
def nodes(t,m,path=()):
    m.pay('strategy_walk')
    yield path,t
    if t.kind=='apply' and t.op.startswith('term/') and t.op not in ('term/var','term/param','term/const'):
        for i,c in enumerate(t.args):
            # Binder declarations are not value expressions.
            if i==0 and t.op[5:] in T.BINDERS:continue
            yield from nodes(c,m,path+(i,))
def child(t,i):
    if t.kind!='apply' or not t.op.startswith('term/') or t.op in ('term/const','term/param','term/var') or type(i) is not int or not 0<=i<len(t.args) or i==0 and t.op[5:] in T.BINDERS:raise Invalid('invalid strategy context')
    return t.args[i]
def at(t,path,m):
    for i in path:
        m.pay('strategy_context');t=child(t,i)
    return t
def replace(a,t,path,f,m):
    m.pay('strategy_context')
    if not path:return f(t)
    i,*rest=path
    z=child(t,i);cs=list(t.args);cs[i]=replace(a,z,rest,f,m);return a.call(t.op,*cs)
def apply(a,t,rule,path,i,m):
    m.pay('strategy_rule')
    if rule not in RULES or type(path) is not tuple or type(i) is not int or i<0:raise Invalid('invalid strategy instruction')
    return replace(a,t,path,lambda z:RULES[rule](a,z,i,m),m)
def candidates(a,t,m):
    # Materialize only locally applicable elementary transitions. No named
    # problem patterns, preferred fixed chain, or manually encoded recipes.
    for path,node in nodes(t,m):
        if node.op=='term/count':choices=[('count-indicator',0)]
        elif node.op in ('term/exists','term/forall'):choices=[('quantifier-cardinality',0)]
        elif node.op=='term/total':
            try:gs=flatten(O.need(node,'term/total',4)[3],m)
            except B.REJECT:continue
            choices=[(name,i) for i in range(len(gs)) for name in RULES if name not in ('count-indicator','quantifier-cardinality')]
        else:continue
        for name,i in choices:
            try:
                m.pay('strategy_proposal')
                y=apply(a,t,name,path,i,m)
                if y is not t:yield name,path,i,y
            except B.REJECT:continue
