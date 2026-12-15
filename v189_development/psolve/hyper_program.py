"""Generate a forbidden-set denotation from universal quantification over
a chosen finite set. Sparse polynomial grounding composes with exact
hyperedge conditioning and upper-bound partitions. The checker reconstructs
all forbidden tuples and checks a covering proof, including forced exclusions.
"""
import itertools,math,collections
from . import denotation as N,proof_ir as I,terms as T,reasoning as R,program_kernel as K,residual_unified as U,transform_core as C
from fractions import Fraction

def nnf(t,neg=False):
    o=t.op;a=t.args
    if o=='not':return nnf(a[0],not neg)
    if o in ('and','or'):
        return T.Node(('or' if o=='and' else 'and') if neg else o,*[nnf(x,neg) for x in a])
    if neg and o in ('eq','ne','lt','le'):
        if o in ('eq','ne'):return T.Node('ne' if o=='eq' else 'eq',*a)
        return T.Node('le' if o=='lt' else 'lt',a[1],a[0])
    return T.Not(t) if neg else t
def dnf(t,m,p):
    m.pay('boolean_instruction')
    if t.op=='or':return dnf(t.args[0],m,p)+dnf(t.args[1],m,p)
    if t.op=='and':
        a,b=[dnf(x,m,p) for x in t.args];m.pay('boolean_distribution',len(a)*len(b));return [x+y for x in a for y in b]
    if t.op=='eq':
        for lhs,rhs in (t.args,t.args[::-1]):
            if lhs.op=='abs' and not T.free_vars(rhs):
                k=I.scalar(rhs,p,m)
                if not I.exact(k):raise U.Unsupported('inexact absolute value')
                if k<0:return []
                x=lhs.args[0]
                return [[T.Node('eq',x,T.wrap(k))],[T.Node('eq',x,T.wrap(-k))]] if k else [[T.Node('eq',x,T.wrap(0))]]
    return [[t]]

def eligible(t):
    if t.op!='maximum':return False
    q,d,s,c=t.args
    return d.op=='dom_subsets' and c.op=='forall' and c.args[1].op=='var' and c.args[1].args[0]==q.args[0]

class Ground:
    def __init__(self,t,p,m):
        self.m=m
        if not eligible(t):raise U.Unsupported('not a universal subset denotation')
        q,dom,s,c=t.args;name=q.args[0];d,k=dom.args
        if k.op!='const' or k.args[0] is not None:raise U.Unsupported('fixed cardinality restriction')
        ds=I.ground(d,p,m)
        if not isinstance(ds,range) or ds.step!=1 or not ds:raise U.Unsupported('ground integer set')
        self.ds=ds;self.n=len(ds);m.pay('ground_members',self.n);self.w=[]
        if s.op=='card' and s.args[0].op=='var' and s.args[0].args[0]==name:self.w=[1]*self.n
        elif s.op=='total' and s.args[1].op=='var' and s.args[1].args[0]==name:
            v=s.args[0].args[0]
            for a in ds:
                cond=I.scalar(T.substitute(s.args[3],v,a),p,m)
                z=I.scalar(T.substitute(s.args[2],v,a),p,m) if cond else 0
                if type(z) not in (int,Fraction) or z<0:raise U.Unsupported('nonnegative additive gain required')
                self.w.append(z)
        else:raise U.Unsupported('not additive subset score')
        names=[]
        while c.op=='forall' and c.args[1].op=='var' and c.args[1].args[0]==name:
            v=c.args[0].args[0]
            if v in names or v==name:raise U.Unsupported('shadowed binder')
            names.append(v);c=c.args[2]
        if not names or not T.free_vars(c)<=set(names):raise U.Unsupported('non-ground subset condition')
        v=T.var(T.fresh_name(T.names(t),'_ground'));clauses=dnf(nnf(c,True),m,p);self.goals=[]
        for row in clauses:
            violation=T.And(*row) if len(row)>1 else row[0]
            cond=T.substitute_many(violation,{x:v[i] for i,x in enumerate(names)})
            query=T.count(v,T.tuples(*(d for _ in names)),cond)
            g=N.Goal.lower(I.task(query,p),m);self.goals.append(g)
    def generate(self,program=None):
        edges=set();programs=[]
        if program is not None and len(program)!=len(self.goals):raise K.Invalid('grounding program count')
        for j,g in enumerate(self.goals):
            e=g.e;fs=N.conjuncts(e,g.c);ds=e.slots
            if len(g.live)<1:raise K.Invalid('ground carrier')
            slot=program[j]['slot'] if program is not None else None
            f=None
            if program is None:
                for v in g.live:
                    try:f=N.Fibre(e,v,fs);slot=v;break
                    except U.Unsupported:continue
            elif slot is not None:
                if type(slot)is not int or slot not in g.live:raise K.Invalid('grounding slot')
                f=N.Fibre(e,slot,fs)
            if f is not None:
                outer=[v for v in g.live if v!=slot]
                if math.prod(len(ds[v]) for v in outer)>self.m.cap-self.m.paid:raise U.Unsupported('ground fibre budget')
                for row in itertools.product(*(ds[v] for v in outer)):
                    self.m.pay('ground_fibre_row');pieces,_=f.pieces(dict(zip(outer,row)))
                    for a,q,n in pieces:
                        for k in range(n):
                            self.m.pay('ground_emit');mask=1<<(a+q*k-self.ds.start)
                            for x in row:mask|=1<<(x-self.ds.start)
                            edges.add(mask)
            else:
                if math.prod(len(ds[v]) for v in g.live)>self.m.cap-self.m.paid:raise U.Unsupported('ground table budget')
                fn=N.compile_expr(e,g.c,g.live)
                for row in itertools.product(*(ds[v] for v in g.live)):
                    self.m.pay('ground_table_row')
                    if fn(row):
                        mask=0
                        for x in row:mask|=1<<(x-self.ds.start)
                        edges.add(mask)
            programs.append({'slot':slot})
        mask=(1<<self.n)-1
        for h in edges:
            if h.bit_count()==1:mask&=~h
        edges=tuple(sorted(h for h in edges if h&mask==h))
        return mask,edges,programs

