"""Synthesize a monotone preferred-value carrier and its optimum proof.
The checker independently checks the proposed proof tree; discovery order,
clique formation, learned offset templates and incumbents are untrusted.
"""
import math,collections
from . import transform_core as C,residual_unified as U,program_kernel as K
from fractions import Fraction

def construct(e,c,s,kind):
    if kind not in ('maximum','minimum') or s is None:raise U.Unsupported('no order objective')
    # No special subset/graph input syntax: finite binary value domains.
    if not all(len(d)==2 for d in e.slots):raise U.Unsupported('not binary preference carrier')
    n=len(e.slots);sign=1 if kind=='maximum' else -1
    values=[list(d) for d in e.slots];score=[[0,0] for _ in range(n)];offset=0
    for i in C.scores(e,s):
        dep=e.deps[i]
        if len(dep)>1:raise U.Unsupported('nonseparable objective')
        scope,rows=C.table(e,i,values)
        if not all(type(v) in (int,Fraction) for _,v in rows):raise U.Unsupported('nonexact objective')
        if not scope:offset+=sign*rows[0][1]
        else:
            v=scope[0]
            for a,(_,z) in enumerate(rows):score[v][a]+=sign*z
    gain=[]
    for v,(a,b) in enumerate(score):
        if b<a:values[v].reverse();a,b=b,a
        offset+=a;gain.append(b-a)
    # A false row must stay false under preference increases. Generate all
    # minimal forbidden literal sets, check monotonicity exhaustively for
    # each individual factor (not the entire source Cartesian space).
    edges=set()
    for i in C.factors(e,c):
        scope,rows=C.table(e,i,values);bad=set()
        for r,(_,v) in enumerate(rows):
            if not v:
                mask=sum(1<<k for j,k in enumerate(scope) if r&(1<<(len(scope)-j-1)))
                bad.add(mask)
        if 0 in bad:raise U.Unsupported('baseline infeasible')
        local=set()
        for h in sorted(bad,key=lambda h:(h.bit_count(),h)):
            for k in scope:
                if not h>>k&1:
                    e.m.pay('order_check')
                    if h|1<<k not in bad:raise U.Unsupported('nonmonotone constraint')
            if not any(g&h==g for g in local):local.add(h)
        edges.update(local)
    # Redundant supersets can be retained; one-element constraints remove
    # preferred choices and are checked by the same denotation.
    active=(1<<n)-1
    for h in edges:
        if h.bit_count()==1:active&=~h
    edges=sorted(h for h in edges if h&active==h and h.bit_count()>1)
    adj=[0]*n
    for h in edges:
        if h.bit_count()==2:
            a,b=C.members(h);adj[a]|=1<<b;adj[b]|=1<<a
    high=tuple(h for h in edges if h.bit_count()>2)
    return dict(n=n,active=active,adj=adj,high=high,edges=edges,gain=gain,offset=offset,sign=sign)

def weight(mask,w):return sum(w[i] for i in C.members(mask))
def candidates(mask,chosen,p,m=None):
    # Every forbidden set with precisely one unchosen literal forces that
    # literal out. A complete forbidden set is invalid input to this state.
    for h in p['high']:
        if m is not None:m.pay('hyperedge_propagation')
        rest=h&~chosen
        if rest and rest&(rest-1)==0:mask&=~rest
        elif not rest:raise K.Invalid('forbidden witness')
    return mask
def clique_valid(q,adj):
    return all(q&~(adj[v]|1<<v)==0 for v in C.members(q))

