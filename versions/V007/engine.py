"""Exact bounded binary syndrome search. A selected feature set must XOR to target.
Rows may be derived by linear combinations; no LLM or hidden witness is needed.
"""
from collections import Counter,deque
from functools import lru_cache
import time, random, math

def bits(x):
    while x:
        b=x&-x;yield b.bit_length()-1;x^=b

def syndrome(cols,support):
    z=0
    for i in bits(support):z^=cols[i]
    return z

def valid(t,x):return x is not None and 0<=x<1<<len(t['columns']) and x.bit_count()<=t['bound'] and syndrome(t['columns'],x)==t['target']

def equations(t):
    return [(sum(1<<i for i,c in enumerate(t['columns']) if c>>j&1),t['target']>>j&1) for j in range(t['rows'])]

def rref(rows,n):
    a=[(s|(b<<n)) for s,b in rows];k=0
    for j in range(n+1):
        q=next((i for i in range(k,len(a)) if a[i]>>j&1),None)
        if q is None:continue
        a[k],a[q]=a[q],a[k]
        for i in range(len(a)):
            if i!=k and a[i]>>j&1:a[i]^=a[k]
        k+=1
    return sorted(set((v&((1<<n)-1),v>>n) for v in a if v))

def derive(rows,mode,n):
    if mode=='raw':return sorted(set(rows))
    if mode=='canonical':return rref(rows,n)
    if mode=='pair':
        base=sorted(set(rows)); extra={(a^c,b^d) for i,(a,b) in enumerate(base) for c,d in base[i+1:] if (a^c).bit_count()<max(a.bit_count(),c.bit_count())}
        return sorted(set(base)|extra)
    raise ValueError(mode)

class Cap(Exception):pass

def search(t,mode='raw',rank='gain',cap=300000,partition=True,oracle=None,collect=False):
    """Branch on first selected candidate of an odd row; earlier alternatives excluded.
    Explicit work counts are row scans, candidate scores, derived row pair checks and updates.
    Cap is an abstract operation cap, not an equal-FLOP measure.
    """
    start=time.perf_counter_ns();n=len(t['columns']);bound=t['bound'];allmask=(1<<n)-1
    eq=equations(t);rows=derive(eq,mode,n);w=Counter(setup_rows=len(eq)*n)
    if mode=='pair':w['derived_pairs']=len(eq)*(len(eq)-1)//2
    if mode=='canonical':w['canonical_upper']=len(eq)*n # declared upper proxy, not exact
    w['stored_rows']=len(rows);dead=set();decisions=[];nodes=0;forced_in=forced_out=0;maxdepth=0
    def charge(k,v=1):
        w[k]+=v
        if sum(w.values())>cap:raise Cap
    def visit(S,A):
        nonlocal nodes,forced_in,forced_out,maxdepth
        nodes+=1;charge('nodes');maxdepth=max(maxdepth,S.bit_count())
        while True:
            if S.bit_count()>bound:return None
            key=(S,A)
            if key in dead:return None
            odd=[];force1=force0=0
            for row,b in rows:
                charge('row_scans');r=(row&S).bit_count()%2^b;c=row&A
                if not c:
                    if r:return None
                elif c&(c-1)==0:
                    if r:force1|=c
                    else:force0|=c
                if r:odd.append(c)
            if force1&force0:return None
            if not odd:return S
            if force1 or force0:
                forced_in+=force1.bit_count();forced_out+=force0.bit_count();S|=force1;A&=~(force1|force0);charge('propagations',(force1|force0).bit_count());continue
            break
        # Disjoint violated supports each need a distinct additional selected feature.
        odd.sort(key=lambda m:(m.bit_count(),m));used=0;lb=0
        for c in odd:
            charge('packing_checks')
            if not c&used:used|=c;lb+=1
        if S.bit_count()+lb>bound:return None
        c=odd[0];choices=list(bits(c));scores={}
        for i in choices:
            if rank=='index':scores[i]=0
            else:
                # Count net parity corrections, including even rows which would be disturbed.
                score=0
                for row,b in eq:
                    charge('score_checks')
                    if row>>i&1:score+=1 if ((row&S).bit_count()%2^b) else -1
                scores[i]=score
        if rank=='oracle':
            # Offline upper bound on ranking quality: all exact feasible supports known.
            scores={i:int(any((x&S)==S and not x&~(S|A) and x>>i&1 for x in oracle)) for i in choices}
        choices.sort(key=lambda i:(-scores[i],i));prev=0
        if collect and len(decisions)<100:decisions.append(dict(selected=S,available=A,choices=choices,scores=scores))
        for i in choices:
            charge('branches');bit=1<<i
            ans=visit(S|bit,A&~(bit|prev))
            if ans is not None:return ans
            if partition:prev|=bit
        dead.add((S,A));return None
    try:
        if sum(w.values())>cap:raise Cap
        x=visit(0,allmask);status='solved' if x is not None else 'excluded-within-bound'
        if x is not None:assert valid(t,x)
    except Cap:x=None;status='unknown'
    return dict(status=status,support=x,nodes=nodes,work=dict(w),work_total=sum(w.values()),forced_in=forced_in,forced_out=forced_out,wall_ns=time.perf_counter_ns()-start,decisions=decisions)

