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
rng.seed(400127)
data=json.load(open('inputs.json'))
for name,(C,*_) in json.load(open('transfer.json')).items():
 if name=='[4, 6, 8, 10]':data['old']=C
 elif name[0]!='[':data['bench'+name]=C
for kind in ('unequal','shared','context','triple'):
 for j in range(12):
    sizes=rng.sample([4,6,8,10,12,14],4)
    d=3 if kind=='triple' else 2
    n=sum(sizes)+3*d-(kind=='context')
    g=Build(n);a,b,c=[[g.bit() for i in range(d)] for k in range(3)]
    L=[];shared=None
    for h,k in enumerate(sizes):
        V=[b[0]] if kind=='context' and h==2 else []
        V.extend(g.bit() for i in range(k-len(V)))
        parts=[g.op('&',x,y) for x,y in zip(V[::2],V[1::2])]
        if h==0:shared=parts[0]
        elif kind=='shared':parts.append(shared)
        z=parts.pop()
        for p in parts:z=g.op('^',z,p)
        L.append(z)
    def cross(A,x,y):
        if not A:return x
        return g.mux(A[0],cross(A[1:],x,y),cross(A[1:],y,x))
    root=cross(a,cross(b,*L[:2]),cross(c,*L[2:]))
    assert not g.vars
    data[kind+str(j)]=g.save(root,[rng.randint(1,4) for i in range(n)])
json.dump(data,open('cases.json','w'))
