from random import Random
from itertools import product
from functools import lru_cache
from time import perf_counter_ns as clock
def bits(x):
    while x:
        b=x&-x
        yield b.bit_length()-1
        x-=b
def allmask(M):return (1<<len(M[0]))-1
def pre(A,U):
    return sum(1<<i for i,row in enumerate(A) if row&U)
def high(M):return int(2*sum(x.bit_count() for a in M for x in a)>=5*len(M[0]))
def linear(spec,d=3):
    return [[sum(1<<y for y in range(1<<d) if all(((a&x).bit_count()+(b&y).bit_count())%2==0 for a,b in eq))
            for x in range(1<<d)] for eq in spec]
families=['sparse','dense','layered','linear']
def data(test):
    r=Random(540001+test)
    for f in families[:4 if test else 2]:
        for i in range(64 if test else 48):
            spec=None
            if f=='linear':
                spec=[[[r.randrange(8),r.randrange(8)] for _ in range(3)] for j in range(2)]
                M=linear(spec)
            elif f=='layered':
                p=r.sample(range(10),10);spec=p
                M=[[sum(1<<j for j in range(10) if p[x]<p[j] and r.random()<.32) for x in range(10)] for _ in range(2)]
            else:
                prob=.093 if f=='sparse' else .165
                M=[[sum(1<<j for j in range(10) if r.random()<prob) for x in range(10)] for _ in range(2)]
            yield f,i,M,spec
def word_masks(M,seq):
    V={'':allmask(M)}
    for w in seq:V[w]=pre(M['AB'.index(w[0])],V[w[1:]])
    return V
words=[''.join(w) for k in range(1,5) for w in product('AB',repeat=k)]
def deps(w):return [w[i:] for i in range(len(w)-1,-1,-1)]
def train(S):
    hits=dict.fromkeys(words,0)
    for i,M in enumerate(S):
        F=allmask(M)
        for w,x in word_masks(M,words).items():
            if w:hits[w]|=sum((F^x)<<(10*a+100*i) for a in bits(x))
    cover=0;seq=[];picks=[]
    while len(seq)<8:
        best=-1
        for w in words:
            if w in seq:continue
            candidates=[u for u in deps(w) if u not in seq]
            if len(seq)+len(candidates)>8:continue
            m=cover
            for u in candidates:m|=hits[u]
            gain=(m^cover).bit_count()
            if gain/len(candidates)>best:
                win=w;val=m;extra=candidates;best=gain/len(candidates)
        picks.append([win,(val^cover).bit_count(),90*len(S)-cover.bit_count()])
        cover=val;seq+=extra
    return dict(seq=seq,packages=picks,n=len(S))
def random_order(r):
    seq={}
    while len(seq)<8:
        for u in deps(r.choice(words)):seq[u]=1
    return list(seq)[:8]
if __name__=='__main__':
    import json
    t=clock();S=[m for _,_,m,_ in data(False)]
    L={k:train([M for M in S if k=='pooled' or str(high(M))==k]) for k in ['0','1','pooled']}
    print(json.dumps(L,indent=1))
    with open('orders.json','w') as out:json.dump(L,out,sort_keys=True)
    print('train ns',clock()-t)
