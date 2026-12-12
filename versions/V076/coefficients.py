from bank import *
from engine import build,bits,low
from fractions import Fraction
from math import gcd
from time import perf_counter_ns as ns
from statistics import median
from collections import Counter
def directions(n):
    return [None]+sorted({Fraction(a,b) for a in range(1-n,n) for b in range(1,n)})
def after(f,n):
    if f is None:return 1,-n
    a,b=f.denominator*n,f.numerator*n+1
    g=gcd(a,b);return a//g,b//g
def child(M,S,K,witness):
    X,A,V,_,_,_,P,F,B,both=M;n=len(P);W=0
    K['child']+=1
    for i,a in enumerate(A):
        if not S&~a:return [None,i,i],0
    for i,j in combinations(range(len(A)),2):
        bad=S&~(A[i]|A[j])
        if bad:
            if witness:W|=bad&-bad
            continue
        H=both;tag=0
        for x in bits(S&(A[i]^A[j])):
            h=H&(B[x] if A[i]>>x&1 else ~B[x])
            if witness and h!=H:tag|=1<<x
            H=h
            if not H:break
        if H:
            q=low(H);return ([F[q],i,j] if q<n else [F[q-n],j,i]),0
        W|=tag
    return None,W
def beyond(X,W,Z,K):
    best=None
    for i in bits(W):
        x,y=X[i]
        for j in bits(Z):
            u,v=X[j];K['cross']+=1
            if y>v and (best is None or (u-x)*best.denominator<best.numerator*(y-v)):
                best=Fraction(u-x,y-v)
    return best
def solve(D,skip):
    M=build(D,'raw');X,A,V=M[:3];n=max(x[1] for x in X);K=Counter();log=[]
    def done(z):return dict(plan=z,cost=dict(K),trace=log)
    a,w=child(M,V,K,skip)
    if a:return done([None,a,a])
    if not skip:U=directions(n)
    p=None;j=0
    while True:
        a,b=after(p,n);K['orders']+=1
        Y=[a*x+b*y for x,y in X];assert len(set(Y))==len(Y)
        T=sorted(range(len(X)),key=Y.__getitem__);P=[0]
        for i in T:P.append(P[-1]|(1<<i))
        l=0;r=len(Y);W=Z=w
        while r-l>1:
            h=(r+l)//2;K['thresholds']+=1
            L,A1=child(M,P[h],K,skip)
            if not L:r=h;W=A1;continue
            R,A2=child(M,V^P[h],K,skip)
            if R:return done([[a,b,Y[T[h-1]]],L,R])
            l=h;Z=A2
        if skip:
            assert W and Z and W&P[r]==W and not Z&P[l]
            e=beyond(X,W,Z,K);assert e is None or e>Fraction(b,a)
            log.append([a,b,W,Z,[e.numerator,e.denominator] if e is not None else None])
            if e is None:return done(None)
            p=e
        else:
            j+=1
            if j==len(U):return done(None)
            p=U[j]
def validate(D,r):
    if not r['plan']:return
    q,L,H=r['plan']
    for x,y in zip(D[0],D[2]):
        h,i,j=L if not q or q[0]*x[0]+q[1]*x[1]<=q[2] else H
        assert y>>(i if not h or x[h[0][1]]<=h[1] else j)&1
if __name__=='__main__':
    I={k:d for k,d in load('inputs').items() if len(d[0][0])==2};E=load('exact');R={};T={}
    for j in range(3):
        for i,(k,D) in enumerate(I.items()):
            for a in (['skip','scan'] if (i+j)%2 else ['scan','skip']):
                t=ns();r=solve(D,a=='skip');validate(D,r);dt=ns()-t
                key=k+':'+a;assert R.setdefault(key,r)==r;T.setdefault(key,[]).append(dt)
            assert R[k+':skip']['plan']==R[k+':scan']['plan']
    save('coefficients',R);save('coeff_times',T)
    for a in ('scan','skip'):
        print(a,median(sum(t) for t in zip(*(T[k+':'+a] for k in I)))/1e6,sum((Counter(R[k+':'+a]['cost']) for k in I),Counter()))
    print(Counter((E[k]['ordinary'],bool(R[k+':skip']['plan'])) for k in I))
    print('new',[(k,R[k+':skip']['plan'][0]) for k in I if not E[k]['ordinary'] and R[k+':skip']['plan']])
