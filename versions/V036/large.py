import json,time,resource
from functools import reduce
from operator import xor,and_
clock=time.perf_counter
def graph(A):
    endpoints={}
    for i,r in enumerate(A):
        v=r>>1
        while v:
            x=v&-v;v-=x
            endpoints.setdefault(x,[]).append(i)
    E=[{} for i in A]
    for v,(i,j) in endpoints.items():
        E[i][j]=E[j][i]=E[i].get(j,0)|v
    assert len(endpoints)==max(r>>1 for r in A).bit_length() and sum(map(len,E))==2*(len(A)-1)
    return E
def split(E,I):
    root=I[0];allowed=set(I);seq=[root];p={root:None};sizes={i:1 for i in I}
    for i in seq:
        for v in E[i]:
            if v in allowed and v!=p[i]:
                assert v not in p
                seq.append(v);p[v]=i
    assert len(seq)==len(I)
    for i in seq[:0:-1]:sizes[p[i]]+=sizes[i]
    v=min(seq[1:],key=lambda j:abs(len(I)-2*sizes[j]))
    return E[v][p[v]]
def component(E,I,q):
    S=set(I);queue=[I[0]];S.remove(I[0])
    for i in queue:
        for j,z in E[i].items():
            if j in S and z!=q:S.remove(j);queue.append(j)
    assert S
    return queue,sorted(S)
def plan(A,mode):
    E=graph(A) if mode!='rows' else None
    def rec(I,paid,B,context):
        if len(I)==1:return I[0]
        if mode=='rows' or len(I)==2:L,H=I[::2],I[1::2]
        elif mode=='sat' and len(I)==4:
            C=next(i for i in I if ((A[i]>>1)&~paid).bit_count()==B)
            H=[i for i in I if i!=C];L,H=H[:2],[H[-1],C]
        else:
            if mode=='sat' and len(I)>4:
                tight=[(A[i]>>1)&~paid for i in I if ((A[i]>>1)&~paid).bit_count()==B]
                assert len(tight)==2
                q=reduce(and_,tight)
            else:q=split(E,I)
            L,H=component(E,I,q)
        y=reduce(xor,(A[i] for i in L))
        if mode!='rows':
            for v in context:
                if (y>>1)&(v>>1)==v>>1:y^=v
        q=y>>1
        z=rec(L,paid|q,B-q.bit_count(),context+[y^1]);w=rec(H,paid|q,B-q.bit_count(),context+[y])
        return [q,z,w] if y&1 else [q,w,z]
    return rec(list(range(len(A))),0,max((v>>1).bit_count() for v in A),[])
def audit(A,t):
    def go(t):
        if isinstance(t,int):return A[t],0,0,1
        q,l,r=t;a,d,c,k=go(l);b,e,h,m=go(r)
        # Child XORs can differ from the new query by known ancestor parities.
        return a^b,1+max(d,e),q.bit_count()+max(c,h),k+m
    def verify(t,piv):
        if isinstance(t,int):
            v=A[t]^1
            for x in piv:v=min(v,v^x)
            assert v==0;return
        for b,child in enumerate(t[1:]):
            x=2*t[0]+b
            for z in piv:x=min(x,x^z)
            assert x>=2
            verify(child,sorted(piv+[x],reverse=True))
    verify(t,[])
    a,d,c,k=go(t)
    assert a==1 and k==len(A)
    return d,c
def main():
    t=clock();D=json.load(open('large.json'));print('read',clock()-t)
    data={};trees={}
    for s,A in D.items():
        h,m=map(int,s.split('_'));row={}
        for mode in ['rows','edge','sat']:
            st=clock();P=plan(A,mode);dt=clock()-st
            u=clock();d,c=audit(A,P);row[mode]=[d,c,dt,clock()-u]
            if mode=='sat':
                assert (d,c)==(h-1,h*m);trees[s]=P
        data[s]=row;print(s,*[r[:2] for r in row.values()])
    for m in ['rows','edge','sat']:print(m,[sum(r[m][j] for r in data.values()) for j in [2,3]])
    json.dump(data,open('large_results.json','w'));json.dump(trees,open('trees.json','w'))
    print('time rss',clock()-t,resource.getrusage(0).ru_maxrss)
if __name__=='__main__':main()
