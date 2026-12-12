from bank import *
from engine import build,compile_all,check
from run import once
from time import perf_counter_ns as ns
from statistics import median
import lazy
from collections import Counter
def newcases():
    for d,n in [(2,11),(2,14),(3,7),(3,8)]:
        X=list(product(range(1,n+1),repeat=d))
        for j,mode in enumerate(('budget','ratio','clock','box','distance','stock','route','round','extreme','free')):
            for t in range(3):
                g=Random(7610000+d*10000+n*100+t*10+j);P=g.sample(range(d),d)
                m=2 if j<5 else 3;O=g.sample(range(m),m)
                def row(x):
                    a,b=x[P[0]],x[P[1]];c=x[P[2]] if d==3 else n//2
                    if j==0:return {int(a+2*b+c<=2*n+t)}
                    if j==1:return {int((t+2)*a>=b*c)}
                    if j==2:return {int((a+b)%(3+t)<2)}
                    if j==3:return {int(max(a,b)<=n-t-1 and min(a,b)>=2)}
                    if j==4:return {int((a-c)**2+(b-c)**2<=(n//2+t)**2)}
                    if j==5:w=[abs(a*b-(i+1)*n)+i*c for i in range(3)]
                    if j==6:w=[a+c,b+abs(a-b),2*b+c//2]
                    if j==7:w=[abs(a+b+c-z) for z in (n,2*n,3*n)]
                    if j==8:w=[-a,-b,-c]
                    if j==9:return {int(a>b) if c>t+1 else 2}
                    return {i for i,z in enumerate(w) if z<=min(w)+t}
                yield f'{mode}_{d}_{n}_{t}',[X,m,[sum(1<<O[i] for i in row(x)) for x in X]]
def test(I):
    R={};T={};B={};C={};arms=['bisect','learn','lazy']
    for j in range(3):
        cache={}
        for idx,(k,D) in enumerate(I.items()):
            dom=len(D[0])
            if dom not in cache:
                t=ns();cache[dom]=compile_all(D[0]);C.setdefault(dom,[]).append(ns()-t)
            i=(j+idx)%3
            for a in arms[i:]+arms[:i]:
                if a=='lazy':
                    t=ns();M=build(D,'learn');r=lazy.solve(M,'learn');check(D,r['plan']);dt=ns()-t
                else:
                    r,L=once(D,a);dt=sum(L)
                    z,s=once(D,a,cache[dom]);assert z['plan']==r['plan'];B.setdefault(k+':'+a,[]).append(sum(s))
                key=k+':'+a;T.setdefault(key,[]).append(dt);assert R.setdefault(key,r)==r
            assert R[k+':learn']['plan']==R[k+':lazy']['plan']
            assert bool(R[k+':learn']['plan'])==bool(R[k+':bisect']['plan'])
    save('confirm_results',R);save('confirm_times',dict(cold=T,reuse=B,build=C))
    for d in (0,2,3):
        S=[k for k,v in I.items() if not d or len(v[0][0])==d]
        print('dimension',d,len(S),sum(bool(R[k+':lazy']['plan']) for k in S))
        for a in arms:
            def total(t,j):return sum(t[k+':'+a][j] for k in S)
            times=[total(T,j)/1e6 for j in range(3)]
            warm=[(total(B,j)+sum(C[h][j] for h in {len(I[k][0]) for k in S}))/1e6 for j in range(3)] if a!='lazy' else []
            print(a,times,'reuse',warm,'work',sum((Counter(R[k+':'+a]['cost']) for k in S),Counter())['eval'])
if __name__=='__main__':
    t=ns();I=dict(newcases());print('gen', (ns()-t)/1e6);save('confirm_inputs',I);test(I)
