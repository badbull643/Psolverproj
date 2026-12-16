"""V198: goal-directed finite construction by checked conditional composition.
No new primitive or certificate. Partial validity masks are proposal data;
only the inherited V185 checker certifies full original obligations.
"""
import collections,itertools
from . import growth as G,open_growth as O,interface_search as I,construct_unified as C,mission as M
from . import residual_unified as U

# Explicit finite search limits, not completeness claims.
DEPTH=4
GUARD_BRANCHES=4
TREE_SLICE=1800
LAYER_TRIALS=320
BATCH=24
WITNESS_PAIRS=12
MAX_NODES=256

class TreeStop(Exception):pass

class Repair:
    def __init__(self,d,m,catalogue=None,enabled=True):
        self.d=d;self.m=m;self.enabled=enabled;self.stats=collections.Counter();self.events=[]
        self.ty,self.rows,self.out,self.accept,self.obs,self.loss=C.context(d,m.cap-m.paid)
        self.n=len(self.rows);self.full=(1<<self.n)-1
        m.pay('repair_context_rows',self.n)
        self.columns=tuple(tuple(r[i] for r in self.rows) for i in range(len(self.ty)))
        self.defs=O.validate_catalogue(catalogue or O.empty())
        for q in self.defs.values():m.pay('repair_definition_nodes',G.count_nodes(q['body']))
        self.pool={t:[] for t in G.TYPE};self.seen={t:set() for t in G.TYPE}
        self.memo={};self.masks={};self.values={};self.hit=None;self.generation=0;self.best=None;self.best_score=None
        if self.obs is None:
            t=M.contract(d)
            self.fn=G.finite_bool(G.R.decode(t['condition']),tuple('x'+str(i) for i in range(len(self.ty)))+('result',))
            self.envs=tuple(G.env_of(r) for r in self.rows)
    def event(self,name,**extra):
        self.stats[name]+=1
        if len(self.events)<256:self.events.append(dict(event=name,paid=self.m.paid,**extra))
    def bits(self,vals):
        return sum(1<<i for i,v in enumerate(vals) if v)
    def validity(self,v):
        self.m.pay('repair_contract_rows',self.n)
        if self.obs is not None:
            a,b,c=self.obs
            return self.bits((not x or y) and (not(y or z) or w) for x,y,z,w in zip(a,v,b,c))
        vals=tuple(self.fn(dict(e,result=x)) for e,x in zip(self.envs,v))
        if any(type(x) is not bool for x in vals):raise G.Invalid('nonboolean contract')
        return self.bits(vals)
    def score(self,v,mask):
        if self.obs is None:return self.n-mask.bit_count()
        a,_,c=self.obs
        return self.n-mask.bit_count()+int(not any(y and w and not x for x,y,w in zip(a,v,c)))+int(not any(w and not x and not y for x,y,w in zip(a,v,c)))
    def add(self,t,e,v,source):
        self.m.pay('repair_register')
        if v in self.seen[t]:return
        if G.count_nodes(e)>MAX_NODES:return
        self.seen[t].add(v);self.pool[t].append((e,v));self.values[e]=v
        self.event('registered',sort=t,source=source)
        if t==self.out:
            mask=self.validity(v);self.masks[e]=mask
            score=self.score(v,mask)
            if self.best_score is None or score<self.best_score:
                self.best=e;self.best_score=score
                self.event('partial_obligation',loss=score,missing_mask=hex(self.full^mask),program=e)
            if score==0:self.hit=e
    def eval(self,e,source):
        t=G.infer(e,self.ty,self.defs)
        # Charge vector execution per expanded primitive per row; exact
        # row-target evaluations and bitset scans are separately charged.
        if e in self.values:return
        if e[0]=='op' and all(x in self.values for x in e[2:]):
            self.m.pay('repair_vector_rows',self.n)
            v=G.vector_op(e[1],tuple(self.values[x] for x in e[2:]))
        else:
            self.m.pay('repair_vector_rows',self.n*max(1,O.primitive_cost(e,self.defs)))
            v=O.vector(e,self.columns,self.n,self.defs)
        self.add(t,e,v,source)
    def seed(self):
        for i,t in enumerate(self.ty):
            self.add(t,('arg',i),self.columns[i],'argument')
            if self.hit:return
        for t,v in O.SEEDS:
            self.add(t,('const',t,v),(v,)*self.n,'core_literal')
            if self.hit:return
        # Real V184 syntax harvesting, no unbound result treated as input.
        def harvest(u):
            self.m.pay('repair_syntax')
            cs=() if u.op in ('const','var') else tuple(harvest(x) if isinstance(x,G.T.Node) else None for x in u.args)
            e=O.compile_node(u,self.ty,cs)
            if e is not None and not self.hit:self.eval(e,'literal_subterm')
            return e
        for k in ('condition',) if self.obs is None else ('antecedent','alternative','conclusion'):
            harvest(G.R.decode(self.d[k]))
            if self.hit:return
        # Frozen named definitions are proposals, not asserted contracts.
        # Try all type-compatible bindings of current literal argument leaves.
        for name,z in self.defs.items():
            pools=[[(e,v) for e,v in self.pool[t] if e[0]=='arg'] for t in z['inputs']]
            for args in itertools.product(*pools):
                self.m.pay('repair_library_probe')
                self.eval(('call',name,*(e for e,v in args)),'named_invocation')
                if self.hit:return
    def streams(self):
        # Round-robin primitive productions on the snapshot. Conditional
        # productions are included; the separate decomposition uses the
        # same conditionals driven by unsatisfied obligations.
        snap={t:tuple(es) for t,es in self.pool.items()}
        def stream(name,ins,kind="op"):
            for args in itertools.product(*(snap[t] for t in ins)):
                self.m.pay('repair_enumeration')
                es=tuple(x[0] for x in args)
                if kind=='op' and name in G.COMMUTATIVE and G.canon(es[0])>G.canon(es[1]):continue
                yield (kind,name,*es)
        rules=[(name,stream(name,ins)) for name,(ins,t) in G.PRIMITIVES.items() if name not in ('if_i','if_b')]
        rules.extend((name,stream(name,tuple(z['inputs']),'call')) for name,z in self.defs.items())
        return collections.deque(rules)
    def conditional(self,p,l,r,t):
        """Find a conditional expression using existing typed primitives.
        Scalar conditional signature is declared in the old grammar.
        For a product, enumerate a constructor/projection factorization;
        the resulting concrete composed expression must pass final replay.
        No new conditional-pair primitive, no target-specific wrapper.
        """
        direct=[name for name,(ins,out) in G.PRIMITIVES.items() if ins==('bool',t,t) and out==t and name in ('if_i','if_b')]
        if direct:return ('op',direct[0],p,l,r)
        for ctor,(ins,out) in G.PRIMITIVES.items():
            if out!=t or len(ins)<2 or t in ins:continue
            projections=[tuple(k for k,(ii,oo) in G.PRIMITIVES.items() if ii==(t,) and oo==c) for c in ins]
            for fs in itertools.product(*projections):
                self.m.pay('repair_product_template')
                if len(set(fs))!=len(fs):continue
                cs=tuple(self.conditional(p,('op',f,l),('op',f,r),c) for f,c in zip(fs,ins))
                if all(x is not None for x in cs):return ('op',ctor,*cs)
        return None
    def choose_tree(self,masks):
        """Failure-to-obligation recursion on original grid subsets.
        No label or concrete task identity influences exploration.
        """
        leaves=sorted(masks,key=lambda e:(O.primitive_cost(e,self.defs),G.count_nodes(e),G.canon(e)))
        guards=[];seen=set()
        for e,v in self.pool['bool']:
            g=self.bits(v)
            if g in (0,self.full) or g in seen or (self.full^g) in seen:continue
            seen.add(g);guards.append((e,g))
        union=0
        for e in leaves:union|=masks[e]
        if union!=self.full:
            self.event('missing_leaf',missing_mask=hex(self.full^union));return None
        cache={};scores={};start=self.m.paid
        def tick(k,n=1):
            if self.m.paid-start+n>TREE_SLICE:raise TreeStop()
            self.m.pay(k,n)
        def cover(s):
            if s not in scores:
                tick('repair_leaf_scan',len(leaves))
                scores[s]=max(((masks[e]&s).bit_count(),-i,e) for i,e in enumerate(leaves))
            return scores[s]
        def go(s,depth):
            tick('repair_obligation')
            if (s,depth) in cache:return cache[s,depth]
            k,_,e=cover(s)
            if k==s.bit_count():return e
            if not depth:return None
            opts=[]
            for guard,g in guards:
                tick('repair_guard_scan')
                a,b=s&g,s&~g
                if not a or not b:continue
                ka,_,_=cover(a);kb,_,_=cover(b)
                rank=(s.bit_count()-ka-kb,max(a.bit_count()-ka,b.bit_count()-kb),O.primitive_cost(guard,self.defs),G.canon(guard))
                opts.append((rank,guard,a,b))
            for _,guard,a,b in sorted(opts,key=lambda z:z[0])[:GUARD_BRANCHES]:
                self.event('split_obligation',active=hex(s),left=hex(a),right=hex(b),guard=guard,remaining_depth=depth)
                l=go(a,depth-1)
                if l is None:continue
                r=go(b,depth-1)
                if r is None:continue
                p=self.conditional(guard,l,r,self.out)
                if p is not None and G.count_nodes(p)<=MAX_NODES:
                    cache[s,depth]=p;return p
            cache[s,depth]=None;return None
        try:return go(self.full,DEPTH)
        except TreeStop:
            self.event('tree_trial_exhausted');return None
    def repair(self):
        if not self.enabled or not self.pool[self.out]:return
        self.event('repair_attempt')
        if self.obs is None:
            programs=[self.masks]
        else:
            # Both existential strictness obligations made explicit. Search
            # bounded ordered pairs of distinct middle witnesses, not targets
            # supplied by the caller. Other middle rows remain unconstrained.
            a,_,c=self.obs;gap=[i for i,(x,z) in enumerate(zip(a,c)) if z and not x]
            programs=[]
            for u,v in itertools.islice(itertools.permutations(gap,2),WITNESS_PAIRS):
                self.m.pay('repair_strict_witness')
                self.event('strict_witness_obligation',include=u,exclude=v)
                masks={}
                for e,col in self.pool[self.out]:
                    self.m.pay('repair_strict_leaf')
                    mask=self.masks[e]
                    if not col[u]:mask&=~(1<<u)
                    if col[v]:mask&=~(1<<v)
                    masks[e]=mask
                programs.append(masks)
        for masks in programs:
            p=self.choose_tree(masks)
            if p is None:continue
            # No synthesized split is authority; evaluate actual composed
            # program, then original verifier below independently replays.
            self.eval(p,'conditional_composition')
            if self.hit:
                self.event('checked_composition',program=self.hit);return
            self.event('composition_rejected',program=p)
    def run(self):
        if self.obs is not None:
            class Proxy:
                def __init__(self,m):self.m=m
                def charge(self,k,n=1):self.m.pay('repair_'+k,n)
            bad=I.global_obstruction(self.obs,Proxy(self.m))
            if bad:return dict(kind='construction_obstruction_v185',task_digest=M.digest(self.d),obstruction=bad)
        self.seed()
        if not self.hit:self.repair()
        for layer in range(2):
            if self.hit:break
            streams=self.streams();trials=0
            while streams and trials<LAYER_TRIALS and not self.hit:
                name,s=streams.popleft();p=next(s,None)
                if p is None:continue
                streams.append((name,s));trials+=1
                self.eval(p,'typed_enumeration')
                if not self.hit and trials%BATCH==0:self.repair()
            if not self.hit:self.repair()
        if not self.hit:return None
        p=self.hit;names=O.used_names(p,self.defs)
        definitions=[v for k,v in self.defs.items() if k in names]
        # Name the newly constructed expression via existing V184 content
        # identity and a completely ordinary V185 certificate.
        if p[0]=='call' and p[2:]==tuple(('arg',i) for i in range(len(self.ty))):
            name=p[1]
        else:
            name=O.identity(self.ty,self.out,p)
            if name not in names:
                definitions.append(dict(name=name,inputs=self.ty,output=self.out,body=p))
            p=('call',name,*(('arg',i) for i in range(len(self.ty))))
        defs=O.validate_catalogue(dict(kind='v184_definitions',entries=definitions))
        return dict(kind='construction_v185',task_digest=M.digest(self.d),program=p,definitions=definitions,rows=self.n,expanded_cost=O.primitive_cost(p,defs))
def solve(d,m,catalogue=None,enabled=True):
    r=None;cert=None;reason='unresolved';start=m.paid
    try:
        r=Repair(d,m,catalogue,enabled);cert=r.run()
        if cert:
            # Charge replay: finite checker scans every row and expanded
            # primitive. Original verifier is unchanged.
            m.pay('repair_replay_rows',r.n*(1+cert.get('expanded_cost',0)))
            C.verify(d,cert);reason='checked construction'
    except (U.Stop,G.SearchStop,G.Invalid,ValueError,ArithmeticError,TypeError,KeyError,IndexError,RecursionError) as ex:
        cert=None;reason=str(ex)
    return dict(certificate=cert,reason=reason,paid=m.paid-start,stats=dict(r.stats) if r else {},events=r.events if r else [],best_loss=r.best_score if r else None,best_program=r.best if r else None)
