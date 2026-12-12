from menu import *
def ceil(c,u):return ((c+u-1)//u)*u
# Each value is (rounded optimum, actual price of the selected plan).
# Break rounded ties by first choice, without access to actual prices.
def pick(A):return min(A,key=lambda z:z[0])
def branch(c,a,b):return (c+max(a[0],b[0]),c+max(a[1],b[1]))
@cache
def end(S,h,v,u):
 labels,prices,M=S
 rows={i:bytes(x>>i&1 for x in h) for i in labels}
 C={r:raw(r,v) for r in set(rows.values())}
 if len(C)==1:
    z=max(C.values());return (z,z)
 if len(C)==2:
    j=next(i for i in labels if list(rows.values()).count(rows[i])==1)
    z=max(C.values());return (ceil(prices[j],u)+z,prices[j]+z)
 return pick([(max(ceil(a[i],u)+C[rows[i]] for i in labels),max(a[i]+C[rows[i]] for i in labels)) for a in M])
@cache
def ready(S,h,v,u):
 return pick([end(S,h,v,u)]+[branch(c,ready(S,a,r,u),ready(S,b,r,u)) for c,a,b,r in moves(h,v)])
@cache
def phase(g,w,h,v,u,spent):
 r,t=ready(sig(g,w),h,v,u)
 return pick([(r+ceil(spent,u),t+spent)]+[branch(0,phase(a,q,h,v,u,spent+c),phase(b,q,h,v,u,spent+c)) for c,a,b,q in moves(g,w)])
@cache
def rounded(g,w,h,v,u):
 return pick([phase(g,w,h,v,u,0)]+[branch(c,rounded(g,w,a,r,u),rounded(g,w,b,r,u)) for c,a,b,r in moves(h,v)])
def clear():
 for fn in (raw,split,info,menu,sig,last,finish,one,prefix,end,ready,phase,rounded):fn.cache_clear()
if __name__=='__main__':
 t=time.perf_counter()
 for s in ('sweep5','sweep15','stress'):
    A=Counter();a=time.perf_counter()
    with open(s+'.metrics','w') as out:
        for n,(g,w,h,v,d,z) in enumerate(tasks(s)):
            b=time.perf_counter()
            S=sig(g,w);Z=last(S,h,v);c=time.perf_counter()
            L=one(g,w,h,v,1);e=time.perf_counter()
            D=one(g,w,h,v,len(w));f=time.perf_counter()
            u=max(1,(sum(w)+sum(v))//4)
            R,P=rounded(g,w,h,v,u);r=time.perf_counter()
            assert Z==z and z>=L>=D>=d and D<=P<=R<=D+2*(u-1)
            A['n']+=1;A['zero']+=Z==d;A['onebit']+=L==d;A['two']+=D==d
            A['roundedValue']+=R==D;A['actual']+=P==D;A['within5']+=100*P<=105*D
            A['multi']+=len(S[-1])>1;A['worstLoss']=max(A['worstLoss'],P-D)
            A['zeroTime']+=c-b;A['bitTime']+=e-c;A['twoTime']+=f-e;A['roundTime']+=r-f
            print(json.dumps([n,d,z,L,D,u,R,P]),file=out)
            if n%250==249:clear()
    print(s,A,time.perf_counter()-a,resource.getrusage(0).ru_maxrss,flush=True);clear()
 print(time.perf_counter()-t)
