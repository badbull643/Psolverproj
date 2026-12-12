import numpy as np,time,resource,json
def create(k):
 n=2*k+3;T=5*k+8
 flag=[2]+[3]*(2*k)+[2,2]
 F=[sum(flag[h::2]) for h in (0,1)]
 w=[];I=[]
 for j in range(n):
    u=len(w);sel=j<=2*k
    I.append((u if sel else None,u+sel,u+sel+1))
    if sel:w.append(1)
    w.extend([flag[j],T-j-int(sel)-flag[j]-F[1-j%2]])
 assert min(w)>0
 X=np.arange(1<<len(w),dtype=np.uint32);g=[]
 for h in (0,1):
    U=np.ones(len(X),dtype=bool);A=np.zeros(len(X),dtype=bool)
    for j in reversed(range(h,n,2)):
        x,b,z=I[j];B=(X>>b&1)>0
        U &= B
        A=np.where(True if x is None else X>>x&1,(~B)&(X>>z&1>0),A)
    assert not (U&A).any()
    g.append(U.astype(np.uint8)+2*A)
 f=(g[0]+g[1]==3).astype(np.uint8)
 M=sum(1<<i for j in range(0,n,2) for i in I[j] if i!=None)
 p=X[(X&~np.uint32(M))==0];q=X[(X&M)==0]
 R=f[p[:,None]|q[None,:]]
 assert len(set(map(bytes,R)))==len(set(map(bytes,R.T)))==3
 return f,w,I
def plan(k,I):
 def flags(side,skip,v):
    for j in range(side,len(I),2):
        if j!=skip:v=(I[j][1],0,v)
    return v
 def scan(start):
    p=0
    for j in reversed(range(start,len(I),2)):
        x,b,z=I[j];v=(b,(z,0,1),0)
        p=v if x==None else (x,p,v)
    return p
 # On all selector misses, odd's terminal event is next. A failed
 # odd U check makes even A irrelevant. No selector at either terminal.
 p=0
 for j in reversed(range(2*k+2)):
    x,b,z=I[j]
    v=(b,(z,0,flags(1-j%2,None,1)),flags(j%2,j,scan(j+1)))
    p=v if x==None else (x,p,v)
 return p
def check(f,w,I,P,k):
 T=5*k+8
 def walk(p,X,b,c):
    if isinstance(p,int):
        assert (f[X]==p).all()
        return c
    j,l,r=p;assert not b>>j&1
    return max(walk(a,X[(X>>j&1)==y],b|1<<j,c+w[j]) for y,a in enumerate((l,r)))
 assert walk(P,np.arange(len(f),dtype=np.uint32),0,0)==T
 trace=[];V=list(range(len(w)))
 for t in range(2*k+1):
    D=f.copy();W=np.zeros(len(f),dtype=np.uint8)
    for j,i in enumerate(V):
        a=D.reshape(-1,2,1<<j);a[:,1]^=a[:,0]
        W.reshape(-1,2,1<<j)[:,1]+=w[i]
    A=np.flatnonzero(D)
    assert W[A].max()==T-t
    options=[i for j,i in enumerate(V) if W[A[A>>j&1==0]].max(initial=0)+int(w[i])<=T-t]
    trace.append(options)
    if t==2*k:break
    if t==2*k-1:
        assert all(i in I[t] for i in options) and I[t][0] in options
        break
    assert options==[I[t][0]],(k,t,w,options,A,W[A])
    j=V.index(options[0]);V.pop(j);f=f.reshape(-1,2,1<<j)[:,0].flatten()
 return trace
if __name__=='__main__':
 t=time.perf_counter()
 for k in (1,2):
    f,w,I=create(k);P=plan(k,I);H=check(f,w,I,P,k)
    print(k,len(f),w,sum(w),H,time.perf_counter()-t,resource.getrusage(0).ru_maxrss,flush=True)
    json.dump([w,I,P,H],open('tight'+str(k)+'.json','w'))
