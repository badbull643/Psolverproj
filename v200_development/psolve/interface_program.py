"""V200: dependent mathematical subtasks with exact boundary values.

A partial task denotes an aggregate over a subset of the coordinates,
indexed by the values on the interface to the rest and, when proved,
the globally used distinct-value resource. Combining child tables
preserves all crossing constraints. Proposal chooses only partition
structure; the verifier reconstructs interfaces and all table entries.
"""
import collections,itertools,json,math
from . import denotation as N,statistic_program as S,proof_ir as I,program_kernel as K,hyper_program as H,residual_unified as U,transform_core as C,terms as T
Invalid=K.Invalid
KINDS=('count','total','exists','minimum','maximum')
def members(mask):return tuple(C.members(mask))
def scope(t):
    return t.op in KINDS and t.args[1].op in ('dom_subsets','dom_permutations','dom_sequences','dom_functions','dom_colourings','dom_tuples') and (t.args[1].op!='dom_tuples' or len(t.args[1].args)>=3)
def frozen(p,domains,m):
    """Remove only proved pure all-different factors; retain every extra relation.
    Resource bit indices are meaningful only on identical injective carriers.
    """
    n=len(p['sizes']);sizes=p['sizes'];adj=p['adj'];kind=p['kind']
    if kind not in KINDS or p['counters'] or not n or n>256:raise U.Unsupported('nonlocal counters or carrier scope')
    if any(type(x) is not int or x<1 for x in sizes):raise U.Unsupported('unsupported carrier')
    if type(p['offset']) is not int or any(type(x) is not int for row in p['score'].values() for x in row):raise U.Unsupported('integer additive score required')
    if kind in ('count','exists') and (p['offset'] or p['score']):raise Invalid('unexpected count score')
    resource=0
    if domains is not None and n>2 and len(set(sizes))==1 and n<=sizes[0]<=64:
        q=sizes[0]
        # Type-preserving identity and uniqueness, not just equal cardinality.
        from .lazy_symbolic import Expr
        a=tuple(Expr.literal_key(x) for x in domains[0])
        m.pay('interface_carrier_identity',n*q)
        if len(set(a))==q and all(tuple(Expr.literal_key(x) for x in d)==a for d in domains):
            yes=True
            for i in range(n):
                for j in range(i+1,n):
                    m.pay('interface_distinct_premise')
                    r=adj[i].get(j)
                    if r is None or any(mask>>k&1 for k,mask in enumerate(r)):yes=False;break
                if not yes:break
            if yes:resource=q
    edges=[]
    for i in range(n):
        for j,r in sorted(adj[i].items()):
            if i>=j:continue
            m.pay('interface_factor',1+len(r))
            if len(r)!=sizes[i] or any(type(x) is not int or not 0<=x<1<<sizes[j] for x in r):raise Invalid('relation shape')
            if all(x==(1<<sizes[j])-1 for x in r):continue
            if resource and all(mask==((1<<resource)-1)^(1<<k) for k,mask in enumerate(r)):continue
            edges.append([i,j,list(r)])
    return dict(kind=kind,sizes=list(sizes),masks=list(p['masks']),scores=[list(p['score'].get(i,[0]*sizes[i])) for i in range(n)],offset=p['offset'],resource=resource,edges=edges)
def compile(t,p,m,grounding=None):
    if not scope(t):raise U.Unsupported('not a dependent finite aggregate')
    if H.eligible(t):
        h=H.Ground(t,p,m);mask,edges,gs=h.generate(grounding)
        return from_ground(mask,edges,h.w,m),gs
    if grounding is not None:raise Invalid('foreign grounding')
    g=N.Goal.lower(I.task(t,p),m)
    if g.weights or g.live!=tuple(range(len(g.e.slots))):raise U.Unsupported('not unweighted full coordinates')
    if not g.live or len(g.live)>256 or any(len(d)>256 for d in g.e.slots):raise U.Unsupported('bounded interface carrier')
    p0=S.Compile(g.e).build(g.c,g.s,g.kind)
    return frozen(p0,g.e.slots,m),None
