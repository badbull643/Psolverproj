import random,time,json,resource
from collections import Counter
from functools import reduce
from operator import and_
from finite import restrict
clock=time.perf_counter
def build(r,k,rng):
    m=1<<r;n=r+k*m
    ids=list(range(n));rng.shuffle(ids)
    labels=list(range(m));rng.shuffle(labels)
    Z=[0]
    for i in ids[:r]:Z+=[x|(1<<i) for x in Z]
    P=[]
    for j,a in enumerate(labels):
        h=sum(1<<i for i in ids[r+k*j:r+k*(j+1)])
        sign=rng.choice([-1,1])
        for i,v in enumerate(Z):P.append((h|v,-sign if (a&i).bit_count()%2 else sign))
    rng.shuffle(P)
    return (n,m,P)
def bits(x):
    while x:
        q=x&-x;yield q;x-=q
class Cap(Exception):pass
def design(P,m,method):
    counts=Counter();t=clock()
    def rec(P,l):
        counts['nodes']+=1
        if len(P)==1:
            x,v=P[0];assert abs(v)==m
            return (x.bit_count(),[x,v])
        counts['splits']+=1;counts['terms']+=len(P)
        if counts['splits']>5000:raise Cap('node cap')
        if counts['terms']>2000000:raise Cap('term cap')
        if l>128:raise Cap('recursion cap')
        if method=='intersection':
            d=max(x.bit_count() for x,v in P)
            mask=reduce(and_,(x for x,v in P if x.bit_count()==d))
            if not mask:raise Cap('empty intersection')
            q=mask&-mask
        elif method=='influence':
            scores=Counter()
            for x,v in P:
                for a in bits(x):scores[a]+=v*v
            q=max(scores,key=lambda a:(scores[a],-a))
        else:
            # For a fixed mean, the two conditional means are mean +/- singleton.
            # Information gain increases with absolute singleton coefficient.
            u=0;val=0;q=0
            for x,v in P:
                u|=x
                if x.bit_count()==1 and (abs(v)>val or abs(v)==val and x<q):
                    val=abs(v);q=x
            if not q:q=u&-u
        a,A=rec(restrict(P,q,0),l+1);b,B=rec(restrict(P,q,1),l+1)
        return 1+max(a,b),[q,A,B]
    try:d,tree=rec(P,0);status='ok'
    except Cap as e:d=tree=None;status=str(e)
    return [status,d,dict(counts),clock()-t,tree]
def audit(tree,P):
    def rec(t):
        if len(t)==2:return {t[0]:t[1]},t[0].bit_count()
        q,L,R=t;A,a=rec(L);B,b=rec(R);V={}
        for s in A.keys()|B.keys():
            x=A.get(s,0);y=B.get(s,0)
            assert not s&q and (x+y)%2==0
            if x+y:V[s]=(x+y)//2
            if x-y:V[s|q]=(x-y)//2
        return V,1+max(a,b)
    C,d=rec(tree);assert C==dict(P)
    return d
if __name__=='__main__':
    start=clock();rng=random.Random(3802)
    D=[build(r,k,rng) for r in (2,3,5,7) for k in (2,4,8)]
    json.dump(D,open('polys.json','w'));print('generate/save',clock()-start)
    st=clock();D=json.load(open('polys.json'));print('read',clock()-st)
    results=[]
    for n,m,P in D:
        row={}
        for arm in ['intersection','influence','information']:
            a=design(P,m,arm)
            st=clock()
            if a[0]=='ok':assert audit(a[4],P)==a[1]
            a.append(clock()-st);row[arm]=a
        results.append(row)
        print(n,len(P),[(a[0],a[1],round(a[3],4)) for a in row.values()],flush=True)
    json.dump(results,open('trees.json','w'))
    for k in results[0]:print(k,sum(a[k][3] for a in results),sum(a[k][5] for a in results))
    print(clock()-start,resource.getrusage(0).ru_maxrss)