def condition(mask,edges,v,include,m):
    b=1<<v;mask&=~b
    if not include:return mask,tuple(h for h in edges if not h&b)
    es=[];forced=0
    # Derive all singleton effects at once; a singleton forbids selection.
    for h in edges:
        z=h&~b
        if not z:raise K.Invalid('contradictory include')
        if z&(z-1)==0:forced|=z
        else:es.append(z)
    m.pay('hyper_condition',1+len(edges)//64)
    return mask&~forced,tuple(sorted(set(h for h in es if not h&forced)))
def adjacency(n,edges):
    a=[0]*n
    for h in edges:
        if h.bit_count()==2:i,j=C.members(h);a[i]|=1<<j;a[j]|=1<<i
    return a
def weight(q,w):return sum(w[v] for v in C.members(q))
def cover(mask,a,w,m,style):
    parts=[];ub=0
    while mask:
        m.pay('conditioned_cover');v=max(C.members(mask),key=lambda v:((a[v]&mask).bit_count(),w[v],-v)) if style==0 else (mask&-mask).bit_length()-1
        q=1<<v;pool=a[v]&mask
        while pool:
            u=max(C.members(pool),key=lambda u:((a[u]&pool).bit_count(),w[u],-u));q|=1<<u;pool&=a[u]
        ub+=max(w[x] for x in C.members(q));parts.append(q);mask&=~q
    return ub,parts
def clique(q,a):return all(q&~(a[v]|1<<v)==0 for v in C.members(q))

class Search:
    def __init__(self,n,w,m):self.n=n;self.w=w;self.m=m;self.best=0;self.witness=0;self.stats=collections.Counter()
    def greedy(self,mask,edges,style):
        chosen=0
        while mask:
            self.m.pay('hyper_witness')
            if style==0:v=mask.bit_length()-1
            elif style==1:v=(mask&-mask).bit_length()-1
            else:
                a=adjacency(self.n,edges);v=min(C.members(mask),key=lambda v:((a[v]&mask).bit_count(),-self.w[v],v))
            chosen|=1<<v;mask,edges=condition(mask,edges,v,True,self.m)
        value=weight(chosen,self.w)
        if value>self.best:self.best=value;self.witness=chosen
    def run(self,mask,edges,chosen,value):
        self.m.pay('hyper_proof_state');self.stats['states']+=1
        if value>self.best:self.best=value;self.witness=chosen
        a=adjacency(self.n,edges);ub,parts=cover(mask,a,self.w,self.m,0)
        if value+ub>self.best:
            b,ps=cover(mask,a,self.w,self.m,1)
            if b<ub:ub,parts=b,ps
        if value+ub<=self.best:return ['cover',parts]
        # Candidate pivots prioritise the newly created pair relations.
        # The extreme coordinate is also a legal proposal; select it
        # if its conditional bound closes a whole inclusion branch.
        pivots=[mask.bit_length()-1,max(C.members(mask),key=lambda v:((a[v]&mask).bit_count(),self.w[v],v))]
        high=collections.Counter()
        for h in edges:
            if h.bit_count()==3:
                for v in C.members(h):high[v]+=1
        if high:pivots.append(max(C.members(mask),key=lambda v:(high[v],v)))
        v=pivots[0];best=None;inc=None
        for u in dict.fromkeys(pivots):
            r,es=condition(mask,edges,u,True,self.m);z,ps=cover(r,adjacency(self.n,es),self.w,self.m,0)
            score=z+self.w[u]
            if best is None or score<best:best=score;v=u;inc=(r,es)
            if value+score<=self.best:break
        r,es=inc;s,fs=condition(mask,edges,v,False,self.m)
        return ['split',v,self.run(r,es,chosen|1<<v,value+self.w[v]),self.run(s,fs,chosen,value)]
    def proof(self,mask,edges):
        for s in range(3):self.greedy(mask,edges,s)
        return dict(witness=self.witness,tree=self.run(mask,edges,0,0))
def verify(mask,edges,w,p,m):
    wit=p['witness']
    if type(wit)is not int or wit<0 or wit&~mask or any(wit&h==h for h in edges):raise K.Invalid('hypergraph witness')
    target=weight(wit,w);n=len(w)
    def check(node,mask,edges,value):
        m.pay('hyper_check')
        if node[0]=='cover' and len(node)==2:
            a=adjacency(n,edges);seen=0;ub=0
            for q in node[1]:
                m.pay('hyper_check_cover')
                if type(q)is not int or q<=0 or q&~mask or q&seen or not clique(q,a):raise K.Invalid('hyper cover')
                seen|=q;ub+=max(w[v] for v in C.members(q))
            if seen!=mask or value+ub>target:raise K.Invalid('hyper bound')
        elif node[0]=='split' and len(node)==4:
            v=node[1]
            if type(v)is not int or not 0<=v<n or not mask>>v&1:raise K.Invalid('hyper split')
            a,b=condition(mask,edges,v,True,m);check(node[2],a,b,value+w[v]);a,b=condition(mask,edges,v,False,m);check(node[3],a,b,value)
        else:raise K.Invalid('hyper proof node')
    check(p['tree'],mask,edges,0);return target
