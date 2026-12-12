from generator import *
from time import perf_counter as now
import json,resource,platform
def certify(f,w,N):
    # No labels, formula, or query order passed to coefficient search.
    V=list(range(len(w)));a=f.copy();budget=5*N+4;trace=[]
    while True:
        m=len(V);b=a.copy()
        weight=np.zeros(len(a),dtype=np.uint8)
        for j,i in enumerate(V):
            view=b.reshape(-1,2,1<<j)
            view[:,1]^=view[:,0]
            weight.reshape(-1,2,1<<j)[:,1]+=w[i]
        P=np.flatnonzero(b);W=weight[P];D=int(W.max())
        ids=[];witnesses=[]
        for j,i in enumerate(V):
            Q=P[(P>>j&1)==0]
            if len(Q):
                q=int(Q[weight[Q].argmax()])
                witnesses.append([i,int(weight[q]),sum(1<<t for z,t in enumerate(V) if q>>z&1)])
                if int(weight[q])+w[i]>budget:continue
            ids.append(i)
        trace.append([budget,D,ids,witnesses])
        assert D==budget
        if len(ids)!=1:break
        i=ids[0];j=V.index(i)
        a=a.reshape(-1,2,1<<j)[:,0].flatten();V.pop(j);budget-=w[i]
        if not V:break
    return trace
def rows(f,N):
    # Recover row equality directly by grouping axes
    a=f.reshape((8,)*(2*N))
    M=a.transpose(tuple(range(1,2*N,2))+tuple(range(0,2*N,2))).reshape(8**N,-1)
    return [len(set(map(bytes,r))) for r in (M,M.T)]
def schedule(f,w,N):
    # Run the proposed program over the full cube. Branch on previously unread bits.
    def visit(x,used,c,task):
        if isinstance(task,int):
            assert c<=5*N+4
            return task,c
        j,left,right=task
        assert not used>>j&1
        return visit(x,used|1<<j,c+w[j],right if x>>j&1 else left)
    def flags(s,skip,tail):
        for i in range(s,2*N,2):
            if i!=skip:tail=(3*i+1,0,tail)
        return tail
    def active(s):
        p=0
        for i in reversed(range(s,2*N,2)):
            p=(3*i,p,(3*i+1,(3*i+2,0,1),0))
        return p
    p=0
    for i in reversed(range(2*N)):
        yes=flags(i%2,i,active(i+1))
        no=(3*i+2,0,flags(1-i%2,-1,1))
        p=(3*i,p,(3*i+1,no,yes))
    # Vectorized partition by program transcript, leaves cross-checked by direct lookup
    count=[0,0,0]
    def walk(X,used,c,p):
        if isinstance(p,int):
            assert (f[X]==p).all()
            count[0]+=len(X);count[1]+=1;count[2]=max(c,count[2]);return
        j,l,r=p;assert not used>>j&1
        A=X>>j&1
        for v,h in enumerate((l,r)):walk(X[A==v],used|1<<j,c+w[j],h)
    walk(np.arange(len(f),dtype=np.uint32),0,0,p)
    assert count[0]==len(f) and count[2]==5*N+4
    return count
if __name__=='__main__':
 print(platform.python_version(),np.__version__)
 for N in range(1,5):
    t=now();f,w=create(N);u=now();R=rows(f,N);v=now();P=schedule(f,w,N);a=now();H=certify(f,w,N);b=now()
    assert R==[3,3] and all(H[i][2]==[3*i] for i in range(2*N-3))
    print(N,R,P,[(d,I) for k,d,I,W in H],[u-t,v-u,a-v,b-a],resource.getrusage(0).ru_maxrss,flush=True)
    json.dump([w,R,P,H],open(f'witness{N}.json','w'))
