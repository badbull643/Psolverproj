"""Only the interface and acceptable outputs go to the search."""
from itertools import product,combinations
import random, json
def parity(x,a):return (x&a).bit_count()%2
def trits(p):return list(product(range(3),repeat=p))
def questions(p):
    # Thresholds on one digit, a sum or an ordered difference of two digits.
    for i in range(p):
        for t in (1,2):yield i,i,0,t
    for i,j in combinations(range(p),2):
        for sign in (-1,1):
            for t in (range(-1,3) if sign<0 else range(1,5)):yield i,j,sign,t
def make():
    for p in (4,5,6,7):
        for rep in range(4):
            for mode,kind in enumerate(('three','four','escape','loose','noise','cubic','interval','factor','round','queue')):
                r=random.Random(740000+p*1000+rep*10+mode)
                B=[1<<j for j in range(p)]
                for _ in range(5*p):
                    i,j=r.sample(range(p),2);B[i]^=B[j]
                n=[3,4,3,4,4,2,4,3,3,3][mode];perm=r.sample(range(n),n)
                def row(x):
                    a,b,c,d=[parity(x,j) for j in B[:4]]
                    z=2*a+(c if a else b)
                    if kind=='three':return {z%3}
                    if kind=='four':return {z}
                    if kind=='escape':return {b} if not a else ({0} if not c else {2,r.randrange(2)})
                    if kind=='loose':return {z}|{j for j in range(n) if r.random()<.38}
                    if kind=='noise':return {r.randrange(n)}|{j for j in range(n) if r.random()<.3}
                    if kind=='cubic':return {a*b*c}
                    k=p//2;u=x%(1<<k);v=x>>k
                    if kind=='interval':vals=[abs(4*x-(j*(1<<p)+(1<<(p-1)))) for j in range(4)]
                    if kind=='factor':vals=[(x+1+rep)%j for j in (2,3,5)]
                    if kind=='round':vals=[abs(2*(u+1)-j*(v+1)) for j in range(3)]
                    if kind=='queue':vals=[2*u+1,v+rep+1,(u+v+1)//2+2]
                    return {j for j,y in enumerate(vals) if y<=min(vals)+(rep*(1<<(p-3)) if kind=='interval' else rep//2)}
                yield ('design' if mode<6 else 'integer')+f'_{kind}_{p}_{rep}',[2,p,n,[sum(1<<perm[j] for j in row(x)) for x in range(1<<p)]]
    for p in (2,3,4):
        for rep in range(4):
            for mode,kind in enumerate(('largest','smallest','middle','spread','total','distance')):
                n=p if mode<2 else 3
                r=random.Random(748000+p*100+rep*10+mode);perm=r.sample(range(n),n)
                def row(x):
                    a=sorted(x);b=rep%2
                    if kind=='largest':v=[-j for j in x]
                    if kind=='smallest':v=list(x)
                    if kind=='middle':v=[abs(j-a[(p-b-1)//2]) for j in range(3)]
                    if kind=='spread':v=[abs(j-(a[-1]-a[0])) for j in range(3)]
                    if kind=='total':v=[abs(j*p-sum(x)-b) for j in range(3)]
                    if kind=='distance':v=[sum(abs(j-y) for y in x)+b*j for j in range(3)]
                    return sum(1<<perm[j] for j,y in enumerate(v) if y<=min(v)+rep//2)
                yield f'ternary_{kind}_{p}_{rep}',[3,p,n,[row(x) for x in trits(p)]]
def partial():
    for p in (4,5,6,7):
        for density in (0.42,0.7,0.93):
            for seed in range(12):
                r=random.Random(7490000+p*10000+int(100*density)*20+seed)
                a,b,c,d=[r.randrange(1,1<<p) for _ in range(4)]
                e=r.randrange(2<<p);R=[]
                for x in range(1<<p):
                    y=parity(x|(1<<p),e)^(parity(x,a)&parity(x,b))
                    if seed%4==2:y^=parity(x,c)&parity(x,d)
                    if seed%4==3:y=r.randrange(2)
                    R.append((1<<y) if r.random()<density else 3)
                yield f'partial_{p}_{int(density*100)}_{seed}',[p,2,R]
def load(f):
    with open(f+'.json') as h:return json.load(h)
def save(f,x):
    with open(f+'.json','w') as h:print(json.dumps(x,sort_keys=True,separators=(',',':')),file=h)
