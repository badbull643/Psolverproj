from second import *
from itertools import combinations
import re,sys,platform
sys.setrecursionlimit(10000)
def solve(C,V,mode):
 t=now();D=BDD(V);w=C[-1];z=Counter();out={'counts':z};trace=[]
 def cost(m):return sum(w[i] for i in bits(m))
 def height(u):
    h=[0,0]
    for p,l,r in D.nodes[2:]:h.append(w[D.order[p]]+max(h[l],h[r]))
    return h[u]
 def price(p):
    return cost(p[1])+(0 if p[0]=='leaf' else max(price(p[2]),price(p[3])))
 def rec(u):
    S=D.support(u);B=cost(S);leaf=['leaf',S,u];z['states']+=1
    if mode in ['filter','whole']:
        a=spectrum(D,u,w);d=a['degree'];z['vectors']+=a['vectors'];z['bits']=max(z['bits'],a['bits'])
        if len(trace)==0:out['cert']=a
        trace.append([u,d,a['forced']])
        if d==B:return leaf
        gap={i:d-k if k>=0 else B for i,k,_ in a['exclude']}
        if mode=='whole':
            A=list(bits(a['forced']))
            if not A:raise Limit('empty')
            for i in A[1:]:
                z['pairs']+=1
                if not paired(D,u,A[0],i):raise Limit('not parity')
            groups=[a['forced']]
        else:V0=[i for i in bits(S) if gap[i]>=w[i]]
    else:V0=list(bits(S))
    if mode=='pairs':
        groups=[]
        for i,j in combinations(V0,2):
            z['pairs']+=1
            if paired(D,u,i,j):groups.append((1<<i)|(1<<j))
    elif mode!='whole':
        classes=Counter()
        for i in V0:
            z['derivatives']+=1
            key=D.apply('^',D.restrict(u,{i:0}),D.restrict(u,{i:1}))
            classes[key]|=1<<i
        groups=[m for m in classes.values() if m.bit_count()>1 and (mode!='filter' or gap[next(bits(m))]>=cost(m))]
    best=(B,0)
    for m in groups:
        z['trials']+=1
        vals=dict.fromkeys(bits(m),0);l=D.restrict(u,vals);vals[next(bits(m))]=1;r=D.restrict(u,vals)
        score=cost(m)+max(cost(D.support(l)),cost(D.support(r)))
        if mode=='whole' or (score,m)<best[:2]:best=(score,m,l,r)
    if not best[1]:return leaf
    _,m,l,r=best
    return ['test',m,rec(l),rec(r)]
 try:
    u=D.compile(C);out.update(compile=now()-t,base=len(D.nodes)-2,support=cost(D.support(u)))
    if mode=='bdd':out['cost']=height(u)
    else:
        p=rec(u);v=now();assert verify(D,p)[0]==u
        out.update(tree=p,cost=price(p),verify=now()-v)
        if 'cert' in out:assert out['cost']>=out['cert']['degree']
 except Limit as e:out['stop']=str(e)
 out.update(trace=trace,nodes=len(D.nodes)-2,time=now()-t)
 return out
if __name__=='__main__':
 t=now();cases=json.load(open('cases.json'));print(platform.python_version(),platform.machine(),now()-t)
 with open('raw.jsonl','w') as f:
    for s,C in cases.items():
        a=now();V=grouped(C);dt=now()-a
        R={m:solve(C,V,m) for m in ['bdd','filter','whole','sym','pairs']}
        print(json.dumps([s,dt,R]),file=f,flush=True)
        print(s,R['filter'].get('cert',{}).get('degree'),*[r.get('cost',r.get('stop')) for r in R.values()],round(now()-t,3),flush=True)
 print(now()-t,resource.getrusage(0).ru_maxrss)
