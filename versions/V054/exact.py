"""Shortest expressions by a priority queue over semantic states."""
from heapq import heappop,heappush
from study import *
def exact(M,goal,height):
    N=len(M[0]);F=allmask(M)
    heap=[];best={};done={};out={};pred={};effort=0
    def offer(x,h,c,t):
        nonlocal effort
        effort+=1
        k=(h if height else c,c)
        if x not in best or k<best[x]:
            assert x not in done
            best[x]=k;pred[x]=t;heappush(heap,(k,x))
    offer(F,0,0,'T')
    while goal:
        k,x=heappop(heap)
        if best[x]!=k:continue
        for j in bits(cuts(N,x)&goal):
            out[j]=[k[0],k[1],pred[x]]
            goal^=1<<j
        if not goal:break
        for op,A in zip('AB',M):
            offer(pre(A,x),k[0],1+k[1],[op,pred[x]])
        for y,l in done.items():
            if x&y not in (x,y):
                offer(x&y,1+max(k[0],l[0]),k[1]+l[1]+1,['&',pred[x],pred[y]])
        done[x]=k
    return out,effort
def evaluate(M,t):
    if t=='T':return set(range(len(M[0]))),0,0
    U,h,c=evaluate(M,t[1])
    if t[0]=='&':
        V,g,d=evaluate(M,t[2])
        return U&V,1+max(h,g),c+d+1
    return {i for i,row in enumerate(M['AB'.index(t[0])]) if any(row>>j&1 for j in U)},h,c+1
def main():
    proof=[];a=clock();stats=Counter();price=Counter();agree=Counter();work=0
    for r in json.load(open('test.json')):
        if not r['hard']:continue
        M=r['M'];row=[r['family'],r['index']]
        for height in (False,True):
            out,n=exact(M,r['hard'],height);work+=n
            for j,(v,c,t) in out.items():
                U,h,d=evaluate(M,t);x,y=reference(M)[j]
                assert (x in U)!=(y in U) and c==d and v==(h if height else c)
                if not height:
                    assert (c if c<=7 else None)==r['mincost'][str(j)]
                    price[c]+=1
                    for key,rec in r['results'].items():
                        if str(j) in rec['first']:
                            actual=rec['first'][str(j)][1]
                            assert actual>=c
                            agree[key]+=actual==c
                else:
                    assert h>0;stats[h]+=1
            row.append(out)
        proof.append(row)
    save('exact.json',proof);save('exact_ns.json',clock()-a)
    print('tree',sorted(price.items()),'height',sorted(stats.items()),'optimal',agree,'attempts',work)
if __name__=='__main__':main()
