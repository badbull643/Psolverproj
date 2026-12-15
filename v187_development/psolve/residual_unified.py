"""Exact symbolic residual decision DAG for literal finite term queries.

Only term semantics and finite-domain product encodings are supplied. No
chosen features, domain-theorem families, maximum arity, width or layer.
Equal residual expression IDs with equal remaining domains imply identical
continuation semantics; merging is exact, not a finite-grid extrapolation.
Every construction, rewrite, slot visit and residual transition is metered.
"""
import collections,itertools,math,operator,time,hashlib,json
from fractions import Fraction
from . import terms as T,reasoning as R,mission as M
class Stop(Exception):pass
class Unsupported(Exception):pass
class Meter:
    def __init__(self,cap,deadline):self.cap=cap;self.deadline=deadline;self.count=collections.Counter();self.paid=0
    def pay(self,k,n=1):
        if n<0:raise Unsupported('negative resource request')
        if self.paid+n>self.cap:raise Stop('paid cap')
        if time.monotonic()>=self.deadline:raise Stop('wall deadline')
        self.count[k]+=n;self.paid+=n
class Domain:
    def __init__(self,kind,items,extra=None):self.kind=kind;self.items=items;self.extra=extra
class Expr:
    def __init__(self,m):self.m=m;self.nodes=[];self.ids={};self.deps=[];self.rewrites={};self.slots=[];self.numtypes={}
    def intern(self,k,parts,depends):
        self.m.pay('intern')
        key=(k,parts)
        if key not in self.ids:
            self.ids[key]=len(self.nodes);self.nodes.append(key);self.deps.append(depends)
        return self.ids[key]
    def lit(self,v):
        # Type-preserving identity, including bool vs integer.
        return self.intern('lit',json.dumps(R.encode(v),sort_keys=True,separators=(',',':')),frozenset())
    def value(self,i):
        k,v=self.nodes[i]
        if k!='lit':raise Unsupported('expected static value')
        return R.decode(json.loads(v))
    def static(self,i):return isinstance(i,int) and self.nodes[i][0]=='lit'
    def numeric(self,i):
        if i in self.numtypes:return self.numtypes[i]
        o,a=self.nodes[i]
        if o=='lit':v=type(self.value(i)) in (int,bool,Fraction)
        elif o=='slot':v=all(type(x) in (int,bool,Fraction) for x in self.slots[a])
        elif o=='if':v=self.numeric(a[1]) and self.numeric(a[2])
        else:v=o in ('add','sub','mul','div','floordiv','mod','pow','neg','abs','num','eq','ne','lt','le','and','or','not','bool')
        self.numtypes[i]=v;return v
    def slot(self,values):
        self.m.pay('slot_values',len(values))
        if not values:raise Unsupported('empty product factor')
        k=len(self.slots);self.slots.append(tuple(values))
        return self.intern('slot',k,frozenset((k,)))
    def op(self,o,*xs):
        self.m.pay('rewrite')
        # All residual arithmetic is total for allowed input types;
        # partial operators require static valid parameters at lowering.
        if o in ('add','sub','mul','div','floordiv','mod','pow','neg','abs','num') and not all(self.numeric(i) for i in xs):raise Unsupported('non-numeric arithmetic')
        if o in ('lt','le') and not (all(self.numeric(i) for i in xs) or all(self.static(i) for i in xs)):raise Unsupported('non-numeric ordering')
        if o in ('and','or','add','mul'):
            flat=[]
            for i in xs:
                if self.nodes[i][0]==o:flat.extend(self.nodes[i][1])
                else:flat.append(i)
            xs=flat
            const=[self.value(i) for i in xs if self.static(i)]
            rest=[i for i in xs if not self.static(i)]
            if o in ('and','or'):
                if (o=='and' and any(not v for v in const)) or (o=='or' and any(bool(v) for v in const)):return self.lit(o=='or')
                # Boolean coercion is explicit even for one operand.
                rest=sorted(set(rest))
                if not rest:return self.lit(o=='and')
                if len(rest)==1:return self.op('bool',rest[0])
                xs=rest
            else:
                v=sum(const) if o=='add' else math.prod(const)
                if not rest:return self.lit(v)
                if o=='mul' and v==0:return self.lit(0)
                if v!=(0 if o=='add' else 1):rest.append(self.lit(v))
                # Keep arithmetic coercion (e.g. 0+True) at unary boundary.
                if len(rest)==1:return self.op('num',rest[0])
                xs=sorted(rest)
        if o=='if' and self.static(xs[0]):return xs[1] if self.value(xs[0]) else xs[2]
        if o=='if' and xs[1]==xs[2]:return xs[1]
        if o in ('bool','num') and self.nodes[xs[0]][0]==o:return xs[0]
        if all(self.static(i) for i in xs):
            v=[self.value(i) for i in xs]
            fn={**T.ARITH,'neg':operator.neg,'abs':abs,'not':operator.not_,'bool':bool,'num':lambda a:0+a,
                'if':lambda p,a,b:a if p else b,'and':lambda *p:all(p),'or':lambda *p:any(p),
                'tuple':lambda *a:tuple(a),'add':lambda *a:sum(a),'mul':lambda *a:math.prod(a),
                'min_valid':lambda *a:min((x for x in a if x is not None),default=None),
                'max_valid':lambda *a:max((x for x in a if x is not None),default=None)}
            return self.lit(fn[o](*v))
        return self.intern(o,tuple(xs),frozenset().union(*(self.deps[i] for i in xs)))
    def replace(self,i,k,v):
        self.m.pay('substitution')
        if k not in self.deps[i]:return i
        key=(i,k,v)
        if key in self.rewrites:return self.rewrites[key]
        o,x=self.nodes[i]
        y=v if o=='slot' else self.op(o,*(self.replace(a,k,v) for a in x))
        self.rewrites[key]=y;return y
    def scalar(self,x):
        if not isinstance(x,int):raise Unsupported('non-scalar symbolic value')
        return x
    def items(self,d):
        # Materialize only through the global meter, no structural cutoff.
        if isinstance(d,Domain):
            k,vs,e=d.kind,d.items,d.extra
            if k=='ground':it=iter(vs)
            elif k=='range':it=iter(vs)
            elif k=='product':it=itertools.product(*(self.items(x) for x in vs))
            elif k=='sequence':
                self.m.pay('product_coordinates',e);it=itertools.product(self.items(vs),repeat=e)
            elif k=='permutation':it=itertools.permutations(self.items(vs))
            elif k=='subset':
                g=self.items(vs);it=(frozenset(c) for r in ([e] if e is not None else range(len(g)+1)) for c in itertools.combinations(g,r))
            else:raise Unsupported('domain materialization '+k)
        elif self.static(d):
            v=self.value(d)
            if not isinstance(v,(tuple,frozenset,str)):raise Unsupported('not finite iterable')
            it=iter(v)
        else:raise Unsupported('symbolic domain')
        out=[]
        for v in it:self.m.pay('materialize');out.append(v)
        return tuple(out)
    def build(self,t,env,p):
        self.m.pay('lower')
        o=t.op;a=t.args
        if o=='const':return self.lit(a[0])
        if o=='param':return self.lit(p[a[0]])
        if o=='var':return env[a[0]]
        if o.startswith('dom_'):
            args=[self.build(x,env,p) for x in a]
            if o=='dom_integers':
                lo,hi=map(self.value,args)
                if type(lo) is not int or type(hi) is not int:raise Unsupported('unbounded/noninteger range')
                return Domain('range',range(lo,hi+1))
            if o=='dom_cells':
                r,c=map(self.value,args)
                return Domain('product',(Domain('range',range(1,r+1)),Domain('range',range(1,c+1))))
            if o=='dom_tuples':return Domain('product',tuple(args))
            if o=='dom_sequences':return Domain('sequence',args[0],self.value(args[1]))
            if o=='dom_permutations':return Domain('permutation',args[0])
            if o=='dom_subsets':return Domain('subset',args[0],self.value(args[1]))
            if o=='dom_functions':return Domain('function',args[0],args[1])
            if o=='dom_colourings':return Domain('function',args[0],Domain('range',range(self.value(args[1]))))
            raise Unsupported('nonfinite domain')
        if o in T.BINDERS:
            name=a[0].args[0];dom=self.build(a[1],env,p)
            # Quantifiers over a symbolic subset: guarded finite ground.
            if isinstance(dom,tuple) and dom[0]=='subset':rows=[(self.lit(v),b) for v,b in dom[1]]
            else:rows=[(self.lit(v),self.lit(True)) for v in self.items(dom)]
            vals=[]
            for v,b in rows:
                self.m.pay('binder_row');en=dict(env,**{name:v})
                if o=='image' or o=='setof':raise Unsupported('symbolic set-valued binder')
                c=self.scalar(self.build(a[-1],en,p));c=self.op('and',b,c)
                if o=='count':z=self.op('if',c,self.lit(1),self.lit(0))
                elif o=='exists':z=c
                elif o=='forall':z=self.op('or',self.op('not',b),self.scalar(self.build(a[-1],en,p)))
                else:
                    f=self.scalar(self.build(a[2],en,p));z=self.op('if',c,f,self.lit(0 if o=='total' else None))
                vals.append(z)
            reducer={'count':'add','total':'add','exists':'or','forall':'and','maximum':'max_valid','minimum':'min_valid'}[o]
            return self.op(reducer,*vals)
        xs=[self.build(x,env,p) for x in a]
        if o=='index':
            q,i=xs;j=self.value(i)
            if isinstance(q,tuple):
                if q[0]=='seq':return q[1][j]
                if q[0]=='map':return dict(q[1])[j]
            return self.lit(self.value(q)[j])
        if o=='card':
            q=xs[0]
            if isinstance(q,tuple) and q[0]=='subset':return self.op('add',*(self.op('if',b,self.lit(1),self.lit(0)) for v,b in q[1]))
            if isinstance(q,tuple) and q[0] in ('seq','map'):return self.lit(len(q[1]))
            return self.lit(len(self.value(q)))
        if o=='member':
            i,q=xs
            if isinstance(q,tuple) and q[0]=='subset':
                return self.op('or',*(self.op('and',self.op('eq',i,self.lit(v)),b) for v,b in q[1]))
            if all(self.static(x) for x in xs):return self.lit(self.value(i) in self.value(q))
            raise Unsupported('nonliteral member')
        if o=='tuple':return self.op('tuple',*map(self.scalar,xs))
        if o in ('mod','floordiv','div'):
            if not self.static(xs[1]) or self.value(xs[1])==0:raise Unsupported('partial arithmetic')
        if o=='pow':
            if not self.static(xs[1]) or type(self.value(xs[1])) is not int or self.value(xs[1])<0:raise Unsupported('partial power')
        if o not in T.ARITH and o not in ('not','neg','abs','and','or','if'):raise Unsupported('foreign scalar operation '+o)
        return self.op(o,*map(self.scalar,xs))
    def object(self,d):
        if not isinstance(d,Domain):return self.slot(self.items(d)),self.lit(True)
        k,v,e=d.kind,d.items,d.extra
        if k=='sequence':
            vs=self.items(v);self.m.pay('product_coordinates',e)
            return ('seq',tuple(self.slot(vs) for _ in range(e))),self.lit(True)
        if k=='function':
            keys=self.items(v);vs=self.items(e)
            if len(set(keys))!=len(keys):raise Unsupported('duplicate function keys')
            return ('map',tuple((x,self.slot(vs)) for x in keys)),self.lit(True)
        if k=='product':
            slots=tuple(self.slot(self.items(x)) for x in v)
            return ('seq',slots),self.lit(True)
        if k=='permutation':
            vs=self.items(v)
            if len(set(vs))!=len(vs):raise Unsupported('duplicate permutation elements')
            slots=tuple(self.slot(vs) for _ in vs)
            return ('seq',slots),self.op('and',*(self.op('ne',a,b) for i,a in enumerate(slots) for b in slots[i+1:]))
        if k=='subset':
            vs=self.items(v)
            if len(set(vs))!=len(vs):raise Unsupported('duplicate subset ground')
            slots=tuple(self.slot((False,True)) for _ in vs)
            obj=('subset',tuple(zip(vs,slots)))
            valid=self.lit(True) if e is None else self.op('eq',self.op('add',*(self.op('num',b) for b in slots)),self.lit(e))
            return obj,valid
        return self.slot(self.items(d)),self.lit(True)
    def search(self,cond,score,kind):
        n=len(self.slots);memo={};suffix=[1]*(n+1)
        for k in range(n-1,-1,-1):suffix[k]=suffix[k+1]*len(self.slots[k])
        def run(k,c,s):
            self.m.pay('state_request');key=(k,c,s)
            if key in memo:self.m.pay('state_reused');return memo[key]
            if self.static(c) and not self.value(c):
                z=(True if kind=='forall' else None if kind in ('maximum','minimum') else False if kind=='exists' else 0,None)
            elif self.static(c) and (s is None or self.static(s)):
                v=self.value(s) if s is not None else None
                z=(suffix[k] if kind=='count' else v*suffix[k] if kind=='total' else v if kind in ('maximum','minimum') else True,())
            elif k==n:raise Unsupported('unclosed residual')
            else:
                acc=True if kind=='forall' else False if kind=='exists' else None if kind in ('minimum','maximum') else 0;wit=None
                for a in self.slots[k]:
                    self.m.pay('transition');v=self.lit(a);cc=self.replace(c,k,v);ss=self.replace(s,k,v) if s is not None else None
                    q,w=run(k+1,cc,ss)
                    if kind=='exists' and q:acc=True;wit=(a,*(w or ()));break
                    if kind=='forall' and not q:acc=False;wit=(a,*(w or ()));break
                    if kind in ('count','total'):acc+=q
                    if kind in ('maximum','minimum') and q is not None and (acc is None or (q>acc if kind=='maximum' else q<acc)):acc=q;wit=(a,*(w or ()))
                z=acc,wit
            memo[key]=z;return z
        # forall is modeled as finding counterexamples to the literal predicate.
        if kind=='forall':
            raise Unsupported('use counterexample exists')
        z=run(0,cond,score);return z,len(memo)
