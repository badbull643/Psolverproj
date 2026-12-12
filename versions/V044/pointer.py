from time import perf_counter
import resource,json
# Heap root 1. Program is generated from the previous replies.
def ask(m,s,T):
 i=1
 for depth in range(2*m+1):
    if depth%4==1 and depth<4*s:
        for child in [2*i,2*i+1]:
            if child not in T:return child
    if i not in T:return i
    if depth==2*m:return -1-T[i]
    i=2*i+T[i]
def check(m,s):
    T={};Z=[0,0,0]
    def rec(h,k):
        i=ask(m,s,T)
        if i<0:
            u=1
            while u<4**m:u=2*u+T[u]
            assert -1-i==T[u]
            Z[0]+=1;Z[1]=max(Z[1],len(T));Z[2]=max(Z[2],k);return
        inside=i.bit_length()%2
        assert i not in T
        for v in (0,1):
            T[i]=v;rec(inside,k+int(h and not inside));del T[i]
    rec(0,0)
    assert Z[1:]==[2*m+1+s,m-s]
    return Z
# Independent all-order minimax for depth 3, including arbitrary out-of-order probes.
def small():
 from search import study
 F=[]
 for x in range(128):
    u=1
    for i in range(2):u=2*u+((x>>(u-1))&1)
    F.append(x>>(u-1)&1)
 d,z,E,*dt=study(bytes(F),(1,)*7,[(0,3,4,5,6)])
 print(d,z,E[0][1],dt,flush=True)
 assert d==3 and E[0][1][0]>d
if __name__=='__main__':
 t=perf_counter();small()
 H=[[m,s,*check(m,s)] for m in range(1,8) for s in range(m//2+1)]
 json.dump(H,open('pointer.json','w'));print(len(H),sum(x[2] for x in H),H[-1],perf_counter()-t,resource.getrusage(0).ru_maxrss)
