"""Lazy continuation reducer.

Denotation: sum/exists/min/max/total over a Cartesian carrier of the
product of predicate and multiplicity factors, with additive score.
A state is an exact symbolic function, not a list of table rows.
Substitute, split a region, distribute a guard, factor disconnected
scopes, or discharge a region by an exact interval proof. Every
rewrite preserves denotation; all decisions are replayed on the input.
"""
import collections,itertools,math
from fractions import Fraction
from . import lazy_symbolic as S,residual_unified as U
class VM:
    def __init__(self,e,kind):
        self.e=e;self.m=e.m;self.kind=kind;self.bounds=S.Bounds(e);self.memo={};self.clause_cache={};self.stats=collections.Counter();self.choices=[]
    def zero(self):
        if self.kind=='total':return (0,0)
        if self.kind in ('minimum','maximum'):return None
        return False if self.kind in ('exists','forall') else 0
    def one(self):
        if self.kind=='total':return (1,0)
        if self.kind in ('minimum','maximum'):return 0
        return True if self.kind in ('exists','forall') else 1
    def plus(self,a,b):
        if self.kind=='total':return a[0]+b[0],a[1]+b[1]
        if self.kind in ('exists','forall'):return a or b
        if self.kind in ('minimum','maximum'):
            if a is None:return b
            if b is None:return a
            return min(a,b) if self.kind=='minimum' else max(a,b)
        return a+b
    def times(self,a,b):
        if self.kind=='total':return a[0]*b[0],a[0]*b[1]+b[0]*a[1]
        if self.kind in ('exists','forall'):return a and b
        if self.kind in ('minimum','maximum'):return None if a is None or b is None else a+b
        return a*b
    def adjust(self,z,weight,offset):
        if self.kind=='total':return weight*z[0],weight*(z[1]+offset*z[0])
        if self.kind=='count':return z*weight
        if self.kind in ('minimum','maximum'):return z+offset if z is not None and weight else None
        return bool(z and weight)
    def clause(self,i):
        """Construct conjunctive factor representation by Boolean
        distributivity, but do not force an expensive cross product."""
        if i in self.clause_cache:return self.clause_cache[i]
        e=self.e;self.m.pay('clause_program');o,a=e.nodes[i]
        if o=='bool':out=self.clause(a[0])
        elif o=='and':out=tuple(j for x in a for j in self.clause(x))
        elif o=='not' and e.nodes[a[0]][0] in ('and','or'):
            p,vs=e.nodes[a[0]]
            out=self.clause(e.op('or' if p=='and' else 'and',*(e.op('not',j) for j in vs)))
        elif o=='or':
            parts=[self.clause(x) for x in a];size=math.prod(len(x) for x in parts)
            # Symbolic choice based on exact product size, not a width veto.
            if size>1 and size*(len(a)+1)<=self.m.cap-self.m.paid:
                self.m.pay('guard_distribution',size);self.stats['distributed_clauses']+=size
                out=tuple(e.op('or',*xs) for xs in itertools.product(*parts))
            else:out=(i,)
        else:out=(i,)
        self.clause_cache[i]=out;return out
    def score_parts(self,s):
        if s is None:return ()
        o,a=self.e.nodes[s]
        return tuple(j for x in a for j in self.score_parts(x)) if o=='add' else (s,)
    def scope(self,ids):
        return frozenset().union(*(self.e.deps[i] for i in ids))
    def order(self,live,ids):
        # Build a candidate elimination program from scopes, before any
        # carrier enumeration. The choice does not affect correctness.
        scopes={frozenset(self.e.deps[i]) for i in ids if self.e.deps[i]}
        rem=set(live);out=[]
        while rem:
            def cost(v):
                self.m.pay('order_candidate')
                ns=frozenset().union(*(s for s in scopes if v in s))
                return sum(math.log2(max(len(self.e.slots[x]),1)) for x in ns),len(ns),v
            v=min(sorted(rem),key=cost);out.append(v);rem.remove(v)
            inc=[s for s in scopes if v in s];scopes.difference_update(inc)
            s=frozenset().union(*inc)-{v}
            if s:scopes.add(s)
        return out
    def parts(self,live,ids):
        # Exact symbolic independence: no factor can cross components.
        parent={v:v for v in live}
        def root(v):
            while v!=parent[v]:v=parent[v]
            return v
        for i in ids:
            dep=self.e.deps[i]
            if len(dep)>1:
                self.m.pay('scope_union',len(dep))
                z=min(dep)
                for v in dep:parent[root(v)]=root(z)
        g=collections.defaultdict(set)
        for v in live:g[root(v)].add(v)
        return [frozenset(g[x]) for x in sorted(g)]
    def init(self,c,s,weights,live):
        ds={v:self.e.slots[v] for v in live}
        cs=self.clause(c);ss=self.score_parts(s)
        order=self.order(live,(*cs,*ss,*weights));self.rank={v:i for i,v in enumerate(order)}
        z=self.run(ds,cs,ss,tuple(weights))
        if self.kind=='forall':z=not z
        elif self.kind=='total':z=z[1]
        if z is None:raise U.Unsupported('empty optimum')
        return z,order
    def run(self,ds,cs,ss,ws):
        self.m.pay('state');self.stats['states']+=1;e=self.e
        if any(not d for d in ds.values()):return self.zero()
        cond=[];score=[];weight=[];offset=0;mass=1
        # Canonical residual identities as well as exact interval facts
        # serve as continuation-specific abstractions.
        for i in set(cs):
            if e.static(i):
                if not e.value(i):return self.zero()
                continue
            b=self.bounds.get(i,ds)
            if b is not None:
                if b==(0,0):self.stats['false_regions']+=1;return self.zero()
                if not b[0]<=0<=b[1]:self.stats['true_factors']+=1;continue
            cond.append(i)
        for i in ss:
            if e.static(i):
                v=e.value(i)
                if type(v) not in (int,bool,Fraction) or type(v) is bool and self.kind in ('minimum','maximum'):raise U.Unsupported('nonexact score')
                offset+=v
            else:score.append(i)
        # Scores are summed; constants are removed from cache identity.
        for i in ws:
            if e.static(i):
                w=e.value(i)
                if type(w) not in (int,bool) or w<0:raise U.Unsupported('multiplicity')
                if not w:return self.zero()
                mass*=w
            else:weight.append(i)
        cs=tuple(sorted(cond));ss=tuple(sorted(score));ws=tuple(sorted(weight))
        used=self.scope((*cs,*ss,*ws));free=set(ds)-used
        if free:
            self.m.pay('free_scope',len(free))
            if self.kind in ('count','total'):mass*=math.prod(len(ds[v]) for v in free)
            ds={v:d for v,d in ds.items() if v in used}
        if not ds:return self.adjust(self.one(),mass,offset)
        key=(tuple(sorted(ds.items())),cs,ss,ws)
        if key in self.memo:
            self.m.pay('memo_hit');self.stats['memo_hits']+=1
            return self.adjust(self.memo[key],mass,offset)
        # A component factorization is algebraic product (or additive
        # objective), with no independence guessed from samples.
        # If a factor covers all live variables it already proves connected.
        ids=(*cs,*ss,*ws)
        components=[frozenset(ds)] if any(len(e.deps[i])==len(ds) for i in ids) else self.parts(ds,ids)
        if len(components)>1:
            self.stats['component_splits']+=1;z=self.one()
            for group in components:
                self.m.pay('component')
                args=[tuple(i for i in fs if e.deps[i]<=group) for fs in (cs,ss,ws)]
                q=self.run({v:ds[v] for v in sorted(group)},*args)
                z=self.times(z,q)
                if z==self.zero():break
        else:
            # Prefer an already-singleton region; otherwise the checked
            # generated order. Interval partition is available for every
            # arithmetic carrier, ordinary cofactor for every finite carrier.
            v=min(ds,key=lambda k:(len(ds[k])!=1,self.rank[k]))
            d=ds[v]
            # Binary partitions are economic for larger arithmetic carriers;
            # every branch represents a disjoint exact region.
            if isinstance(d,range) and len(d)>3:
                n=len(d)//2;regions=[d[:n],d[n:]];self.stats['interval_splits']+=1
                z=self.zero()
                if self.kind in ('minimum','maximum'):
                    def bound(r):
                        sub=dict(ds);sub[v]=r;bs=[self.bounds.get(i,sub) for i in ss]
                        return None if any(x is None for x in bs) else (sum(x[0] for x in bs),sum(x[1] for x in bs))
                    bounds=[bound(a) for a in regions]
                    order=sorted(range(2),key=lambda j: (bounds[j] is not None, (bounds[j][1] if self.kind=='maximum' else -bounds[j][0]) if bounds[j] is not None else 0),reverse=True)
                else:bounds=[None,None];order=[0,1]
                for j in order:
                    b=bounds[j]
                    if z is not None and self.kind in ('minimum','maximum') and b is not None and (b[1]<=z if self.kind=='maximum' else b[0]>=z):
                        self.stats['bound_closures']+=1;self.m.pay('bound_close');continue
                    sub=dict(ds);sub[v]=regions[j]
                    z=self.plus(z,self.run(sub,cs,ss,ws))
                    if self.kind in ('exists','forall') and z:break
            else:
                z=self.zero();sub={k:w for k,w in ds.items() if k!=v}
                for a in d:
                    self.m.pay('cofactor');val=e.lit(a);self.stats['cofactors']+=1
                    cc=tuple(j for i in cs for j in self.clause(e.replace(i,v,val)))
                    # A constant false factor can discharge a branch before
                    # constructing the score or multiplicity residual.
                    if any(e.static(i) and not e.value(i) for i in cc):continue
                    scores=tuple(j for i in ss for j in self.score_parts(e.replace(i,v,val)))
                    ww=tuple(e.replace(i,v,val) for i in ws)
                    z=self.plus(z,self.run(sub,cc,scores,ww))
                    if self.kind in ('exists','forall') and z:break
        self.memo[key]=z
        return self.adjust(z,mass,offset)
