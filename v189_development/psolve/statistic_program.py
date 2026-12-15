"""Exact recurrence and dual certificates over generated finite statistics.
Repeated relative local relations share tables; residual transitions and
bounds are independent of target vector and shared across all such states.
"""
import math,collections,itertools
from fractions import Fraction
from . import denotation as N,state_transform as D,transform_core as C,residual_unified as U,program_kernel as K

class Compile(D.Compile):
    def __init__(self,e):
        super().__init__(e);self.cache={};self.hits=0;self.tables=0
    def table(self,i):
        e=self.e;scope=tuple(sorted(e.deps[i]));rank={v:k for k,v in enumerate(scope)};ds=[e.slots[v] for v in scope];memo={}
        def shape(j):
            if j in memo:return memo[j]
            self.e.m.pay('relative_instruction');o,a=e.nodes[j]
            if o=='lit':z=(o,e.literal_key(e.value(j)))
            elif o=='slot':z=(o,rank[a])
            else:z=(o,tuple(shape(x) for x in a))
            memo[j]=z;return z
        # preserve exact domain type (including bool/int) in identity.
        key=(shape(i),tuple(('range',d.start,d.stop,d.step) if isinstance(d,range) else tuple(e.literal_key(x) for x in d) for d in ds))
        if key in self.cache:self.hits+=1;return scope,self.cache[key]
        n=math.prod(len(d) for d in ds)
        if n>e.m.cap-e.m.paid:raise U.Unsupported('local table budget')
        fn=N.compile_expr(e,i,scope);out=[]
        for row in itertools.product(*ds):e.m.pay('statistic_table_row');out.append((row,fn(row)))
        self.cache[key]=out;self.tables+=1;return scope,out
    def coefficients(self,terms):
        const=0;rs={}
        for i,k in terms:
            scope,rows=self.table(i)
            if len(scope)>1 or not all(C.exact(v) for _,v in rows):raise U.Unsupported('nonexact statistic')
            if not scope:const+=k*rows[0][1]
            else:
                v=scope[0];s=rs.setdefault(v,[0]*len(self.ds[v]))
                for j,(_,z) in enumerate(rows):s[j]+=k*z
        return const,rs
    def build(self,c,s,kind):
        e=self.e;n=len(self.ds);sizes=[len(d) for d in self.ds];adj=[{} for _ in sizes];counters=[];offset=0;score={}
        for k in sizes:e.m.pay('mask_cells',k)
        masks=[(1<<k)-1 for k in sizes]
        for i in N.conjuncts(e,c):
            dep=sorted(e.deps[i])
            if len(dep)<=2:
                scope,rows=self.table(i)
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
                z,b=self.coefficients(self.separate(a[0])+[(j,-k) for j,k in self.separate(a[1])]);counters.append((o,-z,b))
        if s is not None:offset,score=self.coefficients(self.separate(s))
        return dict(masks=masks,adj=adj,counters=counters,score=score,offset=offset,kind=kind,sizes=sizes)

def dual(p,terms,m):
    """Check a nonnegative sum of upper inequalities, allowing either sign
    of equalities. The sum's exact product-domain minimum proves emptiness."""
    if not terms:raise K.Invalid('empty dual')
    b={};rhs=0;strict=False
    for ix,direction in terms:
        m.pay('dual_term')
        if type(ix)is not int or not 0<=ix<len(p['counters']) or direction not in (-1,1):raise K.Invalid('dual instruction')
        o,t,c=p['counters'][ix]
        if o not in ('eq','le','lt') or (direction==-1 and o!='eq'):raise K.Invalid('invalid inequality orientation')
        rhs+=direction*t;strict|=o=='lt'
        for v,a in c.items():
            z=b.setdefault(v,[0]*len(a))
            for k,x in enumerate(a):m.pay('dual_coefficient');z[k]+=direction*x
    lower=0
    for v,mask in enumerate(p['masks']):
        if not mask:return True
        if v in b:lower+=min(b[v][k] for k in C.members(mask))
    return lower>rhs or strict and lower==rhs
