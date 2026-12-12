from inherited.validate import outcomes
def ones(x):
    while x:
        h=x&-x;yield h.bit_length()-1;x-=h
def cols(p):
    return [sum(1<<x for x in range(1<<p) if (x>>i)&1) for i in range(p)]
def compile_task(D):
    if len(D)==3:
        p,n,R=D
        V=(1<<(1<<p))-1
        ok=[sum(1<<x for x,r in enumerate(R) if r>>i&1) for i in range(n)]
        return p,V,cols(p),ok
    _,_,_,X,U,T=D;p=len(X);A=outcomes(D)
    V=(1<<(1<<p))-1;C=cols(p);ok=[V]*len(A)
    # Eliminate hidden variables. The surviving rhs denotes affine equations in readings.
    for loss,E in T:
        B={};S=V
        for a,b in list(E)+[(w,2<<i) for i,w in enumerate(X)]:
            while a:
                i=a.bit_length()-1
                if i not in B:B[i]=(a,b);break
                h,t=B[i];a^=h;b^=t
            else:
                F=V if b&1 else 0
                for i in ones(b>>1):F^=C[i]
                S&=~F
            if not S:break
        for j,w in enumerate(A):
            if loss&w:ok[j]&=~S
    return p,V,C,ok
