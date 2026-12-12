"""No field or order of the hidden group is supplied. U records row operations."""
from math import gcd
def certificate(n,A,limit=4096):
    m=len(A)
    H=[[int(x>>i&1) for x in A] for i in range(n)]
    U=[[int(i==j) for j in range(n)] for i in range(n)]
    stats=dict(work=n*(m+n),peak=1,rows=0,columns=0,rank=0,status='consistent')
    def note(L):
        stats['work']+=len(L)
        stats['peak']=max(stats['peak'],max((x.bit_length() for x in L),default=0))
        if stats['peak']>limit:raise OverflowError
    def swapcol(a,b):
        for v in H:v[a],v[b]=v[b],v[a]
        stats['work']+=n
    try:
        for k in range(min(n,m)):
            found=False
            for i in range(k,n):
                for j in range(k,m):
                    stats['work']+=1
                    if H[i][j]:found=True;break
                if found:break
            if not found:break
            if k!=i:H[i],H[k]=H[k],H[i];U[i],U[k]=U[k],U[i]
            if j!=k:swapcol(j,k)
            while True:
                for i in range(k+1,n):
                    stats['work']+=1
                    if not H[i][k]:continue
                    q=H[i][k]//H[k][k]
                    if q:
                        H[i]=[a-q*b for a,b in zip(H[i],H[k])]
                        U[i]=[a-q*b for a,b in zip(U[i],U[k])]
                        note(H[i]);note(U[i]);stats['rows']+=1
                    if H[i][k]:
                        H[i],H[k]=H[k],H[i];U[i],U[k]=U[k],U[i]
                        break
                else:
                    for j in range(k+1,m):
                        stats['work']+=1
                        if not H[k][j]:continue
                        q=H[k][j]//H[k][k]
                        if q:
                            for v in H:v[j]-=q*v[k]
                            note([v[j] for v in H]);stats['columns']+=1
                        if H[k][j]:
                            swapcol(j,k);break
                    else:break
            stats['rank']+=1
    except OverflowError:
        stats['status']='growth cap';return None,stats
    D=[abs(H[i][i]) if i<m else 0 for i in range(n)];B=[sum(v) for v in U]
    stats['work']+=n*n
    bad=[i for i in range(n) if (B[i]%D[i] if D[i] else B[i])]
    if not bad:return None,stats
    for q in range(2,limit+1):
        for i in bad:
            stats['work']+=1
            g=gcd(q,D[i])
            if B[i]%g:
                assert g==q
                stats['status']='obstruction';stats['modulus']=q
                return ['mod',q,[x%q for x in U[i]]],stats
    stats['status']='modulus cap';return None,stats
