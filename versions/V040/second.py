from retry import *
def sorted_dfs(C):
    n,ops,r,w=C;V=[];vis=set();S=[1<<i for i in range(n)]
    for k,i,*J in ops:S.append(S[i]|(S[J[0]] if J else 0))
    def walk(x):
        if x in vis:return
        vis.add(x)
        if x<n:V.append(x);return
        for y in sorted(ops[x-n][1:],key=lambda a:S[a].bit_count()):walk(y)
    walk(r)
    return V+[i for i in range(n) if i not in vis]
def grouped(C):
    n,ops,r,w=C;dist={r:0}
    for i in reversed(range(n,len(ops)+n)):
        if i in dist:
            for j in ops[i-n][1:]:dist[j]=min(dist.get(j,10**9),dist[i]+1)
    H=Counter(j for k,*A in ops for j in A if j<n)
    paired=set()
    for k,*V in ops:
        if len(V)==2 and all(i<n and H[i]==1 for i in V):paired.update(V)
    return sorted(dfs(C),key=lambda j:10**10 if j in paired else dist.get(j,10**9))
def greedy(D,u,stats):
    V=[i for i in D.order if D.support(u)>>i&1]
    opt=(len(V)-2,)
    for i,a in enumerate(V):
        for b in V[i+1:]:
            stats[0]+=1
            if not paired(D,u,a,b):continue
            stats[1]+=1
            l=D.restrict(u,{a:0,b:0});r=D.restrict(u,{a:1,b:0})
            k=max(D.support(l).bit_count(),D.support(r).bit_count())
            if k<opt[0]:opt=(k,a,b,l,r)
            if k*2<=len(V)-2:break
        if opt[0]*2<=len(V)-2:break
    if len(opt)==1:return ['leaf',D.support(u),u]
    _,a,b,l,r=opt
    return ['test',1<<a|1<<b,greedy(D,l,stats),greedy(D,r,stats)]
def control(C,V):
    stat=[0,0];t=now();D=BDD(V);res={}
    try:
        u=D.compile(C);p=greedy(D,u,stat);v,d=verify(D,p);assert v==u
        res.update(tree=p,depth=d)
    except Limit as e:res['stop']=str(e)
    res.update(time=now()-t,stats=stat,nodes=len(D.nodes)-2)
    return res
if __name__=='__main__':
    t=now();out={}
    for s,C in json.load(open('inputs.json')).items():
        if s[0]!='t':continue
        out[s]=[]
        for f in (sorted_dfs,grouped):
            st=now();V=f(C);dt=now()-st
            r=run(C,V,True);z=control(C,V)
            out[s].append([dt,r,z])
            print(s,f.__name__,r.get('stop'),r.get('verified'),r.get('cert',{}).get('width'),r['allocated'],round(r['total'],4),z.get('depth'),z.get('stop'),round(z['time'],4),z['stats'],flush=True)
    json.dump(out,open('second.json','w'))
    print(now()-t,resource.getrusage(0).ru_maxrss)
