from collections import defaultdict,Counter
Z=defaultdict(Counter);ex={}
for l in open('results.txt'):
 name,*a=l.split()
 if name.startswith('pair'):continue
 i,T,V,D,R,L,G,v,r,p,s,N=map(int,a)
 for k in [name,'combined']:
    C=Z[k];C['n']+=1;C['states']+=N
    for z,x in [('one',T),('two',V),('rate',R),('height',L),('degree',G),('both',max(L,G))]:
        C[z]+=x==D
        if z not in ('one','two'):C[z+'cert']+=x==T
    C['rootMiss']+=not r and T>D;C['falseAlarm']+=v>0 and T==D
    C['improve']+=L>R;C['overdegree']+=L>G
    C['overdegreeExact']+=L==D>G;C['underdegree']+=L<G
    C['noBad']+=v==0;C['sumdefects']+=v;C['sub']+=s
    C['five']+=100*T<=105*L
 for tag,t in [('rootMiss',not r and T>D),('underdegree',L<G),('overdegree',L==D>G),('tooWeak',R<L<D),('falseAlarm',v>0 and T==D)]:
    if t:ex.setdefault(tag,l.strip())
for k,a in Z.items():print(k,dict(a))
print(ex)
C=Counter()
for a,b in zip(open('results.txt'),open('refine.txt'),strict=True):
 u=a.split();v=b.split();assert u[:2]==v[:2]
 if u[0].startswith('pair'):continue
 i,T,V,D,R,L,G,*_=map(int,u[1:])
 for j,x in enumerate(map(int,v[2:]),1):
    C['exact',j]+=x==D;C['cert',j]+=x==T;C['combined',j]+=max(x,G)==D
print(C)
