"""Exact ambient language propagation through complete contextual certificate DAGs.
Uses reduced ordered BDDs with a single ambient variable order, not reset residual laws.
"""
from verify_context import *
from collections import defaultdict,Counter

class BDD:
    def __init__(self,V):
        self.V=tuple(sorted(V));self.n=len(V);self.index={v:i for i,v in enumerate(self.V)};self.nodes=[None,None];self.unique={};self.cache={}
    def node(self,i,l,h):
        if l==h:return l
        x=(i,l,h)
        if x not in self.unique:self.unique[x]=len(self.nodes);self.nodes.append(x)
        return self.unique[x]
    def literal(self,v,k):return self.node(self.index[v],int(not k),int(bool(k)))
    def apply(self,op,a,b):
        if a>b:a,b=b,a
        if a==b:return a
        if a==0:return 0 if op=='and' else b
        if a==1:return b if op=='and' else 1
        key=(op,a,b)
        if key in self.cache:return self.cache[key]
        i,l,h=self.nodes[a];j,p,q=self.nodes[b];k=min(i,j)
        if i>k:l=h=a
        if j>k:p=q=b
        z=self.node(k,self.apply(op,l,p),self.apply(op,h,q));self.cache[key]=z;return z
    def conj(self,a,b):return self.apply('and',a,b)
    def union(self,a,b):return self.apply('or',a,b)
    @lru_cache(None)
    def card(self,i,k):
        if k<0 or k>self.n-i:return 0
        if i==self.n:return int(k==0)
        return self.node(i,self.card(i+1,k),self.card(i+1,k-1))
    def independent(self,E,k=None):
        z=1 if k is None else self.card(0,k)
        for u,v in E:z=self.conj(z,self.union(self.literal(u,0),self.literal(v,0)))
        return z
    @lru_cache(None)
    def count(self,a,i=0):
        if a<2:return a*(1<<(self.n-i))
        j,l,h=self.nodes[a];return (1<<(j-i))*(self.count(l,j+1)+self.count(h,j+1))
    def has(self,a,I):
        while a>1:
            i,l,h=self.nodes[a];a=h if self.V[i] in I else l
        return bool(a)

def edges_for(s,entry,all_components):
    ch,op=entry;tag=op[0]
    if tag=='exact':
        _,E,b=s;v=op[1];N=vertices(incident(E,{v}))-{v}
        return [(('i',delete(E,{v}),b-1),(v,0)),(('i',delete(E,N|{v}),b-len(N)),(v,1))]
    if tag=='extend':return [(op[2],(op[1],1)),(op[3],(op[1],0))]
    if tag=='compose' and not all_components:
        return [(max(ch,key=lambda w:(len(vertices(w[1])),repr(w))),None)]
    return [(w,None) for w in ch]

def propagate(proof,root,B,initial,all_components):
    # Parent-before-child order on full DAG. Includes both proof obligations,
    # although a fixed assignment chooses only one at an E/extended fact.
    indeg=Counter(w for ch,op in proof.values() for w in ch);ready=[s for s in proof if indeg[s]==0]
    fam={root:initial};incoming=defaultdict(list);order=[]
    while ready:
        s=ready.pop();order.append(s);z=fam.get(s,0)
        for w,lit in edges_for(s,proof[s],all_components):
            q=z if lit is None else B.conj(z,B.literal(*lit));incoming[w].append(q);fam[w]=B.union(fam.get(w,0),q)
        for w in proof[s][0]:
            indeg[w]-=1
            if indeg[w]==0:ready.append(w)
    assert len(order)==len(proof)
    return fam,incoming

def direct(proof,root,I,all_components):
    seen=set();todo=[root]
    while todo:
        s=todo.pop()
        if s in seen:continue
        seen.add(s)
        for w,lit in edges_for(s,proof[s],all_components):
            if lit is None or (lit[0] in I)==bool(lit[1]):todo.append(w)
    return seen

