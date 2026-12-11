"""Deterministic authored tasks; no learned library used in generation.
The split is by transformation system, not individual source/target pairs.
"""
import json, random, hashlib
from pathlib import Path
from conservation_base import Rule,identity,ONE,ZERO,mul,ev,features,bits
from engine import Boolean
from collections import deque
ROOT=Path(__file__).resolve().parent

def enc(r):return {'guard':sorted(r.guard),'outputs':[sorted(p) for p in r.outputs]}
def dec(d):return Rule(tuple(frozenset(p) for p in d['outputs']),frozenset(d['guard']))
def xor(*p):
    a=ZERO
    for b in p:a^=b
    return a

def make(kind,n,coords,variant):
    """Create rules, not proof proposals. Train/validation/test rule systems differ.
    For twist systems, flip input coordinates, adjusting the distinguished bit.
    Variants include simultaneous flips, swaps, and guarded flips.
    """
    rs=[]
    def emit(up,guard=ONE):
        out=list(identity(n))
        for i,p in up.items():out[i]=p
        rs.append(Rule(tuple(out),guard))
    X=lambda i:frozenset({1<<i})
    if kind=='or':
        a,b=coords
        if variant==0:
            # 01<->11 and 10<->11, via guarded flips.
            emit({a:X(a)^ONE},X(b));emit({b:X(b)^ONE},X(a))
        else:
            # Non-invertible updates plus swap; nonzero states remain connected.
            emit({a:X(a)^X(b)^(mul(X(a),X(b))),b:X(a)^X(b)})
            emit({a:X(b),b:X(a)})
            if variant==2:emit({a:ONE,b:X(b)},X(a))
    elif kind.startswith('twist'):
        a,*v=coords; m=sum(1<<i for i in v)
        def change(flips,guard=ONE):
            product=ONE
            for i in v:product=mul(product,X(i)^(ONE if i in flips else ZERO))
            emit({**{i:X(i)^ONE for i in flips},a:X(a)^frozenset({m})^product},guard)
        if variant==0:
            for i in v:change([i])
        elif variant==1:
            change(v)
            for i in v[:-1]:change([i])
        else:
            # Conditional flips on a nuisance bit, plus nuisance flips,
            # and permutations of the product factors.
            z=next(i for i in range(n) if i not in coords)
            for i in v:change([i],X(z))
            for i,j in zip(v,v[1:]):emit({i:X(j),j:X(i)})
    else:raise ValueError(kind)
    for i in range(n):
        if i not in coords:emit({i:X(i)^ONE})
    return tuple(rs)

def component(n,rs,s):
    seen={s};q=deque([s])
    while q:
        x=q.popleft()
        for r in rs:
            if r.enabled(x):
                y=r.apply(x)
                if y not in seen:seen.add(y);q.append(y)
    return seen

def build():
    data=[]; rng=random.Random(224031)
    # twist4 is a deliberately excessive degree-4 candidate: it sees training only.
    specs=[('train','or',4,0),('train','twist2',5,0),('train','twist3',6,0),('train','twist4',7,0),
           ('validation','or',7,1),('validation','twist2',8,1),('validation','twist3',9,1),
           ('holdout','or',10,2),('holdout','twist2',10,2),('holdout','twist3',11,2),
           ('holdout','or',12,1),('holdout','twist2',12,1),('holdout','twist3',12,1),
           ('holdout','twist4',10,2)]
    for k,(split,kind,n,v) in enumerate(specs):
        arity=2 if kind=='or' else 1+int(kind[-1]);coords=rng.sample(range(n),arity)
        rs=make(kind,n,coords,v)
        if split=='train':
            s=0;t=1<<coords[0]; pairs=[(s,t)]
        else:
            pairs=[]
            for _ in range(3):
                s=rng.randrange(1<<n);seen=component(n,rs,s)
                # sample both labels by independently computing concrete reachability
                other=sorted(set(range(1<<n))-seen)
                pairs.extend([(s,rng.choice(other)),(s,rng.choice(sorted(seen)))])
        queries=[]
        for s,t in pairs:queries.append({'s':s,'t':t,'reachable':t in component(n,rs,s)})
        data.append(dict(id=f'{split}-{k:02}',split=split,family=kind,n=n,rules=[enc(r) for r in rs],queries=queries))
    # extra holdout with no nonconstant conservation separator but reverse direction impossible
    n=8;out=list(identity(n));out[0]=ONE;rs=[Rule(tuple(out))]
    for i in range(1,n):
        out=list(identity(n));out[i]^=ONE;rs.append(Rule(tuple(out)))
    pairs=[(1,0),(0,1),(1,255),(255,0)]
    data.append(dict(id='holdout-directional',split='holdout',family='one_way',n=n,rules=[enc(r) for r in rs],queries=[dict(s=s,t=t,reachable=t in component(n,rs,s)) for s,t in pairs]))
    return data
if __name__=='__main__':
    data=build();p=ROOT/'split.json';p.write_text(json.dumps(data,indent=2)+'\n');(ROOT/'SPLIT.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  split.json\n');print([(s,sum(len(d['queries']) for d in data if d['split']==s)) for s in ('train','validation','holdout')])
