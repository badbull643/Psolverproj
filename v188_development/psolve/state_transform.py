"""Synthesise a finite residual-statistic machine from scalar factors.

Each binary relation is an exact local truth table. Any conjunction of
additively separable comparisons generates a vector of residual targets.
The continuation is completely determined by unassigned domain masks and
that vector; equal states can be merged without assuming an input family.
The order is a candidate proof program, verified as a bijection.
"""
import math,collections,itertools
from . import transform_core as C,residual_unified as U,program_kernel as K

class Compile:
    def __init__(self,e):self.e=e;self.ds=e.slots
    def separate(self,i):
        e=self.e;e.m.pay('separation_node')
        if len(e.deps[i])<=1:return [(i,1)]
        o,a=e.nodes[i]
        if o in ('add','sub','neg','num'):
            return [(j,k*(-1 if o=='neg' or o=='sub' and l==1 else 1)) for l,x in enumerate(a) for j,k in self.separate(x)]
        if o=='mul':
            free=[x for x in a if e.deps[x]]
            if len(free)==1:
                k=math.prod(e.value(x) for x in a if not e.deps[x]);return [(i,v*k) for i,v in self.separate(free[0])]
        raise U.Unsupported('nonseparable scalar')
    def coefficients(self,terms):
        e=self.e;n=len(self.ds);const=0;rs={}
        for i,k in terms:
            scope,rows=C.table(e,i,self.ds)
            if len(scope)>1 or not all(C.exact(v) for _,v in rows):raise U.Unsupported('nonexact statistic')
            if not scope:const+=k*rows[0][1]
            else:
                v=scope[0];s=rs.setdefault(v,[0]*len(self.ds[v]))
                for j,(_,z) in enumerate(rows):s[j]+=k*z
        return const,rs
    def build(self,c,s,kind):
        e=self.e;n=len(self.ds);sizes=[len(d) for d in self.ds]
        adj=[{} for _ in sizes];counters=[];offset=0;score={}
        # Only build finite masks if their descriptor size fits the budget.
        # Check before shifting; no giant bitsets for arithmetic ranges.
        for k in sizes:e.m.pay('mask_cells',k)
        masks=[(1<<k)-1 for k in sizes]
        for i in C.factors(e,c):
            dep=sorted(e.deps[i])
            if len(dep)<=2:
                if math.prod(sizes[v] for v in dep)>e.m.cap-e.m.paid:raise U.Unsupported('local relation exceeds budget')
                scope,rows=C.table(e,i,self.ds)
                if not dep:
                    if not rows[0][1]:
                        if n:masks[0]=0
                        else:raise U.Unsupported('empty scalar')
                elif len(dep)==1:
                    v=dep[0];masks[v]&=sum(1<<j for j,(_,z) in enumerate(rows) if z)
                else:
                    v,w=dep;rel=[0]*sizes[v];rev=[0]*sizes[w]
                    for k,(_,z) in enumerate(rows):
                        if z:a,b=divmod(k,sizes[w]);rel[a]|=1<<b;rev[b]|=1<<a
                    old=adj[v].get(w);adj[v][w]=rel if old is None else [a&b for a,b in zip(old,rel)]
                    old=adj[w].get(v);adj[w][v]=rev if old is None else [a&b for a,b in zip(old,rev)]
            else:
                o,a=e.nodes[i]
                if o=='bool':o,a=e.nodes[a[0]]
                if o not in ('eq','le','lt','ne'):raise U.Unsupported('nonadditive global constraint')
                z,b=self.coefficients(self.separate(a[0])+[(j,-k) for j,k in self.separate(a[1])])
                counters.append((o,-z,b))
        if s is not None:offset,score=self.coefficients(self.separate(s))
        return dict(masks=masks,adj=adj,counters=counters,score=score,offset=offset,kind=kind,sizes=sizes)

def order(p,m):
    # Minimise the estimated open frontier; lexical and reverse orders
    # are also tried in the same structural cost model. No task labels.
    n=len(p['masks']);adj=p['adj'];rem=set(range(n));active=set();greedy=[]
    while rem:
        def cost(v):
            m.pay('order_proposal')
            return (len((active|{v}) & set().union(*(set(adj[x]) for x in rem-{v}))),len(set(adj[v])&rem),p['sizes'][v],v)
        v=min(sorted(rem),key=cost);greedy.append(v);rem.remove(v);active.add(v)
    def cost(seq):
        rem=set(range(n));front=set();cost=0
        for v in seq:
            m.pay('order_estimate');rem.remove(v);front.add(v)
            f=front & set().union(*(set(adj[x]) for x in rem));cost+=sum(math.log2(max(p['sizes'][x],1)) for x in f)
        return cost
    return min([list(range(n)),list(reversed(range(n))),greedy],key=cost)

