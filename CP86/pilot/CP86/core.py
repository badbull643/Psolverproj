"""Leaves are argument positions. Every pair is NAND. No eval or host calls."""
from itertools import product
from heapq import heappush, heappop
import random

def apply(t, args, pair):
    if isinstance(t, int):
        return args[t]
    return pair(*(apply(x, args, pair) for x in t))

def bind(t, *args):
    return apply(t, args, lambda x,y:(x,y))

def size(t):
    return 0 if isinstance(t,int) else 1+sum(map(size,t))

def columns(n):
    return [(sum(((i>>j)&1)<<i for i in range(1<<n))) for j in range(n)]

def value(t, args, mask):
    return apply(t,args,lambda x,y:mask^(x&y))

def audit(t,n):
    # Independent scalar semantics, including validation of exported syntax.
    def bit(p,i):
        if type(p) is int and 0<=p<n:
            return bool(i & (1<<p))
        if type(p) not in (tuple,list) or len(p)!=2:
            raise ValueError('bad term')
        a,b=(bit(child,i) for child in p)
        return not (a and b)
    return sum(int(bit(t,i))<<i for i in range(1<<n))

def closure(gates, budget):
    # Incremental closure over ordered pairs with first semantic witness retained.
    bank=dict(zip(columns(2),range(2)))
    work=0
    while True:
        before=len(bank)
        for x,y in product(list(bank),repeat=2):
            for g in gates:
                if work+size(g)>budget:
                    return bank,work
                work+=size(g)
                z=value(g,(x,y),15)
                if z not in bank:
                    bank[z]=bind(g,bank[x],bank[y])
                if len(bank)==16:
                    return bank,work
        if len(bank)==before:
            return bank,work

def search(n,target,policy,library,budget,seed):
    """Best-first expansion. A term votes on rows of (candidate, goal, parent)."""
    mask=(1<<(1<<n))-1
    rng=random.Random(seed)
    bank={}
    queue=[]
    spent=0
    def insert(z,t,parent):
        nonlocal spent
        if z in bank:
            return
        if z!=target and policy is not None:
            if spent+size(policy)+1>budget:
                return
            spent+=size(policy)+1
            priority=value(policy,(z,target,parent),mask).bit_count()
        else:
            priority=0
        bank[z]=t
        heappush(queue,(-priority,len(bank),z))
    for j,v in enumerate(columns(n)):
        insert(v,j,v)
    while queue and target not in bank:
        _,_,x=heappop(queue)
        for y in list(bank):
            g=(0,1)
            if library and rng.randrange(2):
                g=rng.choice(library)
            args=(x,y,rng.choice(list(bank)))
            if spent+size(g)>budget:
                return None,spent
            spent+=size(g)
            z=value(g,args,mask)
            if z not in bank:
                insert(z,bind(g,*(bank[a] for a in args)),x)
            if z==target:
                return bank[z],spent
    return bank.get(target),spent
