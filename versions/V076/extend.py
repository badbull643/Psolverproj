from coefficients import *
def expanded(k,D,r):
    X,m,Y=D;n=max(x for x,y in X);t=int(k[-1]);xord=Random(7600000+2*10000+n*1000+t*100+11)
    a,b=xord.sample(range(2),2);O=xord.sample(range(2),2)
    def truth(x):return O[int((t+2)*x[a]+1>=3*x[b]+(n+1)//2)]
    assert all(w==1<<truth(x) for x,w in zip(X,Y))
    def fit():
        for h in range(1,2*n+1):
            for u,v in sorted([(i,j) for i,j in product(range(-h,h+1),repeat=2) if max(abs(i),abs(j))==h and (i>0 or i==0 and j>0)],key=lambda z:(sum(map(abs,z)),z)):
                s=[[u*x+v*y for (x,y),w in zip(X,Y) if w==(1<<i)] for i in (0,1)]
                for i in (0,1):
                    if max(s[i])<min(s[1-i]):return u,v,max(s[i]),i
    u,v,z,o=fit()
    q,l,h=r['plan']
    def guess(x):
        f,i,j=l if x[0]*q[0]+x[1]*q[1]<=q[2] else h
        return i if not f or x[f[0][1]]<=f[1] else j
    def simple(x):return o if u*x[0]+v*x[1]<=z else 1-o
    W=[x for x in product(range(1,2*n+1),repeat=2) if max(x)>n]
    return dict(params=[a,b,O,t,n],small=[u,v,z,o],total=len(W),tree_errors=[x for x in W if guess(x)!=truth(x)],small_errors=[x for x in W if simple(x)!=truth(x)])
def cached(D,mode,cache):
    M=build(D,'raw');X,A,V=M[:3];n=max(x[1] for x in X)
    K=Counter();skip=mode=='skip'
    a,w=child(M,V,K,skip)
    if a:return [None,a,a]
    if not skip and (n,mode) not in cache:
        U=directions(n)
        if mode=='small':
            def size(p):
                a,b=after(p,n)
                return max(a,abs(b)),a+abs(b)
            U.sort(key=size)
        cache[n,mode]=U
    p=None;j=0
    while True:
        if not skip:
            if j==len(cache[n,mode]):return None
            p=cache[n,mode][j];j+=1
        if (n,p) not in cache:
            a,b=after(p,n);Y=[a*x+b*y for x,y in X];T=sorted(range(len(X)),key=Y.__getitem__);P=[0]
            for i in T:P.append(P[-1]|(1<<i))
            cache[n,p]=(a,b,Y,T,P)
        a,b,Y,T,P=cache[n,p]
        l=0;r=len(X);W=Z=w
        while r-l>1:
            h=(r+l)//2;L,A1=child(M,P[h],K,skip)
            if not L:r=h;W=A1;continue
            R,A2=child(M,V^P[h],K,skip)
            if R:return [[a,b,Y[T[h-1]]],L,R]
            l=h;Z=A2
        if skip:
            p=beyond(X,W,Z,K)
            if p is None:return None
if __name__=='__main__':
    I={k:d for k,d in load('inputs').items() if len(d[0][0])==2};E=load('exact');R=load('coefficients')
    Z={k:expanded(k,D,R[k+':skip']) for k,D in I.items() if not E[k]['free'] and R[k+':skip']['plan']}
    for k,r in Z.items():print(k,r['params'],r['small'],r['total'],len(r['tree_errors']),len(r['small_errors']))
    save('extension',Z);T={};O={}
    for j in range(3):
        modes=['scan','skip','small'];C={a:{} for a in modes}
        for i,(k,D) in enumerate(I.items()):
            y=(i+j)%3
            for a in modes[y:]+modes[:y]:
                t=ns();w=cached(D,a,C[a]);validate(D,{'plan':w});u=ns()
                assert bool(w)==bool(R[k+':skip']['plan']);assert O.setdefault(k+':'+a,w)==w
                T.setdefault(k+':'+a,[]).append(u-t)
    for a in modes:print(a,[round(sum(t)/1e6,3) for t in zip(*(T[k+':'+a] for k in I))])
    save('cache_times',T);save('cache_plans',O)
