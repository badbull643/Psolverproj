import time
class Limit(Exception):pass
def dfs(case):
 n,ops,r,w=case
 seen=set();V=[]
 def visit(i):
    if i in seen:return
    seen.add(i)
    if i<n:V.append(i);return
    for j in ops[i-n][1:]:visit(j)
 visit(r)
 return V+[i for i in range(n) if i not in seen]
def simplify(case):
 n,ops,r,w=case
 # negatives -1,-2 mean constant zero, one
 cache={}
 def walk(i):
    if i in cache:return cache[i]
    if i<n:return i,1<<i
    k,*args=ops[i-n];A=[walk(j) for j in args];v,S=A[0];z=(i,S)
    if k=='!':
        if v<0:z=(-3-v,0)
    else:
        u,H=A[1];z=(i,S|H)
        if v==u:z=(-1,0) if k=='^' else A[0]
        elif (v<0 or u<0):
            if u<0:v,u,S,H=u,v,H,S
            if k=='&':z=(-1,0) if v==-1 else (u,H)
            if k=='|':z=(-2,0) if v==-2 else (u,H)
            if k=='^':z=(u,H) if v==-1 else ((-3-u,0) if u<0 else (i,H))
    cache[i]=z;return z
 return walk(r)[1]
class BDD:
 def __init__(self,order,cap=40000):
    self.order=order;self.rank={v:i for i,v in enumerate(order)};self.cap=cap
    self.nodes=[(len(order),0,0),(len(order),1,1)]
    self.unique={};self.memo={};self.supp={0:0,1:0}
 def mk(self,p,l,h):
    if l==h:return l
    key=(p,l,h)
    if key not in self.unique:
        if len(self.nodes)-2>=self.cap:raise Limit('allocation')
        self.unique[key]=len(self.nodes);self.nodes.append(key)
    return self.unique[key]
 def apply(self,k,x,y):
    if x>y:x,y=y,x
    if x==y:return 0 if k=='^' else x
    if x==0:return 0 if k=='&' else y
    if x==1 and k!='^':return y if k=='&' else 1
    key=(k,x,y)
    if key in self.memo:return self.memo[key]
    a,b,c=self.nodes[x];d,e,f=self.nodes[y];p=min(a,d)
    if a>p:b=c=x
    if d>p:e=f=y
    z=self.mk(p,self.apply(k,b,e),self.apply(k,c,f));self.memo[key]=z
    return z
 def compile(self,case):
    n,ops,r,w=case
    H=[self.mk(self.rank[i],0,1) for i in range(n)]
    for k,x,*ys in ops:H.append(self.apply('^',1,H[x]) if k=='!' else self.apply(k,H[x],H[ys[0]]))
    self.H=H
    return H[r]
 def support(self,u):
    if u not in self.supp:
        p,l,h=self.nodes[u]
        self.supp[u]=1<<self.order[p]|self.support(l)|self.support(h)
    return self.supp[u]
 def restrict(self,u,vals):
    M={}
    def rec(x):
        if x<2:return x
        if x in M:return M[x]
        p,l,h=self.nodes[x];q=self.order[p]
        if q in vals:z=rec(h if vals[q] else l)
        else:z=self.mk(p,rec(l),rec(h))
        M[x]=z;return z
    return rec(u)
 def layers(self,u):
    live=[u];L=[];S=self.support(u)
    for p,q in enumerate(self.order):
        if not S>>q&1:continue
        children={};E=[]
        for a in live:
            k,x,y=self.nodes[a]
            if k!=p:x=y=a
            E.append((children.setdefault(x,len(children)),children.setdefault(y,len(children))))
        live=list(children);L.append((q,E,len(live)))
        if len(live)>64:raise Limit('width')
    assert max(live)<2
    return L,[1-2*v for v in live]
