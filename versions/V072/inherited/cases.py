from random import Random
from itertools import permutations
def bits(z):
    while z:
        b=z&-z
        yield b.bit_length()-1
        z-=b
def universe(kind,n):
    return (1<<(n if kind=='pick' else n*n))-1
def allobj(kind,n):
    if kind=='pick':
        for i in range(n):yield 1<<i
    if kind=='match':
        for p in permutations(range(n)):yield sum(1<<(i*n+j) for i,j in enumerate(p))
    if kind=='path':
        for k in range(n-1):
            for perm in permutations(range(1,n-1),k):
                p=(0,)+perm+(n-1,)
                yield sum(1<<(i*n+j) for i,j in zip(p,p[1:]))
def relabel(kind,n,p,rows,R):
    mask=R.randrange(1<<p);idx=R.sample(range(p),p)
    rows=[(sum((((x^mask)>>u)&1)<<i for i,u in enumerate(idx)),a) for x,a in rows]
    R.shuffle(rows)
    return [kind,n,p,rows]
def bank():
    # Three states share pairs but no triple. One distinguishing query suffices.
    yield 'triangle',['pick',3,2,[(0,3),(1,6),(2,5)]]
    for j,(kind,n) in enumerate([('pick',6),('match',4),('path',5)]):
        U=universe(kind,n);opts=list(allobj(kind,n))
        for i in range(4):
            R=Random(711031+100*j+i)
            p=8+i;N=12+4*i
            for mode in ['common','one','mixed','dense','alias','blind','empty','switch']:
                X=R.sample(range(1<<p),N);O=[]
                for t,x in enumerate(X):
                    if mode=='one':a=R.choice(opts)
                    elif mode=='dense':
                        a=U
                        for u in R.sample(list(bits(U)),2):a^=1<<u
                    else:
                        a=R.choice(opts)|R.choice(opts)
                        if mode=='common':a|=opts[0]
                        if mode=='switch':
                            a=opts[(x>>1&1) if x&1 else 2+(x>>2&1)]|R.choice(opts)
                    if mode=='alias':X[t]=(x>>1<<1)|((x>>1)&1)
                    O.append(a)
                if mode=='empty':O[0]=0
                if mode=='blind':
                    X[1]=X[0];O[0]=opts[0];O[1]=next(z for z in opts if not (z&opts[0]))
                if mode=='alias':X.append(X[0]);O.append(O[0])
                yield f'{kind}_{mode}_{i}',relabel(kind,n,p,list(zip(X,O)),R)
def stress():
    for m in range(2,7):
        for mode in ['pick','match','path','noise']:
            # pick: all possible strings represented by one-hot code.
            # match: disjoint K3 blocks. path: serial stages with three detours.
            k='pick' if mode=='noise' else mode
            n={'pick':3**m,'match':3*m,'path':4*m+1}[k]
            U=universe(k,n)
            if k=='match':U=sum(1<<(a*n+b) for a in range(n) for b in range(n) if a//3==b//3)
            if k=='path':U=sum((1<<((4*g)*n+4*g+t))|(1<<((4*g+t)*n+4*g+4)) for g in range(m) for t in [1,2,3])
            rows=[]
            for g in range(m):
                for t in range(3):
                    if k=='pick':lost=sum(1<<a for a in range(n) if a//(3**g)%3==t)
                    if k=='match':lost=1<<(3*g*n+3*g+t)
                    if k=='path':lost=1<<((4*g)*n+4*g+t+1)
                    rows.append((1<<(3*g+t),U^lost))
            p=3*m
            if mode=='noise':
                rows.extend((1<<(p+v),U) for v in range(3));p+=3
            yield mode+'_'+str(m),relabel(k,n,p,rows,Random(712301+100*m+len(mode)))
