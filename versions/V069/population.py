"""Independent hidden coordinates. Only the pair answers leave the teacher."""
import random,itertools,json,hashlib
def rank(rows):
    piv={}
    for x in rows:
        while x:
            i=x.bit_length()-1
            if i not in piv:piv[i]=x;break
            x^=piv[i]
    return len(piv)
def complete(A,b):
    V=range(len(b));qs=[b];rows=[]
    for c in qs:
        v=sum((x^c[0])<<i for i,x in enumerate(c))
        if rank(rows+[v])>len(rows):
            rows.append(v)
            if len(rows)==len(V)-1:return True
            qs.extend(tuple(c[j] for j in a) for a in A)
    return False
def present(f,d,r):
    if f=='machine':
        n=d+1;X=[0]+[1<<i for i in range(d)]
        for tries in range(1,10001):
            A=[[r.randrange(n) for _ in X] for _ in range(2)]
            b=[r.randrange(2) for _ in X]
            if complete(A,b):break
        else:raise ValueError()
    else:
        m=d+(f=='edge')
        X=[x for x in range(1<<m) if f=='cube' or x.bit_count()==2]
        n=len(X);tries=1
        A=[[X.index(((x<<1)&((1<<m)-1))|(x>>(m-1))) for x in X],
           [X.index((x&~3)|((x&1)<<1)|((x>>1)&1)) for x in X]]
        b=[x&1 for x in X];X=[x% (1<<d) for x in X]
    p=r.sample(range(n),n);q=[p.index(i) for i in range(n)]
    r.shuffle(A)
    return [[q[g[i]] for i in p] for g in A],[b[i] for i in p],[X[i] for i in p],tries
def relation(X,W):
    return [sum(((x&w).bit_count()%2)<<i for i,w in enumerate(W)) for x in X]
def cases():
    for domain,f in enumerate(('cube','edge','machine')):
        for d in (4,5,6):
            for rep in range(3):
                seed=69000+100*domain+10*d+rep;r=random.Random(seed)
                A,b,X,tries=present(f,d,r);pairs=list(itertools.combinations(range(len(X)),2))
                tasks=[];seeds=r.sample(pairs,2)
                for k in (0,1,2,d-1,d):
                    W=[]
                    while len(W)<k:
                        w=r.randrange(1,1<<d)
                        if rank(W+[w])>len(W):W.append(w)
                    other=list(reversed(W))+[0]+([W[0]^W[-1]] if W else [])
                    L=relation(X,W);M=relation(X,other)
                    assert all((L[i]==L[j])==(M[i]==M[j]) for i,j in pairs)
                    tasks.append(dict(k=k,seeds=seeds,labels=L,source=W,aliases=other))
                tasks.append(dict(k='conflict',seeds=[seeds[0],seeds[0]],labels=X))
                if f=='cube':
                    i,j=r.choice(pairs);h,l=next((u,v) for u,v in pairs if (u,v)!=(i,j) and X[u]^X[v]==X[i]^X[j])
                    L=X[:];L[i]=L[j]
                    tasks.extend([dict(k='overt',seeds=[(i,j),(h,l)],labels=L),dict(k='silent',seeds=seeds,labels=L)])
                r.shuffle(tasks)
                yield dict(seed=seed,f=f,d=d,A=A,b=b,tries=tries,tasks=tasks)
def digest(c):return hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest()
if __name__=='__main__':print(digest(list(cases())))
