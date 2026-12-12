from random import Random
from itertools import product,combinations
import json
def read(n):
    with open(n+'.json') as f:return json.load(f)
def write(n,x):
    with open(n+'.json','w') as f:print(json.dumps(x,sort_keys=True,separators=(',',':')),file=f)
def dot(x,y):return (x&y).bit_count()&1
def generate():
    for p,rep in product(range(4,8),range(4)):
        for idx,mode in enumerate('overlap vacant quota loose random matching prices median remainder cells transport balance'.split()):
            g=Random(750000+p*1000+rep*30+idx)
            m=3 if mode in ('vacant','remainder','median','balance') else 4
            P=g.sample(range(m),m);B=[1<<i for i in range(p)]
            for _ in range(p*7):
                i,j=g.sample(range(p),2);B[i]^=B[j]
            N=1<<p;R=[];k=p//2
            for x in range(N):
                a,b,c=[dot(x,w) for w in B[:3]]
                j=2*a+(b if not a else c)
                u=x%(1<<k);v=x>>k
                if mode=='overlap':z={j,(j+1+g.randrange(3))%4}
                elif mode=='vacant':
                    z={j%3}
                    if g.random()<.55:z.add(g.randrange(3))
                elif mode=='quota':
                    z={j}
                    if j in (2,3) and g.random()<.85:z.add(g.randrange(2))
                    if j in (0,1) and g.random()<.3:z.add(1-j)
                elif mode=='loose':z={j}|{i for i in range(m) if g.random()<.32}
                elif mode=='random':z={g.randrange(m)}|{i for i in range(m) if g.random()<.26}
                elif mode=='matching':
                    z={[0,1,3,1,0,3,2,2][4*a+2*b+c]}
                    if g.random()<rep*.055:z.add(g.randrange(m))
                else:
                    if mode=='prices':cost=[2*u+1,3*v+1,u+v+rep+1,abs(u-v)+4]
                    if mode=='median':cost=[abs(y-u)+abs(y-v)+abs(y-rep) for y in (0,1<<(k-1),(1<<k)-1)]
                    if mode=='remainder':cost=[(x+rep)%i for i in (3,5,7)]
                    if mode=='cells':cost=[abs(8*x-N*(2*i+1)) for i in range(4)]
                    if mode=='transport':cost=[max(u,v),u+rep+1,v+rep+1,abs(u+v-(1<<k))+2]
                    if mode=='balance':cost=[abs((i+1)*(u+1)-(3-i)*(v+1)) for i in range(3)]
                    z={i for i,y in enumerate(cost) if y<=min(cost)+(rep*N//4 if mode=='cells' else rep)}
                R.append(sum(1<<P[i] for i in z))
            yield ('design' if idx<6 else 'mixed')+f'_{mode}_{p}_{rep}',[p,m,R]
