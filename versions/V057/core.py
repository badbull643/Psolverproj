"""V57 finite structures, generated rules and separately defined external tasks."""
from pathlib import Path
from functools import lru_cache
from random import Random
from math import lcm
from time import perf_counter_ns as now
import json
def save(f,x):Path(f).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def load(f):return json.loads(Path(f).read_text())
def bits(x):
    while x:
        b=x&-x;yield b.bit_length()-1;x-=b
def sub(a,b):return a&b==a
def inputs(name):
    if name=='sets':return sorted(range(64),key=lambda a:(a.bit_count(),a)),6
    assert name=='linear'
    # Nonzero vectors 1..15 have bits 0..14. Add a generator to a subspace.
    done={0};todo=[0]
    while todo:
        x=todo.pop()
        for p in range(1,16):
            if x>>(p-1)&1:continue
            w=x|(1<<(p-1))|sum(1<<(((i+1)^p)-1) for i in bits(x))
            if w not in done:todo.append(w);done.add(w)
    return sorted(done,key=lambda a:(a.bit_count(),a)),15
def catalogue(name):
    D,n=inputs(name);top=D[-1]
    coat=[j for j,x in enumerate(D[:-1]) if all(x==y or not sub(x,y) for y in D[:-1])]
    base={};signed={}
    for P in D:
        for b in [0]+[1<<i for i in bits(top^P)]:
            f=sum(1<<j for j,x in enumerate(D) if sub(P,x) and not b&x)
            (signed if b else base).setdefault(f,[(P,b)])
    assert set(base).isdisjoint(signed)
    allrules={};kinds=[];sizes=[]
    for g,terms in enumerate([base,signed,base,base|signed]):
        s=len(allrules)
        if g<2:allrules.update(terms)
        else:
            row=list(terms)
            for i,f in enumerate(row):
                for a in row[:i]:
                    if f|a not in allrules:allrules[f|a]=terms[a]+terms[f]
        sizes.append(len(allrules)-s);kinds+=[g]*sizes[-1]
    z=lcm(*sizes)
    prior=[a*z//b for a,b in zip([4,2,2,1],sizes)]
    return dict(name=name,D=D,n=n,coat=coat,F=list(allrules),expr=list(allrules.values()),group=kinds,sizes=sizes,prior=prior)
def external(name):
    D,n=inputs(name)
    ranks=[x.bit_count() if name=='sets' else (x.bit_count()+1).bit_length()-1 for x in D]
    for k in range(max(ranks)+1):
        yield 'rank_at_least_'+str(k),sum(1<<i for i,r in enumerate(ranks) if r>=k)
        yield 'rank_eq_'+str(k),sum(1<<i for i,r in enumerate(ranks) if r==k)
    yield 'rank_odd',sum(1<<i for i,r in enumerate(ranks) if r%2)
    for j,v in enumerate(D):
        yield 'comparable_'+str(j),sum(1<<i for i,x in enumerate(D) if sub(v,x) or sub(x,v))
