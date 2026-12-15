"""V187 semantic carrier: lazy finite domains, scoped scalar DAGs, exact
congruence-demand rewriting. A coordinate is constructed only when a
semantic demand proves sufficient; multiplicities preserve denotation.
No technique names, task labels or answer observations in construction.
"""
import itertools,math,operator,collections
from fractions import Fraction
from . import residual_unified as U,terms as T,reasoning as R,program_kernel as K
class Expr(U.Expr):
    def __init__(self,m):
        super().__init__(m);self.lowered={};self.free={};self.static_code={};self.literals={};self.opcache={};self.slot_nodes={}
    @staticmethod
    def literal_key(v):
        # Preserve type recursively, including bool/int inside tuples and
        # frozensets; Python equality alone is not structural identity.
        if type(v) is tuple:return (tuple,tuple(Expr.literal_key(x) for x in v))
        if type(v) is frozenset:return (frozenset,frozenset(Expr.literal_key(x) for x in v))
        return (type(v),v)
    def lit(self,v):
        key=self.literal_key(v)
        try:
            if key in self.literals:return self.literals[key]
        except TypeError:raise U.Unsupported('nonportable literal')
        i=super().lit(v);self.literals[key]=i;return i
    def slot(self,values):
        # Ranges retain an arithmetic description, not a tuple of members.
        if not isinstance(values,range):values=tuple(values)
        self.m.pay('domain_descriptor',1 if isinstance(values,range) else len(values)+1)
        k=len(self.slots);self.slots.append(values);i=self.intern('slot',k,frozenset((k,)));self.slot_nodes[k]=i;return i
    def items(self,d):
        if isinstance(d,U.Domain) and d.kind=='range':return d.items
        return super().items(d)
    def numeric(self,i):
        if i in self.numtypes:return self.numtypes[i]
        o,a=self.nodes[i]
        if o=='slot' and isinstance(self.slots[a],range):self.numtypes[i]=True;return True
        if o=='index':
            v=self.index_values(i)
            q=v is not None and all(type(x) in (int,bool,Fraction) for x in v);self.numtypes[i]=q;return q
        return super().numeric(i)
    def index_values(self,i):
        o,a=self.nodes[i]
        if o!='index' or not self.static(a[1]):return None
        j=self.value(a[1]);op,k=self.nodes[a[0]]
        if op!='slot' or isinstance(self.slots[k],range):return None
        try:return tuple(v[j] for v in self.slots[k])
        except (TypeError,IndexError,KeyError):return None
    def op(self,o,*xs):
        key=(o,xs)
        if key in self.opcache:return self.opcache[key]
        if o=='index':
            self.m.pay('rewrite')
            if all(self.static(i) for i in xs):i=self.lit(self.value(xs[0])[self.value(xs[1])])
            else:
                i=self.intern(o,xs,frozenset().union(*(self.deps[x] for x in xs)))
                if self.index_values(i) is None:raise U.Unsupported('unproved dynamic access')
        elif o in ('eq','ne','lt','le') and xs[0]==xs[1]:
            i=self.lit(o in ('eq','le'))
        elif o=='not' and self.nodes[xs[0]][0]=='not':i=self.op('bool',self.nodes[xs[0]][1][0])
        else:
            i=super().op(o,*xs)
            if self.static(i) and type(self.value(i)) in (float,complex):raise U.Unsupported('inexact scalar')
        self.opcache[key]=i;return i
    def replace(self,i,k,v):
        # Interned cache lookup itself is cheap; charge only new semantic
        # substitutions and state transitions, not cache hits twice.
        if k not in self.deps[i]:return i
        key=(i,k,v)
        if key in self.rewrites:return self.rewrites[key]
        self.m.pay('substitution')
        o,x=self.nodes[i];y=v if o=='slot' else self.op(o,*(self.replace(a,k,v) for a in x))
        self.rewrites[key]=y;return y
    def build(self,t,env,p):
        tid=id(t)
        if tid not in self.free:
            self.m.pay('lexical_compile')
            self.free[tid]=tuple(sorted(T.free_vars(t)))
            # Compiled closed scalar expressions are still literal semantics;
            # exclude all variable-cardinality operations.
            ops={q.op for q in T.walk(t)}
            if not ops.intersection(T.BINDERS) and not any(x.startswith('dom_') for x in ops):
                self.static_code[tid]=T.compile_term(t)
        names=self.free[tid];key=(tid,tuple(env[x] for x in names))
        if key in self.lowered:return self.lowered[key]
        self.m.pay('lower')
        if tid in self.static_code and all(self.static(env[x]) for x in names):
            self.m.pay('closed_scalar')
            val=self.static_code[tid](dict(p,**{x:self.value(env[x]) for x in names}))
            if type(val) in (float,complex):raise U.Unsupported('inexact scalar')
            z=self.lit(val)
        else:z=self.dynamic(t,env,p)
        self.lowered[key]=z;return z
    def dynamic(self,t,env,p):
        o=t.op;a=t.args
        if o in ('and','or','if'):
            x=self.scalar(self.build(a[0],env,p))
            if self.static(x):
                b=bool(self.value(x))
                if o=='and':return self.op('bool',self.scalar(self.build(a[1],env,p))) if b else self.lit(False)
                if o=='or':return self.lit(True) if b else self.op('bool',self.scalar(self.build(a[1],env,p)))
                return self.build(a[1] if b else a[2],env,p)
        if o=='index':
            q,j=(self.build(x,env,p) for x in a)
            jv=self.value(j)
            if isinstance(q,tuple):
                if q[0]=='seq':return q[1][jv]
                if q[0]=='map':return dict(q[1])[jv]
            return self.op('index',self.scalar(q),j)
        if o in ('div','floordiv','mod'):
            x,y=(self.scalar(self.build(t,env,p)) for t in a)
            if self.static(y):
                if self.value(y)==0:raise U.Unsupported('zero divisor')
            else:
                b=Bounds(self).get(y,{k:self.slots[k] for k in self.deps[y]})
                if b is None or b[0]<=0<=b[1]:raise U.Unsupported('unproved nonzero divisor')
            return self.op(o,x,y)
        if o in T.BINDERS:
            name=a[0].args[0];dom=self.build(a[1],env,p)
            if isinstance(dom,tuple) and dom[0]=='subset':rows=((self.lit(v),b) for v,b in dom[1])
            else:rows=((self.lit(v),self.lit(True)) for v in self.items(dom))
            vals=[]
            for v,b in rows:
                self.m.pay('binder_row');en=dict(env,**{name:v})
                if o in ('image','setof'):raise U.Unsupported('symbolic set-valued binder')
                c=self.scalar(self.build(a[-1],en,p))
                if o=='forall':
                    z=self.op('or',self.op('not',b),c)
                    if self.static(z) and not self.value(z):return z
                else:
                    c=self.op('and',b,c)
                    if o=='exists':
                        z=c
                        if self.static(z) and self.value(z):return z
                    elif o=='count':z=self.op('if',c,self.lit(1),self.lit(0))
                    elif self.static(c) and not self.value(c):z=self.lit(0 if o=='total' else None)
                    else:z=self.op('if',c,self.scalar(self.build(a[2],en,p)),self.lit(0 if o=='total' else None))
                vals.append(z)
            reducer={'count':'add','total':'add','exists':'or','forall':'and','maximum':'max_valid','minimum':'min_valid'}[o]
            return self.op(reducer,*vals)
        return super().build(t,env,p)

