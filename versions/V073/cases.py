"""Recipes used only to generate public acceptance rules. No branch labels or parities go to the solver."""
import random,json,itertools
from pathlib import Path
def fresh():
    for p in (4,5,6,7):
        for t in (0,1):
            for j,mode in enumerate(['and','mix','two','cubic','partial','sparse','linear','colour','contradiction','late']):
                r=random.Random(730000+1000*p+100*t+j)
                B=[1<<i for i in range(p)]
                for _ in range(6*p):
                    a,b=r.sample(range(p),2);B[a]^=B[b]
                r.shuffle(B)
                F=[r.randrange(2) for i in B]
                n=3 if mode in ('colour','late') else 2
                def row(x):
                    a,b,c,d=[((x&z).bit_count()&1)^f for z,f in zip(B[:4],F)]
                    if mode=='and':return [a*b]
                    if mode=='mix':return [a*b^c]
                    if mode=='two':return [a*b^c*d]
                    if mode=='cubic':return [a*b*c]
                    if mode=='partial':return [a*b^c] if r.randrange(4) else [0,1]
                    if mode=='sparse':return [r.randrange(2)] if r.random()<0.45 else [0,1]
                    if mode=='linear':return [a^c]
                    if mode=='colour':return [(a+2*b)%3]
                    if mode=='contradiction':return [] if x==p else [0,1]
                    if mode=='late':return ([0,2] if d else [0]) if not (a*b^c) else ([1,2] if d else [1])
                order=r.sample(range(n),n)
                yield f'design_{mode}_{p}_{t}',p,n,[sum(1<<order[i] for i in row(x)) for x in range(1<<p)]
            # Ordinary discrete problems. Binary is only the input encoding.
            for j,mode in enumerate(['divisor','nearest','toll','split','threshold','share','delay','residue']):
                r=random.Random(735000+1000*p+100*t+j)
                k=p//2
                n=3 if mode in ('nearest','residue','share') else 2
                def choices(x):
                    a=x%(1<<k);b=x>>k
                    if mode=='divisor':return [int((b+1+t)%(a+1)==0)]
                    if mode=='nearest':
                        points=[0,2**(p-1)-t,2**p-1]
                        vals=[abs(x-s) for s in points]
                    if mode=='toll':vals=[2*a+t+1,b+2]
                    if mode=='split':return [int((a+b+t)>=(1<<k))]
                    if mode=='threshold':return [int((x+1)**2>=(2**p+t)**2//3)]
                    if mode=='share':vals=[abs(3*(a+1)-j*(a+b+2+t)) for j in (1,2,3)]
                    if mode=='delay':vals=[(a+1)*(b+1),a+b+3+t]
                    if mode=='residue':vals=[(x+1+t)%j for j in (2,3,5)]
                    return [i for i,v in enumerate(vals) if v<=min(vals)+t]
                order=r.sample(range(n),n)
                yield f'mixed_{mode}_{p}_{t}',p,n,[sum(1<<order[i] for i in choices(x)) for x in range(1<<p)]
def old():
    for f in ['inputs','fresh']:
        for key,D in json.loads(Path('inherited/'+f+'.json').read_text()).items():
            if D[2]<16:yield 'old_'+key,D
def bank():
    for k,p,n,V in fresh():yield k,[p,n,V]
    yield from old()
