from audit import *
from functools import cache
def make(n,kind):
    A=[]
    def op(k,x,y=None):
        A.append([k,x] if y is None else [k,x,y]);return n+len(A)-1
    Z=op('^',0,0);U=op('!',Z)
    if kind in ('gt','carry','eq','dot'):
        v=U if kind=='eq' else Z
        for x in range(0,n,2):
            y=x+1
            if kind=='gt':v=op('|',op('&',x,op('!',y)),op('&',v,op('!',op('^',x,y))))
            if kind=='carry':v=op('|',op('&',x,y),op('&',v,op('^',x,y)))
            if kind=='eq':v=op('&',v,op('!',op('^',x,y)))
            if kind=='dot':v=op('^',v,op('&',x,y))
    elif kind=='maj':
        R=[U]+[Z]*(n//2+1)
        for i in range(n):
            for j in reversed(range(1,len(R))):R[j]=op('|',R[j],op('&',R[j-1],i))
        v=R[-1]
    elif kind.startswith('mod'):
        m=int(kind[-1]);R=[U]+[Z]*(m-1)
        for i in range(n):
            R=[op('|',op('&',op('!',i),R[j]),op('&',i,R[(j-(1<<i))%m])) for j in range(m)]
        v=R[0]
    else:
        v=Z
        for x in range(16):
            if int(kind)>>x&1:
                y=U
                for j in range(4):y=op('&',y,j if x>>j&1 else op('!',j))
                v=op('|',v,y)
    return [n,A,v,[1]*n]
def minimax_depth(n,F):
    X=(1<<(1<<n))-1
    Q=[sum(1<<x for x in range(1<<n) if x>>j&1) for j in range(n)]
    @cache
    def rec(S):
        if not S&F or S&F==S:return 0,0
        choices=[(1+max(rec(S&q)[0],rec(S&~q)[0]),1<<j) for j,q in enumerate(Q) if S&q and S&~q]
        m=min(x for x,q in choices);return m,sum(q for x,q in choices if x==m)
    z=rec(X);rec.cache_clear();return z
def stress(sizes):
    A=[];n=6+sum(sizes);i=6
    def op(k,x,y):
        A.append([k,x,y]);return n+len(A)-1
    def sw(a,l,r):return op('^',l,op('&',a,op('^',l,r)))
    def sel(a,l,r):return sw(a,sw(a+1,l,r),sw(a+1,r,l))
    L=[]
    for k in sizes:
        v=op('&',i,i+1)
        for j in range(i+2,i+k,2):v=op('^',v,op('&',j,j+1))
        i+=k;L.append(v)
    v=sel(0,sel(2,L[0],L[1]),sel(4,L[2],L[3]))
    return [n,A,v,[1]*n]
t=now();out={}
for n in (4,6,8,10):
    for k in ['gt','carry','eq','dot','maj','mod3','mod5']+(['24','965'] if n==4 else []):
        C=make(n,k);V,F=full(C);d,R=minimax_depth(n,F);o=list(range(n));Z=run(C,o,True)
        check(C,Z,V)
        D=BDD(o);u=D.compile(C)
        z=Z['cert'];s=f'{k}_{n}'
        if d==z['degree']:assert not R&~z['forced']
        out[s]=[C,d,R,depth(D,u),Z]
        print(s,d,R,depth(D,u),z['degree'],z['forced'],Z.get('stop',Z.get('verified')))
for I in [[k]*4 for k in (4,6,8,10)]+[[4,6,8,10]]:
    C=stress(I);r=run(C,grouped(C),True)
    out[str(I)]=[C,r];print(I,r['cert']['degree'],r['cert']['forced'],r.get('stop',r.get('verified')))
json.dump(out,open('transfer.json','w'))
print(now()-t,resource.getrusage(0).ru_maxrss)
