from run import *
def baseline(G):
    @cache
    def go(T,d):
        R=[[reduce_row(v,T) for v in A] for A in G]
        if all(1 in A for A in R):return True
        if d==0 or any(subset(A)[1]>1<<d for A in R):return False
        for q in range(2,256,2):
            if reduce_row(q,T)>>1!=q>>1:continue
            if go(add(T,q),d-1) and go(add(T,q+1),d-1):return True
        return False
    L=[q for q in range(1,128) if go((2*q,),2) and go((2*q+1,),2)]
    c=go.cache_info();go.cache_clear()
    return L,c.misses
out=[]
for G,U,q,w,*z in json.load(open('hidden.json')):
    t=clock();L,m=baseline(U);b=clock()-t
    assert len(L)==len(w)
    out.append([L,m,b])
json.dump(out,open('matched.json','w'))
print(len(out),sum(r[1] for r in out),sum(r[2] for r in out))
