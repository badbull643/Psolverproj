from spectrum import *
import json,resource
from time import perf_counter as now
def bits(S):
    while S:x=S&-S;S-=x;yield x.bit_length()-1
def discover(D,u,w,cert=None):
    S=D.support(u)
    if cert is None:cert=spectrum(D,u,w)
    if cert['degree']==sum(w[i] for i in bits(S)):return ['leaf',S,u]
    V=list(bits(cert['forced']))
    if not V:raise Limit('no forced coordinate')
    z={i:0 for i in V};Z=D.restrict(u,z);one=z.copy();one[V[0]]=1;O=D.restrict(u,one)
    # Prove parity substitution by testing simultaneous flip invariance for each generator
    for j in V[1:]:
        x,y=V[0],j
        for b in (0,1):
            if D.restrict(u,{x:0,y:b})!=D.restrict(u,{x:1,y:1-b}):raise Limit('not parity')
    if Z==O:raise Limit('constant switch')
    return ['test',cert['forced'],discover(D,Z,w),discover(D,O,w)]
def verify(D,p):
    if p[0]=='leaf':
        assert p[1]==D.support(p[2])
        return p[2],p[1].bit_count()
    _,q,a,b=p
    L,l=verify(D,a);H,h=verify(D,b)
    assert not q&(D.support(L)|D.support(H))
    y=0
    for j in bits(q):y=D.apply('^',y,D.H[j])
    return D.apply('^',L,D.apply('&',y,D.apply('^',H,L))),q.bit_count()+max(l,h)
def run(case,order,structured):
    n,ops,r,w=case;start=now();D=BDD(order);res={}
    try:
        u=D.compile(case);res.update(compile=now()-start,nodes=len(D.nodes)-2,root_id=u,support=D.support(u))
        t=now();A=spectrum(D,u,w);res.update(cert=A,analysis=now()-t)
        if structured:
            t=now();p=discover(D,u,w,A);res.update(tree=p,discovery=now()-t)
            t=now();v,d=verify(D,p);assert v==u and d==A['degree']
            res.update(verified=d,verify=now()-t)
    except Limit as e:res['stop']=str(e)
    res.update(total=now()-start,allocated=len(D.nodes)-2)
    return res
if __name__=='__main__':
    t=now();data=json.load(open('inputs.json'));print('read',now()-t)
    with open('results.jsonl','w') as f:
        for s,C in data.items():
            a=now();U=simplify(C);st=now()-a
            a=now();V=dfs(C);dt=now()-a
            r=[s,U,st,dt,run(C,V,s[0]=='t'),run(C,list(range(C[0])),s[0]=='t')]
            print(json.dumps(r),file=f,flush=True)
            if s[0]=='t':print(s,[(x.get('stop','ok'),x.get('verified'),x.get('cert',{}).get('width'),x['allocated']) for x in r[-2:]],flush=True)
    print(now()-t,resource.getrusage(0).ru_maxrss)
