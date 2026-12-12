"""Incidence-only witness search, term synthesis, and degree-two parity proof."""
from engine import ids
from check64 import signed

class Limit(Exception):pass
def charge(C,name,k=1):
    C[name]+=k;C['extra']+=k
    if C['extra']>4000000:raise Limit

def integer(S,A,C):
    # Integer row and column operations. Track inverse substitution by a log.
    J=[j for j,a in enumerate(A) if a&S==a];I=list(ids(S))
    m=len(J);n=len(I);charge(C,'zinit',len(A)+n*(m+1))
    H=[[int(A[j]>>i&1) for j in J]+[1] for i in I]
    log=[]
    def watch(x):
        b=abs(x).bit_length();C['peak']=max(C['peak'],b)
        if b>64:raise Limit
        return x
    def sub(a,q,b):
        charge(C,'zops',2)
        return watch(a-watch(q*b))
    rank=0
    for k in range(min(n,m)):
        for i in range(k,n):
            for j in range(k,m):
                charge(C,'zscan')
                if H[i][j]:break
            else:continue
            break
        else:break
        H[k],H[i]=H[i],H[k]
        if j!=k:
            charge(C,'zops',n)
            for h in H:h[j],h[k]=h[k],h[j]
            log.append((j,k,None))
        while True:
            for i in range(k+1,n):
                charge(C,'zscan')
                if not H[i][k]:continue
                q=H[i][k]//H[k][k];charge(C,'zops')
                if q:
                    for t in range(k,m+1):H[i][t]=sub(H[i][t],q,H[k][t])
                if H[i][k]:
                    H[i],H[k]=H[k],H[i];break
            else:
                for j in range(k+1,m):
                    charge(C,'zscan')
                    if not H[k][j]:continue
                    q=H[k][j]//H[k][k];charge(C,'zops')
                    if q:
                        for h in H:h[j]=sub(h[j],q,h[k])
                        log.append((j,k,q))
                    if H[k][j]:
                        charge(C,'zops',n)
                        for h in H:h[j],h[k]=h[k],h[j]
                        log.append((j,k,None));break
                else:break
        rank+=1
    x=[0]*m;charge(C,'zops',n+m+len(A))
    for i,h in enumerate(H):
        if i>=rank:
            if h[-1]:return
        else:
            if h[-1]%h[i]:return
            x[i]=watch(h[-1]//h[i])
    for j,k,q in reversed(log):
        charge(C,'zops')
        if q is None:x[k],x[j]=x[j],x[k]
        else:x[k]=sub(x[k],q,x[j])
    z=[0]*len(A)
    for i,j in enumerate(J):z[j]=x[i]
    charge(C,'witness_check',signed(S,A,z))
    return z

def synth(A,n,z,C,D,affine=False):
    # Truth vector positions 00,01,10,11. BFS by expression height.
    T={12:'a',10:'b'}
    while True:
        old=list(T)
        for x in old:
            charge(C,'terms');T.setdefault(15^x,['~',T[x]])
            for y in old:
                charge(C,'terms');T.setdefault(x^y,['^',T[x],T[y]])
                if not affine:
                    charge(C,'terms');T.setdefault(x|y,['|',T[x],T[y]])
        for f in list(T)[len(old):]:
            # Apply one function to each summand and to the target constant.
            # Test transport on two singletons of a 2-option obligation.
            charge(C,'terms',8)
            v=[(f>>j)&1 for j in range(4)]
            if any(v[a]+v[a+1]!=v[a+1] for a in (0,2)):continue
            # Does the conflict-reduced lift of this particular witness fail?
            for j,w in enumerate(z):
                charge(C,'probe')
                if not w%2:continue
                R=[0]*n;charge(C,'probe',n)
                for k,b in enumerate(A):
                    charge(C,'probe')
                    if not z[k]%2:continue
                    u=v[1] if j!=k and A[j]&b else v[3]
                    for i in ids(b):R[i]^=u;charge(C,'probe')
                for i,x in enumerate(R):
                    charge(C,'probe')
                    if x!=v[3]:
                        D.update(term=T[f],failure=[i,j],truth=v)
                        return v
        if len(T)==len(old):return

def quadratic(n,A,C,form=(0,0,0,1)):
    # Each expression is c*b XOR d*a*b. Only disjoint off-diagonal pairs live.
    c=form[1];d=c^form[3];assert d==1 and not form[0] and not form[2]
    m=len(A);L=[[] for i in range(n)];B={};pairs={};rows=[]
    for k,a in enumerate(A):
        for i in ids(a):L[i].append(k);charge(C,'build')
    def width(x):return max(1,(x.bit_length()+63)//64)
    for j in range(-1,m):
        for i,l in enumerate(L):
            r=1 if j<0 else (1<<(j+1))|c
            charge(C,'build',width(r))
            for k in l:
                charge(C,'build')
                if j<0 or c:
                    charge(C,'build',max(width(r),1+(k+1)//64));r^=1<<(k+1)
                if j<0:continue
                if k==j:t=k+1
                elif A[k]&A[j]:continue
                else:t=pairs.setdefault((min(j,k),max(j,k)),m+1+len(pairs))
                charge(C,'build',max(width(r),1+t//64));r^=1<<t
            C['pair_peak']=max(C['pair_peak'],r.bit_length())
            h=1<<len(rows);rows.append((i,j));charge(C,'build',width(h))
            while r>1:
                b=r.bit_length()
                if b not in B:B[b]=(r,h);break
                u,v=B[b];charge(C,'reduce',width(r)+max(width(h),width(v)))
                r^=u;h^=v
            if r==1:
                charge(C,'extract',width(h)+h.bit_count())
                if c:
                    for t in list(ids(h)):
                        if t>=n:h^=1<<rows[t][0];charge(C,"extract",width(h))
                return ["quad",[list(rows[t]) for t in ids(h)]]
