"""Independent finite evaluation by columns and rows. Search all trees up to cap."""
from grammar import I, N, diag, cuts, FULL, pairs
def raw(V):
    return FULL & ~(cuts(diag(V[1]))|cuts(diag(V[2])))
def columns(A):
    return tuple(sum(b for b,x in zip(I,A) if x&bit) for bit in I)
def semantic(V,cap=4):
    seen={}
    layers=[[] for _ in range(cap+1)]
    calls=0
    score=0
    trace=[]
    ties=raw(V)
    def add(A,k):
        nonlocal score,calls
        if k:calls+=1
        if A not in seen:
            seen[A]=columns(A)
            layers[k].append(A)
            score|=cuts(diag(A))&ties
        if k and calls<=64:trace.append(score.bit_count())
    for A in V:add(A,0)
    summary=[]
    for k in range(1,cap+1):
        for A in layers[k-1]:add(seen[A],k)
        for j in range(k):
            for A in layers[j]:
                for B in layers[k-j-1]:
                    if A<B:add(tuple(x&y for x,y in zip(A,B)),k)
                    if A!=I and B!=I:
                        C=seen[B]
                        add(tuple(sum(bit for bit,y in zip(I,C) if x&y) for x in A),k)
        summary.append([len(seen),calls,score.bit_count()])
    return score,(trace+[score.bit_count()]*64)[:64],summary
def refine(V):
    channels=[*V[1:],*map(columns,V[1:])]
    labels=[(bool(r&b),bool(s&b)) for b,r,s in zip(*V)]
    rounds=0
    while True:
        keys={}
        out=[]
        for i in range(N):
            code=(labels[i],tuple(tuple(sorted(labels[j] for j,b in enumerate(I) if A[i]&b)) for A in channels))
            out.append(keys.setdefault(code,len(keys)))
        rounds+=1
        if len(set(out))==len(set(labels)):break
        labels=out
    return sum(1<<k for k,(x,y) in enumerate(pairs) if out[x]!=out[y])&raw(V),rounds