class Bounds:
    """Sound interval abstract interpreter. Unknown means no pruning.
    All endpoints are exact rationals or integers. Correlations may widen
    bounds but never create an unjustified contraction."""
    def __init__(self,e):self.e=e;self.memo={};self.dm={}
    def domain(self,d):
        if d not in self.dm:
            if isinstance(d,range):z=(d[0],d[-1]) if d else None
            else:z=(min(d),max(d)) if d and all(type(a) in (int,bool,Fraction) for a in d) else None
            self.dm[d]=z
        return self.dm[d]
    def get(self,i,ds):
        e=self.e
        # Slot domains are canonical range/tuple descriptors.
        key=i,tuple(ds[v] for v in sorted(e.deps[i]))
        if key in self.memo:return self.memo[key]
        e.m.pay('abstract_node')
        o,a=e.nodes[i]
        if o=='lit':
            x=e.value(i);v=(x,x) if type(x) in (int,bool,Fraction) else None
        elif o=='slot':v=self.domain(ds[a])
        elif o=='index':
            x,j=a;op,k=e.nodes[x];v=None
            if op=='slot' and e.static(j):
                try:v=self.domain(tuple(q[e.value(j)] for q in ds[k]))
                except (TypeError,IndexError,KeyError):pass
        else:
            bs=[self.get(x,ds) for x in a];v=self.apply(o,bs)
        self.memo[key]=v;return v
    @staticmethod
    def apply(o,bs):
        if o in ('and','or'):
            if o=='and' and any(b==(0,0) for b in bs):return (False,False)
            if o=='or' and any(b is not None and not b[0]<=0<=b[1] for b in bs):return (True,True)
        if any(b is None for b in bs):return None
        if o=='add':return sum(b[0] for b in bs),sum(b[1] for b in bs)
        if o=='mul':
            p,q=1,1
            for l,h in bs:
                z=(p*l,p*h,q*l,q*h);p,q=min(z),max(z)
            return p,q
        x=bs[0] if bs else (0,0);y=bs[1] if len(bs)>1 else (0,0)
        if o=='sub':return x[0]-y[1],x[1]-y[0]
        if o=='neg':return -x[1],-x[0]
        if o=='abs':return (0 if x[0]<=0<=x[1] else min(abs(x[0]),abs(x[1])),max(abs(x[0]),abs(x[1])))
        if o=='num':return x
        if o=='pow' and y[0]==y[1] and type(y[0]) is int and y[0]>=0:
            n=y[0];z=[x[0]**n,x[1]**n]
            if n>0 and x[0]<=0<=x[1]:z.append(0)
            return min(z),max(z)
        if o in ('div','floordiv') and not y[0]<=0<=y[1]:
            z=[T.ARITH[o](a,b) for a in x for b in y]
            return (min(z),max(z)) if all(type(v) in (int,Fraction) for v in z) else None
        if o=='mod' and not y[0]<=0<=y[1]:
            if y[0]==y[1] and x[0]//y[0]==x[1]//y[0]:
                a,b=x[0]%y[0],x[1]%y[0];return min(a,b),max(a,b)
            return (0,y[1]) if y[0]>0 else (y[0],0) if y[1]<0 else None
        if o in ('eq','ne'):
            if x[1]<y[0] or y[1]<x[0]:return (o=='ne',)*2
            if x[0]==x[1]==y[0]==y[1]:return (o=='eq',)*2
            return False,True
        if o in ('lt','le'):
            if x[1]<y[0] or o=='le' and x[1]==y[0]:return True,True
            if x[0]>y[1] or o=='lt' and x[0]==y[1]:return False,False
            return False,True
        def truth(b):return (not b[0]<=0<=b[1],b!=(0,0))
        if o=='bool':return truth(x)
        if o=='not':
            l,h=truth(x);return not h,not l
        if o=='and' or o=='or':
            t=[truth(b) for b in bs];f=all if o=='and' else any;return f(a for a,b in t),f(b for a,b in t)
        if o=='if':
            l,h=truth(x)
            if l:return bs[1]
            if not h:return bs[2]
            return min(bs[1][0],bs[2][0]),max(bs[1][1],bs[2][1])
        return None

