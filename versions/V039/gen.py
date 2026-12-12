import random,json,time
rng=random.Random(3901)
class Build:
 def __init__(self,n):
    self.n=n;self.vars=list(range(n));rng.shuffle(self.vars);self.ops=[]
 def bit(self):return self.vars.pop()
 def op(self,k,*v):
    if len(v)==2 and rng.getrandbits(1):v=v[::-1]
    self.ops.append([k,*v]);return self.n+len(self.ops)-1
 def mux(self,a,l,h):
    if rng.randrange(2):
        return self.op('|',self.op('&',self.op('!',a),l),self.op('&',a,h))
    return self.op('^',l,self.op('&',a,self.op('^',l,h)))
 def layer(self,h,k):
    if not h:
        parts=[self.op('&',self.bit(),self.bit()) for _ in range(k//2)]
        while len(parts)>1:parts.append(self.op('^',parts.pop(0),parts.pop(0)))
        return parts[0]
    a,b=self.bit(),self.bit();l=self.layer(h-1,k);r=self.layer(h-1,k)
    return self.mux(a,self.mux(b,l,r),self.mux(b,r,l))
 def save(self,root,w):return [self.n,self.ops,root,w]
t=time.perf_counter();D={}
for n in range(5,11):
    for j in range(20):
        g=Build(n)
        for i in range(4*n):
            u,v=rng.sample(range(n+i),2)
            a=g.op(rng.choice('&|^'),u,v)
        if j%2:
            b=rng.randrange(n);c=rng.randrange(n)
            # p AND (b OR c) versus (p AND b) OR (p AND c)
            x=g.op('&',a,g.op('|',b,c));y=g.op('|',g.op('&',a,b),g.op('&',a,c))
            a=g.op('^',g.op('^',x,y),rng.randrange(n))
        D[f's{n}_{j}']=g.save(a,[rng.randint(1,4) for _ in range(n)])
for h in range(1,5):
    for k in (4,12,32):
        n=(k+2)*(1<<h)-2
        g=Build(n);a=g.layer(h,k);assert not g.vars
        D[f't{h}_{k}']=g.save(a,[1]*n)
json.dump(D,open('inputs.json','w'));print(len(D),time.perf_counter()-t)
