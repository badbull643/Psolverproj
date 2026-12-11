import json,time,random,itertools,resource
from sympy import Matrix,ones,Rational,zeros
def sphere(P,J):
    a=P[J[0]]
    if len(J)==1:return a,[1]
    U=Matrix.hstack(*(P[i]-a for i in J[1:]))
    G=U.T*U
    if not G.det():return None
    v=G.inv()*G.diagonal().T/2
    return a+U*v,[1-sum(v)]+list(v)
def search(P,r):
    for k in range(1,len(P[0])+2):
        for J in itertools.combinations(range(len(P)),k):
            ans=sphere(P,J)
            if ans:
                m,w=ans
                if min(w)>0 and (m-P[J[0]]).dot(m-P[J[0]])>r:return J,m,w
    return None
def reference(P,r):
    # Solve equal distance equations in ambient coordinates via linear equations
    # plus projection to the affine hull, without testing barycentric signs.
    cover=set()
    for k in range(1,len(P[0])+2):
        for J in itertools.combinations(range(len(P)),k):
            a=P[J[0]]
            if k==1:m=a
            else:
                E=Matrix.vstack(*[(P[i]-a).T for i in J[1:]])
                if E.rank()!=k-1:continue
                M=E.col_join(Matrix.vstack(*(v.T for v in E.nullspace()))) if E.nullspace() else E
                rhs=Matrix([(P[i].dot(P[i])-a.dot(a))/2 for i in J[1:]]+[v.dot(a) for v in E.nullspace()])
                m=M.inv()*rhs
            cover.add(sum(1<<i for i,p in enumerate(P) if (p-m).dot(p-m)<=r))
    return min(((j.bit_count()) for j in range(1,1<<len(P)) if all(j&h!=j for h in cover)),default=0)
def compile(I):
    if len(I)==1:return I[0]
    L=I[:len(I)//2];R=I[len(I)//2:]
    return [[sum(terms[i][j] for i in L) for j in range(d+1)],compile(L),compile(R)]
rng=random.Random(3404);t=time.perf_counter();out=[];ts=tb=tc=0
for d in (2,3,4):
    for z in range(7):
        if z==0:
            P=[zeros(d,1)]+[Matrix.eye(d)[:,i] for i in range(d)]
            r=Rational(2*d-3,2*d-1)
        else:
            P=[Matrix([rng.randint(-3,3) for _ in range(d)]) for i in range(7)]
            r=Rational([2,8,11,14,19,40][z-1])
        st=time.perf_counter();ans=search(P,r);ts+=time.perf_counter()-st
        st=time.perf_counter();k=reference(P,r);tb+=time.perf_counter()-st
        assert k==(len(ans[0]) if ans else 0)
        row=dict(centres=[list(p) for p in P],radius_squared=r,s=k)
        if k:
            st=time.perf_counter();J,m,w=ans
            terms={}
            for i,v in zip(J,w):
                a=2*v*(m-P[i]);b=v*((m-P[i]).dot(m-P[i])-r)-a.dot(m)
                terms[i]=list(a)+[b]
            assert all(sum(u[j] for u in terms.values())==0 for j in range(d))
            assert sum(u[-1] for u in terms.values())>0
            tree=compile(J);row.update(J=J,m=list(m),w=w,tree=tree)
            for x in P+[m]:
                q=tree
                while isinstance(q,list):
                    a,l,h=q;q=l if sum(v*y for v,y in zip(a,list(x)+[1]))>0 else h
                assert (x-P[q]).dot(x-P[q])>r
            tc+=time.perf_counter()-st
        out.append(row)
json.dump(out,open('balls.json','w'),default=str)
print([r['s'] for r in out],ts,tb,tc,time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