def affine(t,cap=1<<20,keep=False):
    """Independent full Gaussian elimination + affine nullspace enumeration in Gray order.
    Exact minimum if complete; not the branch search algorithm.
    """
    start=time.perf_counter_ns();n=len(t['columns']);a=rref(equations(t),n)
    if (0,1) in a:return dict(status='inconsistent',minimum=None,support=None,solutions=[],enumerated=0,nullity=None,wall_ns=time.perf_counter_ns()-start)
    pivot={next(bits(s)):(s,b) for s,b in a};free=[i for i in range(n) if i not in pivot]
    x=sum(b<<i for i,(s,b) in pivot.items());vectors=[(1<<j)|sum(((s>>j)&1)<<i for i,(s,b) in pivot.items()) for j in free];best=x;sol=[];count=min(cap,1<<len(free))
    for k in range(count):
        if k:x^=vectors[(k&-k).bit_length()-1]
        if x.bit_count()<best.bit_count():best=x
        if keep and x.bit_count()<=t['bound']:sol.append(x)
    assert syndrome(t['columns'],best)==t['target']
    complete=count==1<<len(free)
    return dict(status='exact' if complete else 'capped',minimum=best.bit_count() if complete else None,best_weight=best.bit_count(),support=best,solutions=sol,enumerated=count,nullity=len(free),wall_ns=time.perf_counter_ns()-start)

def graph_exact(t):
    """Exact minimum T-join for size-two columns (unit cost), via shortest paths + pairing DP."""
    start=time.perf_counter_ns();adj=[[] for _ in range(t['rows'])]
    for i,c in enumerate(t['columns']):
        if c.bit_count()!=2:return None
        u,v=bits(c);adj[u].append((v,i));adj[v].append((u,i))
    odd=list(bits(t['target']));paths={};dist={}
    for u in odd:
        q=deque([u]);d={u:0};p={u:0}
        while q:
            v=q.popleft()
            for z,i in adj[v]:
                if z not in d:d[z]=d[v]+1;p[z]=p[v]^(1<<i);q.append(z)
        for v in odd:
            if v in d:dist[u,v]=d[v];paths[u,v]=p[v]
    @lru_cache(None)
    def match(mask):
        if not mask:return (0,0)
        i=next(bits(mask));rest=mask^(1<<i);best=(math.inf,0)
        for j in bits(rest):
            if (odd[i],odd[j]) not in dist:continue
            d,p=match(rest^(1<<j));z=d+dist[odd[i],odd[j]]
            if z<best[0]:best=(z,p^paths[odd[i],odd[j]])
        return best
    d,x=match((1<<len(odd))-1)
    if d==math.inf:return dict(status='inconsistent',minimum=None,support=None,wall_ns=time.perf_counter_ns()-start)
    assert syndrome(t['columns'],x)==t['target'] and x.bit_count()==d
    return dict(status='exact',minimum=d,support=x,wall_ns=time.perf_counter_ns()-start)

def mix(t,seed):
    """Invertible row additions and swaps, changing equations but not feasible supports."""
    rng=random.Random(seed);n=len(t['columns']);r=equations(t);m=len(r)
    for _ in range(4*m):
        i,j=rng.sample(range(m),2);a,b=r[i];c,d=r[j];r[i]=(a^c,b^d)
    rng.shuffle(r)
    return dict(t,columns=[sum(((s>>i)&1)<<j for j,(s,b) in enumerate(r)) for i in range(n)],target=sum(b<<j for j,(s,b) in enumerate(r)))