def lower(d,m):
    e=Expr(m);t=R.decode(d['term']);p=d['parameters'];o=t.op
    if o not in ('count','exists','forall','total','maximum','minimum'):raise U.Unsupported('not a scalar binder')
    q,dom,*body=t.args;ob,valid=e.object(e.build(dom,{},p));env={q.args[0]:ob}
    c=e.scalar(e.build(body[-1],env,p))
    if o=='forall':c=e.op('not',c)
    c=e.op('and',valid,c)
    s=e.scalar(e.build(body[0],env,p)) if o in ('total','maximum','minimum') else None
    return e,c,s,o

class Demands:
    """Congruence demand algebra. It constructs a proof that a coordinate
    can be replaced by the residues demanded by its continuation. The
    proof uses ring homomorphism, never observations on a finite sample."""
    def __init__(self,e,catalogue=None):self.e=e;self.want=collections.defaultdict(set);self.seen=set();self.rings={};self.by={};self.rewritten={};self.program=[];self.catalogue=catalogue or {};self.templates={};self.calls=[];self.used={};self.shapes={}
    def ring(self,i):
        if i in self.rings:return self.rings[i]
        e=self.e;e.m.pay('ring_rule');o,a=e.nodes[i]
        if o=='lit':ok=type(e.value(i)) in (int,bool)
        elif o=='slot':
            d=e.slots[a];ok=isinstance(d,range) or all(type(x) in (int,bool) for x in d)
        elif o in ('add','sub','mul','neg','num'):ok=all(self.ring(x) for x in a)
        elif o=='pow':ok=e.static(a[1]) and type(e.value(a[1])) is int and e.value(a[1])>=0 and self.ring(a[0])
        else:ok=False
        self.rings[i]=ok;return ok
    def modular(self,i):
        e=self.e;o,a=e.nodes[i]
        if o=='mod' and e.static(a[1]) and type(e.value(a[1])) is int and e.value(a[1]) and self.ring(a[0]):
            return abs(e.value(a[1]))
        return None
    def discover(self,i,m=None):
        if (i,m) in self.seen:return
        self.seen.add((i,m));e=self.e;e.m.pay('demand');o,a=e.nodes[i]
        if o=='lit':return
        if o=='slot':self.want[a].add(m);return
        if m is not None:
            if not self.ring(i):raise U.Unsupported('unproved congruence homomorphism')
            for j in a[:1] if o=='pow' else a:self.discover(j,m)
            return
        z=self.modular(i)
        if z is not None:self.discover(a[0],z)
        else:
            for j in a:self.discover(j,None)
    def shape(self,i):
        # Abstract constants and coordinate identities. The template is a
        # relative executable congruence transport program, not an answer.
        if i in self.shapes:return self.shapes[i]
        e=self.e;e.m.pay('template_node');o,a=e.nodes[i]
        if o in ('slot','lit'):p=[o]
        elif o=='pow':p=[o,self.shape(a[0]),['exponent']]
        else:p=[o,*(self.shape(j) for j in a)]
        self.shapes[i]=p;return p
    def invoke(self,p,i,m):
        # Exact syntax instantiation and ring semantics. An arbitrary
        # catalogue cannot authorize an unproved operation or rewrite.
        e=self.e;e.m.pay('template_instruction');o,a=e.nodes[i]
        if p[0]!=o or not self.ring(i):raise U.Unsupported('template contract')
        if o in ('slot','lit'):
            if len(p)!=1:raise U.Unsupported('template leaf')
            return self.rewrite(i,m)
        if o=='pow':
            if len(p)!=3 or p[2]!=['exponent']:raise U.Unsupported('template exponent')
            return e.op(o,self.invoke(p[1],a[0],m),a[1])
        if o not in ('add','sub','mul','neg','num') or len(p)!=len(a)+1:raise U.Unsupported('template operation')
        return e.op(o,*(self.invoke(t,j,m) for t,j in zip(p[1:],a)))
    def transport(self,i,m):
        # Only retain/execute methods that really transport a projected
        # coordinate. Other ring facts have no new representation effect.
        if not any(v in self.by for v in self.e.deps[i]):return self.rewrite(i,m)
        p=self.shape(i);name=K.digest(p);self.templates[name]=p
        if name in self.catalogue:
            body=self.catalogue[name]
            if body!=p or K.digest(body)!=name:raise U.Unsupported('foreign template')
            self.calls.append(dict(name=name,modulus=m));self.used[name]=body
            return self.invoke(body,i,m)
        return self.rewrite(i,m)
    def rewrite(self,i,m=None):
        key=i,m
        if key in self.rewritten:return self.rewritten[key]
        e=self.e;e.m.pay('rewrite_demand');o,a=e.nodes[i]
        if o=='lit':z=i
        elif o=='slot':
            if a in self.by and m is not None:
                q,v=next((q,v) for q,v in self.by[a] if q%m==0)
                z=v
            else:
                if a in self.by:raise U.Unsupported('lost exact coordinate')
                z=i
        elif m is not None:
            if not self.ring(i):raise U.Unsupported('foreign congruence operation')
            z=e.op(o,*(self.rewrite(j,m) for j in a[:1]),a[1]) if o=='pow' else e.op(o,*(self.rewrite(j,m) for j in a))
        else:
            q=self.modular(i)
            z=e.op('mod',self.transport(a[0],q),a[1]) if q is not None else e.op(o,*(self.rewrite(j) for j in a))
        self.rewritten[key]=z;return z
    def construct(self,c,s,kind):
        e=self.e;self.discover(c);n0=len(e.slots);extreme=None
        if s is not None:
            o,a=e.nodes[s]
            # A monotone identity objective may choose an exact endpoint of
            # each equivalence class instead of requiring the whole class.
            if kind in ('minimum','maximum') and o=='slot':extreme=a
            else:self.discover(s)
        live=set(range(n0));weights=[];guards=[];newscore=s
        for v,ms in sorted(self.want.items()):
            d=e.slots[v]
            if None in ms or not isinstance(d,range) or d.step!=1 or not d:continue
            groups=[]
            for m in sorted(ms):
                e.m.pay('quotient_group')
                touching=[q for q in groups if math.gcd(q,m)>1 or q==m]
                for q in touching:groups.remove(q);m=math.lcm(m,q)
                groups.append(m)
            groups=sorted(set(groups));q=math.prod(groups)
            # The proof could construct any congruence carrier; the economic
            # comparison selects smaller cardinality before any enumeration.
            if q>=len(d):continue
            e.m.pay('quotient_construction',len(groups));live.remove(v)
            args=[]
            for g in groups:
                j=e.slot(range(g));k=e.nodes[j][1];live.add(k);args.append((g,j))
            self.by[v]=args
            terms=[]
            for g,j in args:
                # g=1 has one residue, CRT coefficient zero.
                coeff=(q//g)*pow(q//g,-1,g) if g>1 else 0
                terms.append(e.op('mul',e.lit(coeff),j))
            add=e.op('add',*terms);r=e.op('mod',e.op('sub',add,e.lit(d.start)),e.lit(q))
            w=e.op('add',e.lit(len(d)//q),e.op('if',e.op('lt',r,e.lit(len(d)%q)),e.lit(1),e.lit(0)))
            if len(d)//q==0:guards.append(e.op('lt',e.lit(0),w))
            if kind in ('count','total'):weights.append(w)
            if v==extreme:
                a=e.op('add',e.lit(d.start),r)
                newscore=a if kind=='minimum' else e.op('add',a,e.op('mul',e.lit(q),e.op('floordiv',e.op('sub',e.lit(len(d)-1),r),e.lit(q))))
            self.program.append(dict(op='congruence_carrier',source=v,range=[d.start,d.stop],demands=sorted(ms),coordinates=[[g,e.nodes[j][1]] for g,j in args],modulus=q,full_cycles=len(d)//q,remainder=len(d)%q,objective_endpoint=v==extreme))
        c=e.op('and',self.rewrite(c),*guards)
        if s is not None and newscore==s:newscore=self.rewrite(s)
        return c,newscore,weights,live,self.program