class Search:
    def __init__(self,p,m,library):
        self.p=p;self.m=m;self.a=p['adj'];self.w=p['gain'];self.best=0;self.witness=0;self.library=library or [];self.used=collections.Counter();self.patterns=collections.Counter();self.stats=collections.Counter()
    def pay(self,k,n=1):self.m.pay(k,n)
    def greedy(self,mask,chosen=0,style=0):
        while mask:
            self.pay('witness_step')
            if style==0:v=min(C.members(mask),key=lambda v:((self.a[v]&mask).bit_count()/(1+self.w[v]),-self.w[v],v))
            elif style==1:v=max(C.members(mask),key=lambda v:(self.w[v],-(self.a[v]&mask).bit_count(),-v))
            else:v=(mask&-mask).bit_length()-1 if style==2 else mask.bit_length()-1
            chosen|=1<<v;mask=candidates(mask&~(self.a[v]|1<<v),chosen,self.p,self.m)
        val=weight(chosen,self.w)
        if val>self.best:self.best=val;self.witness=chosen
    def cover(self,mask,style):
        a,w=self.a,self.w;left=mask;parts=[];bound=0
        while left:
            self.pay('cover_group')
            if style==0:v=max(C.members(left),key=lambda v:((a[v]&left).bit_count(),w[v],-v))
            elif style==1:v=max(C.members(left),key=lambda v:(w[v],(a[v]&left).bit_count(),-v))
            elif style in (2,4):v=(left&-left).bit_length()-1
            else:v=left.bit_length()-1
            q=1<<v;pool=a[v]&left
            # A transferred program proposes a relative group; every edge
            # is verified before it is accepted, irrespective of origin.
            for pat in self.library:
                if style!=4:break
                self.pay('template_probe');ix=[v+d for d in pat]
                if any(x<0 or x>=len(a) for x in ix):continue
                z=sum(1<<x for x in ix)
                if z&left==z and q&z and clique_valid(z,a):
                    q=z;self.used[tuple(pat)]+=1;pool=0;break
            while pool:
                self.pay('cover_extend')
                u=max(C.members(pool),key=lambda u:((a[u]&pool).bit_count(),w[u],-u)) if style<2 else ((pool&-pool).bit_length()-1 if style in (2,4) else pool.bit_length()-1)
                q|=1<<u;pool&=a[u]
            left&=~q;parts.append(q);bound+=max(w[v] for v in C.members(q))
        return bound,parts
    def remember(self,parts):
        for q in parts:
            if q.bit_count()>1:
                vs=list(C.members(q));self.patterns[tuple(v-vs[0] for v in vs)]+=1
    def run(self,mask,chosen,val):
        self.pay('proof_state');self.stats['states']+=1
        if val>self.best:self.best=val;self.witness=chosen
        if not mask:return ['cover',[]]
        # Search multiple candidate proof programs, not a fixed order.
        # An incumbent-independent bound can be checked without search.
        bound,parts=self.cover(mask,0)
        if val+bound>self.best:
            for style in ((1,2,3,4) if self.library else (1,2,3)):
                b,z=self.cover(mask,style)
                if b<bound:bound,parts=b,z
                if val+bound<=self.best:break
        self.remember(parts)
        if val+bound<=self.best:self.stats['closed']+=1;return ['cover',parts]
        v=max(C.members(mask),key=lambda v:((self.a[v]&mask).bit_count(),self.w[v],-v))
        b=1<<v;rest=mask&~b;child=candidates(rest&~self.a[v],chosen|b,self.p,self.m)
        inc=self.run(child,chosen|b,val+self.w[v]);exc=self.run(rest,chosen,val)
        return ['split',v,inc,exc]
    def proof(self):
        mask=self.p['active']
        for s in range(4):self.greedy(mask,style=s)
        tree=self.run(mask,0,0)
        return dict(witness=self.witness,tree=tree)

def check(p,proof,m):
    w=p['gain'];adj=p['adj'];active=p['active'];wit=proof['witness']
    if type(wit)is not int or wit<0 or wit&~active or any(wit&h==h for h in p['edges']):raise K.Invalid('invalid witness')
    target=weight(wit,w)
    def walk(node,mask,chosen,val):
        m.pay('check_state')
        if not isinstance(node,list) or not node:raise K.Invalid('proof instruction')
        if node[0]=='cover' and len(node)==2:
            seen=0;ub=0
            for q in node[1]:
                m.pay('check_group')
                if type(q)is not int or q<=0 or q&~mask or q&seen or not clique_valid(q,adj):raise K.Invalid('invalid cover')
                seen|=q;ub+=max(w[i] for i in C.members(q))
            if seen!=mask or val+ub>target:raise K.Invalid('uncertified upper bound')
        elif node[0]=='split' and len(node)==4:
            v=node[1]
            if type(v)is not int or not 0<=v<len(w) or not mask>>v&1:raise K.Invalid('invalid split')
            b=1<<v;rest=mask&~b
            walk(node[2],candidates(rest&~adj[v],chosen|b,p,m),chosen|b,val+w[v]);walk(node[3],rest,chosen,val)
        else:raise K.Invalid('unknown proof instruction')
    walk(proof['tree'],active,0,0)
    return p['sign']*(p['offset']+target)
