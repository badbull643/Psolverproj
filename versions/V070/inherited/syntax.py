"""Packed binary observations. Normalise constants because only equality is observed."""
def coordinates(v):
    while v:
        x=v&-v
        yield x.bit_length()-1
        v^=x
def normalize(x,n):return x^((1<<n)-1) if x&1 else x
def packed(b):return normalize(sum(x<<i for i,x in enumerate(b)),len(b))
def pull(a,c):return normalize(sum(((c>>j)&1)<<i for i,j in enumerate(a)),len(a))
def push(a,w):
    out=0
    for i in coordinates(w):out^=1<<a[i]
    return out
def reduce(x,B):
    for p in sorted(B,reverse=True):
        if x>>p&1:x^=B[p]
    return x
def extend(x,B):
    y=reduce(x,B)
    if not y:return False
    B[y.bit_length()-1]=y
    return True
def rows(cols,n):
    return [sum(((c>>x)&1)<<j for j,c in enumerate(cols)) for x in range(n)]
def forward(A,b):
    c=packed(b);B={};cols=[];work=0
    if extend(c,B):cols.append(((),c))
    for w,v in cols:
        for i,a in enumerate(A):
            x=pull(a,v);work+=1
            if extend(x,B):cols.append(((i,)+w,x))
    return cols,rows([x for w,x in cols],len(b)),work
