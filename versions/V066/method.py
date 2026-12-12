"""All states occupy one word (up to 64 bits). Polynomial scratch uses wider words."""
from collections import Counter
from time import perf_counter_ns as clock
from maps import action
H=1009
ARMS=('literal','span','krylov','answers','matrix','orbit')
class Span:
    def __init__(self):self.rows={}
    def reduce(self,x,y,C,k):
        # exact linear interpolation. Leading unrepresented bit ends the reduction.
        while x:
            i=x.bit_length()-1;C[k]+=2
            if i not in self.rows:break
            b,v=self.rows[i];x^=b;y^=v;C[k]+=2
        return x,y
    def add(self,x,y,C,k):
        b,v=self.reduce(x,y,C,k);C[k]+=1
        if b:self.rows[b.bit_length()-1]=b,v
        else:assert not v
def apply(B,x,C,k):
    y=0;C[k]+=1
    while x:
        y^=B[x.bit_length()-1];x^=1<<(x.bit_length()-1);C[k]+=4
    return y

def poly_rem(a,p,C):
    C['polynomial']+=1
    while a.bit_length()>=p.bit_length():
        a^=p<<(a.bit_length()-p.bit_length()); C['polynomial']+=4
    return a
def residue(p,C):
    h=1
    for bit in bin(H)[2:]:
        w=0;C['polynomial']+=1
        while h:
            i=h.bit_length()-1;w|=1<<(2*i);h^=1<<i;C['polynomial']+=5
        h=poly_rem(w<<int(bit),p,C)
    return h

class Policy:
    def __init__(self,mode,n):
        self.mode=mode;self.n=n
        self.memo={};self.linear=Span();self.jump=Span();self.rem={};self.power=[]
    def observe(self,x,y,C):
        if self.mode=='literal':
            self.memo[x]=y;C['memo']+=1
        else:self.linear.add(x,y,C,'span')
    def step(self,x,oracle,C):
        if self.mode=='literal':
            C['memo']+=1
            if x not in self.memo:self.observe(x,oracle(x),C)
            return self.memo[x]
        b,y=self.linear.reduce(x,0,C,'span')
        if b:
            v=oracle(x)
            self.linear.rows[b.bit_length()-1]=(b,y^v);C['span']+=3
            return v
        return y
    def solve(self,v,oracle,C,log):
        m=self.mode;C['io']+=2
        if m in ('literal','span'):
            pos={};seq=[];x=v
            for j in range(H):
                C['walk']+=1
                if x in pos:
                    a=pos[x];C['walk']+=4
                    return seq[a+(H-a)%(j-a)]
                seq.append(x);pos[x]=j;C['walk']+=2
                x=self.step(x,oracle,C)
            return x
        if m=='matrix':
            if not self.power:
                B=[self.step(1<<j,oracle,C) for j in range(self.n)]
                C['matrix']+=2*self.n;P=B
                for bit in bin(H)[3:]:
                    P=[apply(P,x,C,'matrix') for x in P]
                    if bit=='1':P=[apply(B,x,C,'matrix') for x in P]
                self.power=P
            return apply(self.power,v,C,'matrix')
        x=v;carry=0
        if m in ('answers','orbit'):
            x,carry=self.jump.reduce(v,0,C,'reuse')
            if x==0:log['hit']=True;return carry
        # Find the first polynomial relation by cancellation on the orbit.
        R=Span();B=[]
        while True:
            b,p=R.reduce(x,1<<len(B),C,'identify');C['identify']+=2
            if not b:break
            R.rows[b.bit_length()-1]=b,p;B.append(x);C['identify']+=2
            x=self.step(x,oracle,C)
        log.update(poly=p,degree=len(B),generator=B[0])
        C['polynomial']+=1
        if p not in self.rem:
            self.rem[p]=residue(p,C);C['polynomial']+=1
        h=self.rem[p]
        if m=='orbit':
            # Compile the operator on ALL iterates, reusing the polynomial.
            for j,b in enumerate(B):
                y=apply(B,h,C,'compile')
                if not j:target=y
                self.jump.add(b,y,C,'compile')
                if j+1<len(B):h=poly_rem(h<<1,p,C)
        else:
            target=apply(B,h,C,'reconstruct')
            if m=='answers':self.jump.add(B[0],target,C,'compile')
        C['reconstruct']+=1
        return carry^target
    def size(self):
        return 2*(len(self.memo)+len(self.linear.rows)+len(self.jump.rows)+len(self.rem))+len(self.power)
