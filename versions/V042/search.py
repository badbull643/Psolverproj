from engine import *
import resource,json,sys,platform
# V41 tables, little-endian bit indexing. Mode -1 requires strict row decrease.
def study(F,w,blocks):
 n=len(w)
 @cache
 def moves(f,V):
    z=[]
    for j,i in enumerate(V):
        O,(a,b)=split(f,(j,))
        W=V[:j]+V[j+1:]
        z.append((i,prune(a,W),prune(b,W)))
    return z
 @cache
 def raw(f,V):
    if not V:return 0
    return min(w[i]+max(raw(*a),raw(*b)) for i,a,b in moves(f,V))
 root=prune(F,tuple(range(n)))
 t=perf_counter();d=raw(*root);rt=perf_counter()-t
 t=perf_counter();base=solve(F,w,'raw');assert base[0]==d
 bt=perf_counter()-t
 z=Counter();examples=[]
 for B in blocks:
    m=min(len(B)-1,n-len(B))
    @cache
    def rows(f,V):
        return len(set(split(f,tuple(j for j,i in enumerate(V) if i in B))[1]))
    @cache
    def cap(f,V,active,k):
        # active stores row count on entering this run in strict mode, else a flag
        if not V:return 0,[-1,f[0]]
        lb=raw(f,V)
        if not any(i in B for i in V):active=0
        if lb==sum(w[i] for i in V):
            return lb,[-2,*sorted(V,key=lambda i:i not in B)]
        best=10**6;tree=None
        for i,a,b in moves(f,V):
            if i in B:
                h=active or (rows(f,V) if k==-1 else 1);r=k
            else:
                if active and (k==0 or (k==-1 and rows(f,V)>=active)):continue
                h=0;r=k-int(bool(active) and k>0)
            l,L=cap(*a,h,r)
            if w[i]+l>=best:continue
            u,U=cap(*b,h,r)
            cost=w[i]+max(l,u)
            if cost<best:best=cost;tree=[i,L,U]
            if best==lb:break
        assert tree is not None
        return best,tree
    z['blocks']+=1
    a,A=cap(*root,0,0)
    if a>d:
        vals=[a];plans=[A]
        for k in range(1,m+1):
            v,p=cap(*root,0,k);vals.append(v);plans.append(p)
        q,Q=cap(*root,0,-1)
        assert vals[-1]==d and vals==sorted(vals,reverse=True) and d<=q<=a
        z['gap']+=1;z['strictloss']+=q>d;z['need'+str(vals.index(d))]+=1
        examples.append([B,vals,q,plans+[Q],rows(*root)])
    else:assert a==d
    z['states']+=cap.cache_info().currsize
    cap.cache_clear();rows.cache_clear()
 z['rawstates']=raw.cache_info().currsize;z['v41states']=base[2]['states']
 raw.cache_clear();moves.cache_clear()
 return [d,dict(z),examples,rt,bt,perf_counter()-t-bt]
if __name__=='__main__':
 t=perf_counter();print(platform.python_version(),platform.machine())
 mode=sys.argv[1]
 with open(mode+'.jsonl','w') as out:
    if mode=='four':
        tasks=((str(m),bytes(m>>i&1 for i in range(16))) for m in range(0,65536,2))
    else:tasks=((s,bytes(f)) for s,f in json.load(open('tables.json')).items())
    for s,F in tasks:
        n=len(F).bit_length()-1
        for w in [(1,)*n,tuple(i%4+1 for i in range(n))]:
            blocks=list(combinations(range(n),3))
            if n==4:blocks+=list(combinations(range(n),2))
            R=study(F,w,blocks)
            print(json.dumps([s,w,*R]),file=out)
        if s in ['eca0','eca100','eca200','rand0','10000','30000']:print(s,perf_counter()-t,flush=True)
 print(perf_counter()-t,resource.getrusage(0).ru_maxrss)
