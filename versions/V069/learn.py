"""Learners receive labelled pairs, never the objective or generator."""
from collections import Counter
from itertools import combinations
from syntax import reduce,extend
def canon(labels):
    d={};return [d.setdefault(x,len(d)) for x in labels]
def pairs(n):return list(combinations(range(n),2))
def quotient(X,H):
    B={}
    for i,j,sep in H:
        if not sep:extend(X[i]^X[j],B)
    L=[reduce(x,B) for x in X];N={L[i]^L[j] for i,j,s in H if s}
    return L,N,B
def implicit(X,H,mode,P):
    L,N,B=quotient(X,H)
    if 0 in N:return dict(state='conflict')
    F={};counts=Counter()
    for i,j in P:
        q=L[i]^L[j]
        if q and q not in N:
            F.setdefault(q,(i,j));counts[q]+=1
    if not F:return dict(state='unique',answer=canon(L))
    def weight(q):return counts[q]+sum(counts[q^z] for z in N)
    if mode=='failure':q=max(F,key=lambda q:(weight(q),counts[q]))
    elif mode=='bucket':q=max(F,key=counts.get)
    else:q=next(iter(F))
    return dict(state='ask',pair=F[q],ambiguity=sum(counts.values()),directions=len(F),
        rank=len(B),first=canon(L),second=canon([min(x,x^q) for x in L]),
        merged_if_same=weight(q),apart_count=counts[q])
def plain(n,H,P):
    X=list(range(n))
    for i,j,sep in H:
        if not sep:
            a,b=X[i],X[j]
            X=[a if x==b else x for x in X]
    neg={(X[i],X[j]) for i,j,s in H if s}
    if any(x==y for x,y in neg):return dict(state='conflict')
    for i,j in P:
        a,b=X[i],X[j]
        if a!=b and (a,b) not in neg and (b,a) not in neg:
            return dict(state='ask',pair=(i,j),first=canon(X),second=canon([b if x==a else x for x in X]))
    return dict(state='unique',answer=canon(X))
def catalogue(X,P):
    # Every subspace as a bit set of vectors. Collapse equal partitions on the actual domain.
    D={}
    for i,j in P:D.setdefault(X[i]^X[j],(i,j))
    masks=[1];seen={1};attempts=0
    for M in masks:
        for a in range(1,1<<max(X).bit_length()):
            if M>>a&1:continue
            attempts+=1;z=M;x=M
            while x:
                b=x&-x;x^=b;z|=1<<((b.bit_length()-1)^a)
            if z not in seen:seen.add(z);masks.append(z)
    support=sum(1<<x for x in D)
    valid=list(dict.fromkeys(M&support for M in masks))
    idx={a:sum(((M>>a)&1)<<k for k,M in enumerate(valid)) for a in D}
    return D,valid,idx,len(masks),attempts
def gbs(X,H,cat):
    D,valid,idx,*_=cat
    live=(1<<len(valid))-1
    for i,j,sep in H:
        m=idx[X[i]^X[j]]
        live&=~m if sep else m
    if not live:return dict(state='conflict')
    def chosen(bit):
        M=valid[(bit&-bit).bit_length()-1]|1
        return [next(i for i,y in enumerate(X) if M>>(y^x)&1) for x in X]
    n=live.bit_count()
    if n==1:return dict(state='unique',answer=chosen(live))
    q=min(D,key=lambda a:abs(n-2*(idx[a]&live).bit_count()))
    return dict(state='ask',pair=D[q],first=canon(chosen(live&idx[q])),second=canon(chosen(live&~idx[q])),worlds=n)
def decide(mode,n,X,P,cat,H):
    if mode=='plain':return plain(n,H,P)
    if mode=='balanced':return gbs(X,H,cat)
    return implicit(X,H,mode,P)