def build(G,seed=0,mode='mixed'):
    """Construct genuine nested/shared certificates with deterministic branch choices."""
    rng=Random(seed);root=('i',G,tau(G)-1);proof={};orders={}
    def put(s,ch,op):proof[s]=(frozenset(ch),op)
    def instance(s):
        if s in proof:return
        _,E,b=s;assert tau(E)>b
        if leaf(s):put(s,(),('leaf',));return
        cs=comps(E)
        if len(cs)>1 and mode!='segments':
            L=[('i',e,tau(e)-1) for e in cs];slack=tau(E)-1-b
            w=L[0];L[0]=(w[0],w[1],w[2]-slack);put(s,L,('compose',tuple(L)))
            for w in L:instance(w)
            return
        v=rng.choice(sorted(vertices(E)));N=vertices(incident(E,{v}))-{v}
        if mode=='mixed' and rng.randrange(3)==0:
            a=('i',delete(E,{v}),b-1);z=('i',delete(E,N|{v}),b-len(N));put(s,(a,z),('exact',v));instance(a);instance(z);return
        A=frozenset({v});f0=fact(s,frozenset(),E,b);f1=fact(s,A,E,b);f2=fact(s,A,delete(E,A),b-1)
        put(s,(f0,),('enter',));orders[s]=(v,);put(f0,(f1,f2),('extend',v,f1,f2))
        for f in (f1,f2):
            z=residual(f);put(f,(z,),('close',));instance(z)
    instance(root);verify(proof,orders,root);return proof,orders,root

def check(proof,root):
    G=root[1];V=vertices(G);allI=[I for I in subsets(V) if not any(set(e)<=I for e in G)];alpha=len(V)-tau(G)
    cnt=overlap=0;stats=[]
    for k in (None,alpha):
        B=BDD(V);ini=B.independent(G,k);actual=[I for I in allI if k is None or len(I)==k];assert B.count(ini)==len(actual)
        for mode in (False,True):
            fam,incoming=propagate(proof,root,B,ini,mode);expected=defaultdict(set)
            for I in actual:
                for s in direct(proof,root,I,mode):
                    expected[s].add(I)
                    if s[0]=='d':raise AssertionError('dead reached')
                    w=s if s[0]=='i' else residual(s)
                    _,H,b=w;D=len(vertices(H))-len(I&vertices(H))-b-1
                    assert 0<=D<=alpha-len(I)
                    if k is not None:assert D==0
            for s in proof:
                z=fam.get(s,0);assert B.count(z)==len(expected[s]);assert all(B.has(z,I)==(I in expected[s]) for I in actual);cnt+=len(actual)
                overlap+=int(sum(B.count(x) for x in incoming[s])>B.count(z) and s!=root)
            stats.append((k,mode,len(actual),len(B.nodes)-2))
    return cnt,overlap,stats

if __name__=='__main__':
    graphs=[complete_graph(4),complete_graph(4)|complete_graph(4,4),frozenset({(0,1),(0,2),(0,6),(1,3),(1,5),(2,4),(2,7),(3,4),(3,5),(4,6),(5,7),(6,7)}),frozenset().union(*(complete_graph(3,3*i) for i in range(3)))|{(2,3),(5,6)}]
    total=overlap=nodes=segs=0;shared=0;num=0
    for G in graphs:
        for seed in range(10):
            pr,orders,r=build(G,seed,'mixed' if seed%2 else 'segments');c,o,st=check(pr,r);total+=c;overlap+=o;nodes+=len(pr);segs+=len(orders);num+=1
            shared+=sum(v>1 for v in Counter(w for ch,op in pr.values() for w in ch).values())
    # Add known canonical merged root segments with closure proofs from Stage34 language control.
    from route_languages import make_segment
    E=frozenset({(0,3),(1,2),(4,5),(6,7),(0,4),(1,6)});root=('i',E,tau(E)-1);order=tuple(range(8))
    for F in ({frozenset({0,1}),frozenset({2,3})},{frozenset({0,2}),frozenset({1,3})}):
        ns,r,goal=make_segment(E,root[2],order,F);mapping={};pr={};orders={root:order}
        for u,(j,D,g,ch) in ns.items():
            A=frozenset(order[:j]);mapping[u]=dead(root,A,next(e for e in D if set(e)<=A)) if isdead(D,A) else fact(root,A,D,root[2]-g)
        pr[root]=(frozenset({mapping[r]}),('enter',))
        for u,(j,D,g,ch) in ns.items():
            s=mapping[u]
            if s[0]=='d':pr[s]=(frozenset(),('leaf',))
            elif ch is not None:
                a,z=map(mapping.get,ch);pr[s]=(frozenset({a,z}),('extend',order[j],a,z))
            else:
                w=residual(s);assert leaf(w);pr[s]=(frozenset({w}),('close',));pr[w]=(frozenset(),('leaf',))
        verify(pr,orders,root);c,o,st=check(pr,root);total+=c;overlap+=o;nodes+=len(pr);segs+=len(orders);num+=1
    print('verified full proofs',num,'nodes',nodes,'segments',segs,'shared states in generated controls',shared)
    print('exact ambient assignment/node comparisons',total,'overlapping incoming-union cases',overlap)