class Machine:
    def __init__(self,p,m,seq):
        n=len(p['masks'])
        if len(seq)!=n or any(type(i)is not int for i in seq) or set(seq)!=set(range(n)):raise K.Invalid('invalid recurrence order')
        self.p=p;self.m=m;self.seq=seq;self.kind=p['kind'];self.memo={};self.stats=collections.Counter();self.bounds={};self.rank={v:j for j,v in enumerate(seq)}
        self.trans=[]
        for k,v in enumerate(seq):
            groups=collections.defaultdict(list)
            for w,a in sorted(p['adj'][v].items()):
                if self.rank[w]>k:groups[tuple(a)].append(self.rank[w]-k-1)
            self.trans.append(list(groups.items()))
        self.coeff=[[b.get(v) for o,t,b in p['counters']] for v in seq]
        self.m.pay('statistic_layout',(n+1)*sum(len(b) for o,t,b in p['counters']))
        self.future=[[tuple((ix-k,b[v]) for ix,v in enumerate(seq) if ix>=k and v in b) for o,t,b in p['counters']] for k in range(n+1)]
    def zero(self):
        if self.kind in ('minimum','maximum'):return None
        if self.kind=='total':return (0,0)
        return 0
    def one(self):
        if self.kind=='total':return (1,0)
        return 0 if self.kind in ('minimum','maximum') else 1
    def plus(self,a,b):
        if self.kind=='total':return a[0]+b[0],a[1]+b[1]
        if self.kind in ('minimum','maximum'):
            if a is None:return b
            if b is None:return a
            return (min if self.kind=='minimum' else max)(a,b)
        return a+b
    def adjust(self,z,a):
        if self.kind=='total':return z[0],z[1]+a*z[0]
        if self.kind in ('minimum','maximum'):return None if z is None else z+a
        return z
    def possible(self,k,masks,targets):
        for (op,_,_),future,t in zip(self.p['counters'],self.future[k],targets):
            lo=hi=0
            for ix,vals in future:
                a=masks[ix];key=(k+ix,id(vals),a)
                if key not in self.bounds:
                    self.m.pay('statistic_bound');z=[vals[i] for i in C.members(a)];self.bounds[key]=(min(z),max(z))
                l,h=self.bounds[key];lo+=l;hi+=h
            if op=='eq' and not lo<=t<=hi or op=='le' and lo>t or op=='lt' and lo>=t or op=='ne' and lo==hi==t:return False
        return True
    def go(self,k,masks,targets):
        self.m.pay('recurrence_state');self.stats['requests']+=1
        if not all(masks):return self.zero()
        key=(k,masks,targets)
        if key in self.memo:self.stats['merged']+=1;return self.memo[key]
        if not self.possible(k,masks,targets):return self.zero()
        if not masks:return self.one()
        self.stats['states']+=1;v=self.seq[k];z=self.zero();score=self.p['score'].get(v)
        for b in C.members(masks[0]):
            self.m.pay('recurrence_transition');rest=list(masks[1:])
            for a,js in self.trans[k]:
                self.m.pay('relation_intersection');mask=a[b]
                for j in js:rest[j]&=mask
            if not all(rest):continue
            tt=tuple(t-(a[b] if a is not None else 0) for t,a in zip(targets,self.coeff[k]))
            x=self.adjust(self.go(k+1,tuple(rest),tt),score[b] if score is not None else 0)
            z=self.plus(z,x)
            if self.kind in ('exists','forall') and z:break
        self.memo[key]=z;return z
    def run(self):
        z=self.adjust(self.go(0,tuple(self.p['masks'][v] for v in self.seq),tuple(t for o,t,b in self.p['counters'])),self.p['offset'])
        if self.kind=='total':z=z[1]
        if self.kind in ('exists','forall'):z=bool(z) if self.kind=='exists' else not z
        if z is None:raise U.Unsupported('empty optimum')
        return z,dict(self.stats,variables=len(self.seq),counters=len(self.p['counters']),relations=sum(len(x) for x in self.p['adj'])//2)
