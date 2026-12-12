"""No imports from the generators. Lists of tests and edge sets are all we get."""
from collections import Counter
from itertools import combinations
def bits(z):
    while z:
        b=z&-z
        yield b.bit_length()-1
        z-=b
def object_in(kind,n,A):
    if kind=='pick':return A&-A
    adj=[(A>>(n*i))&((1<<n)-1) for i in range(n)]
    if kind=='path':
        todo=[0];pred={0:-1}
        for i in todo:
            for j in bits(adj[i]):
                if j in pred:continue
                pred[j]=i;todo.append(j)
                if j==n-1:
                    z=0
                    while j:
                        z|=1<<(pred[j]*n+j)
                        j=pred[j]
                    return z
        return 0
    owner=[-1]*n
    def assign(i,seen):
        for j in bits(adj[i]):
            if j in seen:continue
            seen.add(j)
            if owner[j]<0 or assign(owner[j],seen):
                owner[j]=i;return True
        return False
    for i in range(n):
        if not assign(i,set()):return 0
    return sum(1<<(i*n+j) for j,i in enumerate(owner))
class Solver:
    def __init__(self,D):
        self.kind,self.n,self.p,self.rows=D
        self.full=(1<<len(self.rows))-1
        self.cache={};self.pool={};self.C=Counter();self.cert=[]
    def obj(self,B):
        self.C['calls']+=1
        if B not in self.cache:
            self.C['blocks']+=1
            a=-1
            for i in bits(B):
                a&=self.rows[i][1];self.C['ands']+=1
                if not a:break
            if a not in self.pool:
                self.pool[a]=object_in(self.kind,self.n,a)
            self.cache[B]=self.pool[a]
        return self.cache[B]
    def shrink(self,B):
        for i in bits(B):
            b=B^(1<<i)
            if b and not self.obj(b):B=b
        return B
    def diff(self,B,z=None):
        if z is None:z=self.rows[(B&-B).bit_length()-1][0]
        d=0
        for i in bits(B):d|=self.rows[i][0]^z
        return d
    def group(self,S):
        G={}
        for i,(x,a) in enumerate(self.rows):
            k=x&S;G[k]=G.get(k,0)|(1<<i)
        return G
    def initial(self):
        for B in self.group((1<<self.p)-1).values():
            if not self.obj(B):return self.shrink(B)
    def fixed(self,mode):
        clauses=[];done=set()
        def add(B):
            d=self.diff(B);assert d
            clauses.append(d);self.cert.append([B,d])
        if mode=='pairs':
            for i,j in combinations(range(len(self.rows)),2):
                b=(1<<i)|(1<<j)
                if not self.obj(b):add(b)
        def miss(S):
            for c in clauses:
                self.C['clause']+=1
                if not S&c:return c
            return 0
        def inspect(S):
            self.C['tried']+=1
            G=self.group(S);L={}
            for k,b in G.items():
                a=self.obj(b)
                if not a:return b,None
                L[k]=a
            return 0,[S,sorted(L.items())]
        def visit(S,r):
            if (S,r) in done:return
            done.add((S,r));self.C['proposals']+=1;d=miss(S)
            if not d:
                B,ans=inspect(S)
                if not B:return ans
                add(self.shrink(B));d=clauses[-1]
            if r:
                for j in bits(d):
                    ans=visit(S|(1<<j),r-1)
                    if ans:return ans
        for k in range(self.p+1):
            if mode=='cover':
                ans=visit(0,k)
                if ans:return ans
                continue
            for t in combinations(range(self.p),k):
                self.C['proposals']+=1
                S=sum(1<<i for i in t)
                if clauses and miss(S):continue
                B,ans=inspect(S)
                if not B:return ans
                if mode in ('core','block'):add(self.shrink(B) if mode=='core' else B)
        raise AssertionError
    def tree(self,mode):
        columns=[sum(1<<i for i,(x,a) in enumerate(self.rows) if x>>j&1) for j in range(self.p)]
        memo={};packs={}
        def pack(B):
            if B in packs:return packs[B]
            if mode=='actual':z=self.rows[(B&-B).bit_length()-1][0]
            else:z=sum(1<<j for j,c in enumerate(columns) if (B&c).bit_count()*2>B.bit_count())
            residual=B;mask=0;parts=[]
            while residual and not self.obj(residual):
                if mode=='pairpack':
                    b=next((b for i,j in combinations(bits(residual),2) if not self.obj(b:=(1<<i)|(1<<j))),None)
                    if not b:break
                else:b=self.shrink(residual)
                d=self.diff(b,z)
                assert d and not d&mask
                mask|=d;parts.append([b,d])
                for j in bits(d):residual&=columns[j] if z>>j&1 else ~columns[j]
            self.cert.append([B,z,parts]);packs[B]=len(parts),mask
            return packs[B]
        def visit(B,r):
            t=(B,r)
            if t in memo:return memo[t]
            self.C['states']+=1
            a=self.obj(B)
            if a:return [a]
            memo[t]=None
            if not r:return
            allow=(1<<self.p)-1
            if mode!='dp' and (mode!='root' or B==self.full):
                count,mask=pack(B)
                if count>r:self.C['pruned']+=1;return
                if count==r:allow=mask
            choices=[];seen=set()
            for j,c in enumerate(columns):
                u=B&c;v=B^u
                if not u or not v or min(u,v) in seen:continue
                # Equivalent splits need only one representative. Keep eligible ones.
                if not allow>>j&1:self.C['rejected']+=1;continue
                seen.add(min(u,v))
                choices.append((abs(u.bit_count()-v.bit_count()),j,v,u))
            for _,j,v,u in sorted(choices):
                self.C['splits']+=1
                left=visit(v,r-1)
                if left:
                    right=visit(u,r-1)
                    if right:
                        memo[t]=[j,left,right];return memo[t]
        for depth in range(self.p+1):
            ans=visit(self.full,depth)
            if ans:return ans
        raise AssertionError
def solve(task,arm):
    s=Solver(task)
    fail=s.initial()
    if fail:r=['no',fail]
    elif arm in ('plain','pairs','block','core','cover'):r=['fixed',s.fixed(arm)]
    else:r=['tree',s.tree(arm)]
    s.C['oracles']=len(s.pool)
    return r,s.cert,dict(s.C)