def discover_dual(p,m):
    ts=[(i,1) for i,(o,t,b) in enumerate(p['counters']) if o in ('le','lt','eq')]
    groups=collections.defaultdict(list)
    for i,d in ts:groups[tuple(sorted(p['counters'][i][2]))].append((i,d))
    # Candidate linear combinations are synthesized from incidence support.
    candidates=[ts,*groups.values()]
    rev=[(i,-1) if p['counters'][i][0]=='eq' else (i,1) for i,d in ts]
    if rev!=ts:candidates.append(rev)
    for t in candidates:
        if len(t)>1 and dual(p,t,m):return [list(x) for x in t]
    return None

def check_witness(p,w,m):
    if len(w)!=len(p['masks']):raise K.Invalid('witness arity')
    for v,k in enumerate(w):
        m.pay('witness_coordinate')
        if type(k)is not int or not 0<=k<p['sizes'][v] or not p['masks'][v]>>k&1:raise K.Invalid('witness value')
        for j,r in p['adj'][v].items():
            if j<v and not r[k]>>w[j]&1:raise K.Invalid('witness relation')
    for o,t,b in p['counters']:
        m.pay('witness_counter');z=sum(a[w[v]] for v,a in b.items())
        if not {'eq':z==t,'ne':z!=t,'le':z<=t,'lt':z<t}[o]:raise K.Invalid('witness statistic')
    return True

class Machine(D.Machine):
    def __init__(self,p,m,seq):
        super().__init__(p,m,seq);self.edge_cache={};self.region_cache={};self.witness=None;self.path=[]
    def region(self,k,masks):
        key=(k,masks)
        if key in self.region_cache:return self.region_cache[key]
        self.m.pay('region_summary');bs=[]
        for future in self.future[k]:
            lo=hi=0
            for ix,vals in future:
                a=masks[ix];kk=(k+ix,id(vals),a)
                if kk not in self.bounds:
                    self.m.pay('statistic_bound');z=[vals[i] for i in C.members(a)];self.bounds[kk]=(min(z),max(z))
                l,h=self.bounds[kk];lo+=l;hi+=h
            bs.append((lo,hi))
        self.region_cache[key]=bs;return bs
    def possible(self,k,masks,targets):
        for (o,_,_),t,(lo,hi) in zip(self.p['counters'],targets,self.region(k,masks)):
            if o=='eq' and not lo<=t<=hi or o=='le' and lo>t or o=='lt' and lo>=t or o=='ne' and lo==hi==t:return False
        return True
    def edges(self,k,masks):
        key=(k,masks)
        if key in self.edge_cache:return self.edge_cache[key]
        out=[];v=self.seq[k];score=self.p['score'].get(v)
        for b in C.members(masks[0]):
            self.m.pay('frontier_transition');rest=list(masks[1:])
            for a,js in self.trans[k]:
                self.m.pay('frontier_intersection');mask=a[b]
                for j in js:rest[j]&=mask
            if not all(rest):continue
            tt=tuple(a[b] if a is not None else 0 for a in self.coeff[k])
            out.append((b,tuple(rest),tt,score[b] if score is not None else 0))
        self.edge_cache[key]=out;return out
    def go(self,k,masks,targets):
        if not all(masks):return self.zero()
        key=(k,masks,targets);self.stats['requests']+=1
        if key in self.memo:self.stats['merged']+=1;return self.memo[key]
        self.m.pay('statistic_state')
        if not self.possible(k,masks,targets):self.memo[key]=self.zero();return self.zero()
        if not masks:
            if self.kind in ('exists','forall'):
                self.witness=[0]*len(self.seq)
                for v,b in zip(self.seq,self.path):self.witness[v]=b
            return self.one()
        self.stats['states']+=1;z=self.zero()
        for b,rest,offset,score in self.edges(k,masks):
            self.m.pay('statistic_transition');tt=tuple(t-a for t,a in zip(targets,offset));self.path.append(b)
            x=self.adjust(self.go(k+1,rest,tt),score);self.path.pop();z=self.plus(z,x)
            if self.kind in ('exists','forall') and z:break
        self.memo[key]=z;return z
    def run(self):
        v,s=super().run();s.update(frontier_regions=len(self.edge_cache),region_summaries=len(self.region_cache));return v,s