def derive(d,cap,deadline):
    m=Meter(cap,deadline);e=Expr(m);t=R.decode(d['term']);p=d['parameters']
    try:
        o=t.op;a=t.args
        if o in ('count','exists','forall','total','maximum','minimum'):
            q,dom,*body=a;ob,valid=e.object(e.build(dom,{},p));env={q.args[0]:ob};c=e.scalar(e.build(body[-1],env,p))
            kind='exists' if o=='forall' else o
            if o=='forall':c=e.op('not',c)
            c=e.op('and',valid,c)
            s=e.scalar(e.build(body[0],env,p)) if o in ('total','maximum','minimum') else None
            (v,w),states=e.search(c,s,kind)
            if o=='forall':v=not v
        else:
            i=e.scalar(e.build(t,{},p));v=e.value(i);w=None;states=1
        if type(v) not in (int,bool,Fraction):raise Unsupported('no scalar answer')
        cert=dict(kind='residual_dag_v185',task_digest=M.digest(d),value=R.encode(v),paid=m.paid,counts=dict(m.count),nodes=len(e.nodes),states=states,slots=len(e.slots))
        return dict(status='certified_exact',certificate=cert,value=R.encode(v),paid=m.paid,counts=dict(m.count))
    except (Unsupported,Stop,ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError) as ex:
        return dict(status='unresolved',reason=str(ex),paid=m.paid,counts=dict(m.count),nodes=len(e.nodes),slots=len(e.slots))
def verify(d,cert,deadline):
    r=derive(d,cert['paid'],deadline)
    if r.get('certificate')!=cert:raise ValueError('residual replay mismatch')
    return R.decode(cert['value'])
