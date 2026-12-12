from itertools import product,combinations
from random import Random
import json
def save(n,d):
    with open(n+'.json','w') as f:print(json.dumps(d,sort_keys=True,separators=(',',':')),file=f)
def load(n):
    with open(n+'.json') as f:return json.load(f)
def generate():
    for d,n in [(2,5),(2,7),(2,9),(3,4),(3,5),(3,6)]:
        X=list(product(range(1,n+1),repeat=d))
        for t in range(3):
            for j,mode in enumerate('axis hinge wrap split shuffled noise compare capacity divide band rectangle fee closest remainder travel rate shelves trade'.split()):
                rng=Random(7600000+d*10000+n*1000+t*100+j)
                perm=rng.sample(range(d),d)
                m=[2,3,3,4,3,3,2,2,2,2,2,2,3,3,3,3,3,3][j]
                O=rng.sample(range(m),m)
                def row(x):
                    v=[x[i] for i in perm];a,b=v[:2];c=v[-1] if d==3 else (n+1)//2
                    if mode=='axis':return {int(a>n//2+t-1)}
                    if mode=='hinge':return {int(b>n//2) if a+b<=n+t else 1+int(c>n//2 if d==3 else a>n//2)}
                    if mode=='wrap':return {int(b>n//2) if a%(t+2)==0 else 1+int(a>n//2)}
                    if mode=='split':return {int(a>n//2) if a*b<=n*(t+1) else 2+int(b>n//2)}
                    if mode=='shuffled':return {int(a>c) if b>n//2 else 1+int(a>n//2)}|({rng.randrange(m)} if rng.random()<.3 else set())
                    if mode=='noise':return {rng.randrange(m),rng.randrange(m)}
                    if mode=='compare':return {int(a>=b+t)}
                    if mode=='capacity':return {int(a+b+(c if d==3 else 0)>d*n//2+t)}
                    if mode=='divide':return {int((a+t)%b==0)}
                    if mode=='band':return {int(abs(a-b)<=t+1)}
                    if mode=='rectangle':return {int(a*b>=n*n//(t+2))}
                    if mode=='fee':return {int((t+2)*a+1>=3*b+c)}
                    if mode=='closest':cost=[abs(a+b-2*i) for i in (1,c,n)]
                    if mode=='remainder':cost=[(a+b+t)%i for i in (2,3,5)]
                    if mode=='travel':cost=[a+b,2*abs(a-b)+c,max(a,b)+2]
                    if mode=='rate':cost=[2*a+b,2*b+c,2*c+a]
                    if mode=='shelves':cost=[abs(a*b-i*c) for i in (1,2,3)]
                    if mode=='trade':cost=[abs(a-i*b)+abs(c-i) for i in (1,2,3)]
                    return {i for i,z in enumerate(cost) if z<=min(cost)+t}
                yield ('design','integer','choice')[j//6]+f'_{mode}_{d}_{n}_{t}',[X,m,[sum(1<<O[i] for i in row(x)) for x in X]]
def grammar(d):
    for i in range(d):yield ('raw',i,0)
    for op in ['add','sub','distance','mul','min','max']:
        for i,j in combinations(range(d),2):yield (op,i,j)
    for k in (2,3,4):
        for i in range(d):yield ('mod',i,k)
    for i in range(d):
        for j in range(d):
            if i!=j:yield ('rem',i,j)
def value(f,x):
    op,i,j=f;a=x[i]
    if op=='raw':return a
    if op=='mod':return a%j
    b=x[j]
    if op=='add':return a+b
    if op=='sub':return a-b
    if op=='distance':return abs(a-b)
    if op=='mul':return a*b
    if op=='min':return min(a,b)
    if op=='max':return max(a,b)
    if op=='rem':return a%b
    raise ValueError(f)
