from bank import *
from engine import build,check,compile_all
from run import once
from time import perf_counter_ns as ns
from statistics import median
from audit import refs
import lazy
from collections import Counter
def fitone(D):
    X,m,Y=D;V=(1<<len(Y))-1;A=[sum(1<<x for x,w in enumerate(Y) if w>>i&1) for i in range(m)]
    P=compile_all(X);raw=[s for f,(v,r) in P.items() if f[0]=='raw' for t,s in r];allq=[s for v,r in P.values() for t,s in r]
    def child(S,Q):
        if any(not S&~a for a in A):return True
        for q in Q:
            if any(not S&q&~a for a in A) and any(not S&~q&~a for a in A):return True
        return False
    for q in raw:
        for l,r in [(q,V^q),(V^q,q)]:
            if child(l,raw) and child(r,allq):return True
    return False
def verify_delay(D):
    X,m,Y=D;M,Q=refs(X)
    # Independent via mistakes excluded by each side
    bad=[sum(1<<x for x,w in enumerate(Y) if not w>>i&1) for i in range(m)]
    V=(1<<len(X))-1
    def zones(adv):
        return {(a&s)|(b&~s) for f,P in Q.items() if adv or f[0]=='raw' for t,s in P for a in bad for b in bad}
    L=zones(False);R=zones(True)
    return any(any(not a&S for a in L) and any(not b&(V^S) for b in R) for f,P in Q.items() if f[0]=='raw' for t,s in P for S in [s,V^s])
if __name__=='__main__':
    I=load('inputs');A=load('exact');R=load('plans');Z={};T={};H={};Dly={}
    for rep in range(3):
        for i,(k,D) in enumerate(I.items()):
            arms=['bisect','learn','lazy'];n=(i+rep)%3
            for arm in arms[n:]+arms[:n]:
                if arm=='lazy':
                    t=ns();M=build(D,'learn');r=lazy.solve(M,'learn');check(D,r['plan']);dt=ns()-t
                    assert json.loads(json.dumps(r['plan']))==R[k+':learn']['plan']
                    assert Z.setdefault(k,r)==r
                else:r,d=once(D,arm);dt=sum(d)
                T.setdefault(k+':'+arm,[]).append(dt)
    for k,D in I.items():
        if A[k]['ordinary']:H[k]=True
        elif not A[k]['free']:H[k]=False
        else:
            t=ns();H[k]=fitone(D);Dly[k]=ns()-t;assert H[k]==verify_delay(D)
    print('deferred',sum(H.values()),sum(Dly.values())/1e6,Counter(k.split('_')[1] for k in H if H[k] and not A[k]['ordinary']))
    for a in arms:print(a,median(sum(col) for col in zip(*(T[k+':'+a] for k in I)))/1e6)
    print(sum((Counter(r['cost']) for r in Z.values()),Counter()))
    save('lazy_results',Z);save('delayed',H);save('second_times',dict(trial=T,delayed=Dly))