def from_ground(mask,edges,w,m):
    n=len(w)
    if not n or n>256:raise U.Unsupported('grounded carrier size')
    adj=[{} for _ in range(n)]
    for e in edges:
        m.pay('interface_ground_factor')
        if e.bit_count()!=2:raise U.Unsupported('not pairwise grounded constraints')
        i,j=members(e);adj[i][j]=adj[j][i]=[3,1]
    p=dict(kind='maximum',sizes=[2]*n,masks=[3 if mask>>i&1 else 1 for i in range(n)],adj=adj,counters=[],score={i:[0,x] for i,x in enumerate(w)},offset=0)
    return frozen(p,None,m)
def wire(model):
    return json.dumps(model,sort_keys=True,separators=(',',':'))

class Model:
    def __init__(self,model,m):
        self.m=model;self.kind=model['kind'];self.alg=K.Algebra(self.kind);self.sizes=model['sizes'];self.n=len(self.sizes)
        self.full=(1<<self.n)-1;self.masks=model['masks'];self.scores=model['scores'];self.offset=model['offset'];self.q=model['resource']
        if self.kind not in KINDS or not 0<self.n<=256 or any(type(s) is not int or not 1<=s<=256 for s in self.sizes):raise Invalid('invalid model')
        if len(self.masks)!=self.n or len(self.scores)!=self.n or any(type(a) is not int or not 0<=a<1<<s or len(z)!=s or any(type(x) is not int for x in z) for a,s,z in zip(self.masks,self.sizes,self.scores)):raise Invalid('invalid domain or score')
        if type(self.q) is not int or self.q and not self.n<=self.q<=64 or self.q and any(s!=self.q for s in self.sizes):raise Invalid('invalid resource')
        self.adj=[{} for _ in self.sizes];self.adjmask=[0]*self.n;self.bounds={}
        for i,j,r in model['edges']:
            if type(i) is not int or type(j) is not int or not 0<=i<j<self.n or j in self.adj[i] or len(r)!=self.sizes[i] or any(type(x) is not int or not 0<=x<1<<self.sizes[j] for x in r):raise Invalid('invalid relation')
            self.adj[i][j]=tuple(r)
            self.adj[j][i]=tuple(sum(1<<u for u,z in enumerate(r) if z>>v&1) for v in range(self.sizes[j]))
            self.adjmask[i]|=1<<j;self.adjmask[j]|=1<<i
        m.pay('interface_model',1+self.n+sum(len(x) for x in self.adj))
    def boundary(self,s,m):
        if type(s) is not int or not 0<s<=self.full:raise Invalid('invalid subset')
        if s not in self.bounds:
            m.pay('interface_boundary',1+s.bit_count())
            self.bounds[s]=tuple(i for i in members(s) if self.adjmask[i]&~s)
        return self.bounds[s]
    def split(self,s,m,recursive=True):
        vs=members(s)
        if len(vs)<2:raise Invalid('singleton has no split')
        if not recursive:return 1<<vs[0],s^(1<<vs[0])
        # Discover genuinely independent local components before separating a
        # connected graph. The distinct-value resource is STILL passed between
        # components, never silently treated as independent.
        remaining=s;parts=[]
        while remaining:
            f=remaining&-remaining;a=f
            while f:
                m.pay('interface_component',1+f.bit_count())
                b=0
                for v in members(f):b|=self.adjmask[v]&remaining
                f=b&~a;a|=f
            parts.append(a);remaining&=~a
        choices=set()
        if len(parts)>1:
            a=0
            for p in sorted(parts,key=lambda x:(-x.bit_count(),x)):
                if a.bit_count() <= (s^a).bit_count() and a|p!=s:a|=p
            if a and a!=s:choices.add(a)
        # Balanced structural partition: lexical and two incidence traversals.
        def walk(start):
            seen={start};seq=[start]
            for v in seq:
                for u in members(self.adjmask[v]&s):
                    if u not in seen:seen.add(u);seq.append(u)
            seq.extend(v for v in vs if v not in seen);return seq
        seqs=[vs,walk(vs[0]),walk(vs[-1])]
        for seq in seqs:
            for k in set((len(vs)//2,max(1,len(vs)//3),min(len(vs)-1,2*len(vs)//3))):
                a=sum(1<<v for v in seq[:k])
                if a and a!=s:choices.add(a)
        def prior(a):
            b=s^a;m.pay('interface_partition_prior')
            ba=self.boundary(a,m);bb=self.boundary(b,m)
            w=sum(math.log2(self.sizes[v]) for v in ba+bb)
            # Favor a balanced interface, not a known answer or graph family.
            return (w+abs(a.bit_count()-b.bit_count())/2,max(a.bit_count(),b.bit_count()),a)
        a=min(choices,key=prior);return a,s^a
    def key(self,s,used,values):return (used if self.q and s!=self.full else 0,values)
    def leaf(self,s,m):
        vs=members(s)
        if len(vs)!=1:raise Invalid('nonterminal leaf')
        v=vs[0];bound=self.boundary(s,m);out={}
        for x in members(self.masks[v]):
            m.pay('interface_terminal_row')
            k=self.key(s,1<<x,(x,) if bound else ())
            z=self.alg.weight(self.scores[v][x]) if self.kind in ('total','minimum','maximum') else self.alg.one
            out[k]=self.alg.plus(out[k],z) if k in out else z
        return out
    def join(self,s,l,r,left,right,m,stats=None,resource_checked=False):
        if not l or not r or l&r or l|r!=s:raise Invalid('nonpartitioned dependent proof')
        # At a full pool, disjointness of two fixed-cardinality used sets
        # is equivalent to exact complement. Each compatible block is an
        # exhaustive disjoint sub-obligation; run the SAME join on its rows.
        if self.q and s==self.full and self.n==self.q and not resource_checked:
            lg=collections.defaultdict(dict);rg0=collections.defaultdict(dict)
            for k,z in left.items():
                m.pay('interface_resource_block');lg[k[0]][k]=z
            for k,z in right.items():
                m.pay('interface_resource_block');rg0[k[0]][k]=z
            total={};full=(1<<self.q)-1
            for used,ls in lg.items():
                m.pay('interface_resource_block_match');rs=rg0.get(full^used)
                if rs is None:continue
                part=self.join(s,l,r,ls,rs,m,stats,True)
                if part:
                    k=(0,());z=part[k];total[k]=self.alg.plus(total[k],z) if k in total else z
                    if self.kind=='exists':break
            if stats is not None:stats['resource_blocks']+=len(lg)
            return total
        b=self.boundary(s,m);lb=self.boundary(l,m);rb=self.boundary(r,m)
        lp={v:i for i,v in enumerate(lb)};rp={v:i for i,v in enumerate(rb)}
        cross=[(lp[u],rp[v],rel) for u in lb for v,rel in self.adj[u].items() if r>>v&1]
        m.pay('interface_crossing',1+len(cross))
        # Inverted relation indices: bitsets exactly identify compatible
        # right rows. The certificate never contains guessed interface rows.
        rows=list(right.items());allrows=(1<<len(rows))-1
        charge=1+len(rows)//1024
        byvalue=[collections.defaultdict(int) for _ in rb];byresource=collections.defaultdict(int);rg=collections.defaultdict(int)
        for i,((used,vals),z) in enumerate(rows):
            m.pay('interface_index_row',1+len(vals)//8)
            bit=1<<i
            for j,x in enumerate(vals):byvalue[j][x]|=bit
            if self.q and not resource_checked:
                for j in members(used):byresource[j]|=bit
            if s==self.full:rg[z]|=bit
        # Aggregate a closed join via compatible weight classes instead of
        # enumerating duplicate contribution pairs. This applies to all kinds.
        ranked=sorted(rg,reverse=self.kind=='maximum') if self.kind in ('minimum','maximum') else ()
        relcache={};resource_cache={};summary_cache={};out={};root=s==self.full
        right_proj=tuple(rp[v] for v in b if v in rp)
        mergeplan=[(0,lp[v]) if v in lp else (1,rp[v]) for v in b]
        for (used,vals),z in left.items():
            m.pay('interface_left_row')
            ok=allrows
            if self.q and not resource_checked:
                if used not in resource_cache:
                    bad=0
                    for u in members(used):
                        m.pay('interface_resource_intersect',charge);bad|=byresource[u]
                    resource_cache[used]=allrows&~bad
                ok&=resource_cache[used]
            for i,j,rel in cross:
                if not ok:break
                a=rel[vals[i]];k=(j,a)
                if k not in relcache:
                    bits=0
                    for x in members(a):
                        m.pay('interface_relation_index',charge);bits|=byvalue[j][x]
                    relcache[k]=bits
                m.pay('interface_relation_intersect',charge);ok&=relcache[k]
            if not ok:continue
            if root:
                value=None
                if self.kind in ('minimum','maximum'):
                    for x in ranked:
                        m.pay('interface_closed_class',charge)
                        if ok&rg[x]:value=x;break
                elif self.kind=='exists':
                    value=1
                elif len(rg)<ok.bit_count():
                    for x,mask in rg.items():
                        m.pay('interface_closed_class',charge);n=(mask&ok).bit_count()
                        if n:
                            w=(n*x[0],n*x[1]) if self.kind=='total' else n*x
                            value=w if value is None else self.alg.plus(value,w)
                else:
                    for ix in members(ok):
                        m.pay('interface_join_row');w=rows[ix][1];value=w if value is None else self.alg.plus(value,w)
                if value is None:raise Invalid('inconsistent compatible row')
                w=self.alg.times(z,value) if self.kind!='exists' else 1;k=(0,())
                out[k]=self.alg.plus(out[k],w) if k in out else w
                if self.kind=='exists':return out
            else:
                # Exact compatible-row projection is a dependent subtask in
                # its own right: same bitset means precisely the same rows.
                # Forget right-only boundary coordinates ONCE and share the
                # resulting marginal across all left contexts.
                if ok not in summary_cache:
                    projected={}
                    for ix in members(ok):
                        m.pay('interface_projection_row')
                        (ru,rv),w=rows[ix]
                        k=(ru,tuple(rv[i] for i in right_proj))
                        projected[k]=self.alg.plus(projected[k],w) if k in projected else w
                    summary_cache[ok]=projected
                else:
                    m.pay('interface_summary_reuse')
                    if stats is not None:stats['summary_reuse']+=1
                for (ru,rvals),w0 in summary_cache[ok].items():
                    m.pay('interface_join_row')
                    rr=iter(rvals)
                    # Parent boundary is exactly the ordered interleaving of
                    # its two child projections, not an arbitrary join key.
                    k=self.key(s,used|ru,tuple(vals[pos] if side==0 else next(rr) for side,pos in mergeplan))
                    w=self.alg.times(z,w0)
                    out[k]=self.alg.plus(out[k],w) if k in out else w
        if stats is not None:
            stats['joins']+=1;stats['crossing_relations']+=len(cross);stats['peak_rows']=max(stats['peak_rows'],len(out),len(left),len(right));stats['interface_rows']+=len(out);stats['resource_links']+=bool(self.q)
        return out
    def answer(self,table):
        if set(table)-{(0,())}:raise Invalid('unclosed boundary')
        z=table.get((0,()))
        if z is not None and self.kind in ('minimum','maximum','total'):z=self.alg.times(z,self.alg.weight(self.offset))
        return self.alg.answer(z)
