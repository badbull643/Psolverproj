import random,json,time
from collections import Counter
t=time.perf_counter()
def independent(a):
    b={}
    for x in a:
        while x:
            i=x.bit_length()
            if i not in b:b[i]=x;break
            x^=b[i]
    return len(b)
R=random.Random(3401)
bits={}
for n,d in [(8,4),(32,8),(96,12),(256,16),(32,32)]:
    for j in (range(6) if d<32 else [0]):
        a=[]
        while independent(a)<n:a=[R.getrandbits(n) for _ in range(n+d)]
        b=[R.randrange(2) for _ in a]
        if j==5:
            x=R.getrandbits(n);b=[(v&x).bit_count()%2 for v in a]
        bits[f'r{n}_{d}_{j}']=[n,a,b]
for n in [16,64,256]:
    a=[(1<<i)^(1<<((i+1)%n)) for i in range(n)]
    for _ in range(6*n):
        i,j=R.sample(range(n),2)
        a=[x^(((x>>i)&1)<<j) for x in a]
    R.shuffle(a);bits['cycle'+str(n)]=[n,a,[1]+[0]*(n-1)]
json.dump(bits,open('binary.json','w'))
R=random.Random(3402)
real={}
for n in (6,12,24,48):
    for j in range(6):
        edges=[(i,(i+1)%n) for i in range(n)]+[tuple(R.sample(range(n),2)) for _ in range(3)]
        R.shuffle(edges)
        a=[[int(k==v)-int(k==u) for k in range(n)] for u,v in edges]
        b=[R.randint(-3,3) if j<5 else R.randint(0,3) for _ in edges]
        s=f'g{n}_{j}'
        real[s]=[a,b]
        a=[r[:] for r in a]
        for _ in range(4*n):
            i,k=R.sample(range(n),2);sign=R.choice([-1,1])
            for row in a:row[i]+=sign*row[k]
        real[s+'mix']=[a,b]
json.dump(real,open('real.json','w'))
print(len(bits),len(real),time.perf_counter()-t)
