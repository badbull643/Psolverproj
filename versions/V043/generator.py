import numpy as np
def create(N):
    # position 3t = selector, +1 flag, +2 payload
    n=6*N
    w=[v for t in range(2*N) for v in (1,3,2*N-t)]
    def side(x,h):
        J=range(h,2*N,2)
        if all(x>>(3*j+1)&1 for j in J):return 1
        for j in J:
            if (x>>(3*j))&1:return 2 if x>>(3*j+1)&3==2 else 0
        return 0
    def scatter(x,h):return sum(((x>>(3*i))&7)<<(6*i+3*h) for i in range(N))
    L=1<<(3*N)
    X,Y=[np.array([scatter(i,h) for i in range(L)],dtype=np.uint32) for h in (0,1)]
    a=np.array([side(int(x),0) for x in X],dtype=np.uint8)
    b=np.array([side(int(y),1) for y in Y],dtype=np.uint8)
    f=np.empty(1<<n,dtype=np.uint8)
    for x,i in zip(X,a):f[x|Y]=(i+b==3)
    return f,w
