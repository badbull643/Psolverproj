from run import *
from collections import Counter
def order(C):
    n,ops,r,w=C
    H=Counter(j for k,*V in ops for j in V if j<n)
    return sorted(dfs(C),key=lambda i:-H[i])
def paired(D,u,a,b):
    return all(D.restrict(u,{a:0,b:z})==D.restrict(u,{a:1,b:1-z}) for z in (0,1))
def conventional(D,u,H,stat):
    V=list(bits(D.support(u)))
    K=sorted([i for i in V if H[i]>1],key=lambda i:(-H[i],i))
    if not K:return ['leaf',D.support(u),u]
    pairs=[]
    for i,a in enumerate(K):
        for b in K[i+1:]:
            stat[0]+=1
            if not paired(D,u,a,b):continue
            stat[1]+=1
            l=D.restrict(u,{a:0,b:0});r=D.restrict(u,{a:1,b:0})
            pairs.append((max(D.support(l).bit_count(),D.support(r).bit_count()),a,b,l,r))
    if not pairs:return ['leaf',D.support(u),u]
    k,a,b,l,r=min(pairs)
    return ['test',1<<a|1<<b,conventional(D,l,H,stat),conventional(D,r,H,stat)]
def compare(C,V):
    t=now();n,ops,r,w=C;D=BDD(V);out={};stat=[0,0]
    try:
        H=Counter(j for k,*A in ops for j in A if j<n)
        u=D.compile(C);out['compile']=now()-t
        p=conventional(D,u,H,stat);v,d=verify(D,p);assert v==u
        out.update(tree=p,depth=d)
    except Limit as e:out['stop']=str(e)
    out.update(time=now()-t,stats=stat,nodes=len(D.nodes)-2)
    return out
if __name__=='__main__':
    t=now();out={}
    for s,C in json.load(open('inputs.json')).items():
        if s[0]!='t':continue
        start=now();V=order(C);dt=now()-start
        r=run(C,V,True);z=compare(C,V)
        out[s]=[dt,r,z]
        print(s,r.get('stop'),r.get('verified'),r.get('cert',{}).get('width'),r['allocated'],r['total'],z.get('depth'),z.get('stop'),z['time'],z['stats'],flush=True)
    json.dump(out,open('retry.json','w'))
    print(now()-t,resource.getrusage(0).ru_maxrss)
