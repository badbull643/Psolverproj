from functools import reduce
from operator import and_
from second import *
from functools import lru_cache
import random
def truth(C):
    n,ops,r,w=C;N=1<<n;M=(1<<N)-1
    H=[sum(1<<x for x in range(N) if x>>j&1) for j in range(n)]
    for k,x,*Y in ops:
        a=H[x];b=H[Y[0]] if Y else M
        H.append(a&b if k=='&' else a|b if k=='|' else a^b)
    return H[r]
def full(C):
    n,ops,r,w=C;f=truth(C);N=1<<n
    z=[1-2*((f>>x)&1) for x in range(N)]
    for i in range(n):
        q=1<<i
        for j in range(N):
            if not j&q:z[j],z[j+q]=z[j]+z[j+q],z[j]-z[j+q]
    V={m:sum(w[i] for i in bits(m)) for m,a in enumerate(z) if a}
    return V,f
def check(C,r,V):
    c=r['cert'];d=max(V.values())
    assert c['degree']==d==V[c['witness']]
    assert c['forced']==reduce(and_,(m for m in V if V[m]==d))
    assert r['support']==reduce(int.__or__,V)
    for i,k,j in c['exclude']:
        assert k==max((v for x,v in V.items() if not x>>i&1),default=-1)
        if k>=0:assert V[j]==k and not j>>i&1
def coef(D,u,mask):
    # Signed count via diagram recursion. A skipped selected coordinate cancels exactly.
    @lru_cache(None)
    def rec(x):
        p,l,h=D.nodes[x]
        if x<2:return 1-2*x
        def edge(y):
            k=D.nodes[y][0]
            return 0 if any(mask>>j&1 for j in D.order[p+1:k]) else rec(y)<<(k-p-1)
        return edge(l)+(-1 if mask>>D.order[p]&1 else 1)*edge(h)
    i=D.nodes[u][0]
    return (rec(u)<<i) if not any(mask>>j&1 for j in D.order[:i]) else 0
def depth(D,u):
    h=[0,0]
    for i,a,b in D.nodes[2:]:h.append(1+max(h[a],h[b]))
    return h[u]
def parse(D,p,stat):
    if p[0]=='leaf':
        stat['leaves']+=1
        assert D.support(p[2])==p[1]
        return
    a,b=bits(p[1]);q=D.apply('^',D.H[a],D.H[b])
    assert q not in D.H and D.apply('^',q,1) not in D.H
    stat['unlisted']+=1
    parse(D,p[2],stat);parse(D,p[3],stat)
def direct(case,x):
    n,ops,r,_=case;A=[(x>>i)&1 for i in range(n)]
    for k,i,*Y in ops:
        a=A[i];b=A[Y[0]] if Y else 1
        A.append(a&b if k=='&' else a|b if k=='|' else a^b)
    return A[r]
def evaluate(D,p,x):
    while p[0]=='test':p=p[2+((p[1]&x).bit_count()%2)]
    y=p[2]
    while y>=2:
        i,l,h=D.nodes[y];y=h if x>>D.order[i]&1 else l
    return y
def minimax(C):
    D=BDD(grouped(C));u=D.compile(C);S=D.support(u)
    scores={j:max(D.support(D.restrict(u,{j:b})).bit_count() for b in (0,1)) for j in bits(S)}
    return [min(scores.values()),max(scores.values())]
def main():
    R=random.Random(3902);t=now();data=json.load(open('inputs.json'));one=list(map(json.loads,open('results.jsonl')))
    A=json.load(open('retry.json'));B=json.load(open('second.json'))
    c=Counter();rows={};summ=Counter()
    for s,U,st,dt,first,index in one:
        C=data[s];n=C[0]
        if s[0]=='s':
            t0=now();V,f=full(C);c['full_s']+=now()-t0
            for r in [first,index]:check(C,r,V)
            c['terms']+=len(V);c['small']+=1;c['constant']+=int(len(V)==1 and 0 in V)
            c['simplify_exact']+=int(U==first['support']);c['simple_s']+=st
            c['dfs_total']+=first['total']+dt;c['dfs_compile']+=first['compile']
            if int(s.split('_')[1])%2:
                c['cancel']+=1;c['cancel_simple']+=int(U==first['support'])
            if not first['cert']['forced'] and first['support']:c['empty']+=1
            continue
        h,k=map(int,s[1:].split('_'));d=2*h+k
        out=rows[s]={}
        for key,orderer,rr,ot in [('index',lambda x:list(range(x[0])),index,0),('dfs',dfs,first,dt),('fan',order,A[s][1],A[s][0]),('sorted',sorted_dfs,B[s][0][1],B[s][0][0]),('group',grouped,B[s][1][1],B[s][1][0])]:
            D=BDD(orderer(C))
            try:u=D.compile(C)
            except Limit:
                assert rr['stop']=='allocation'
                out[key]=[None,rr['stop'],rr['total']+ot];continue
            hh=depth(D,u);assert hh>=d
            out[key]=[hh,rr.get('verified'),rr['total']+ot]
            if 'verified' in rr:
                assert rr['verified']==d and rr['cert']['forced'].bit_count()==2
                assert verify(D,rr['tree'])==(u,d)
            if key!='group':continue
            cert=rr['cert'];P=rr['tree']
            assert coef(D,u,cert['witness'])
            for i,v,m in cert['exclude']:
                if v>=0:
                    assert not m>>i&1 and coef(D,u,m)
                    c['exclusion_witnesses']+=1
            parse(D,P,c)
            for j in range(64):
                x=R.getrandbits(n);assert direct(C,x)==evaluate(D,P,x);c['replays']+=1
            out['root']=list(bits(cert['forced']))
            if n<=22:out['residual']=minimax(C)
            if n<=10:check(C,rr,full(C)[0])
            for k0 in ['compile','analysis','discovery','verify']:summ[k0]+=rr[k0]
            summ['order']+=ot;summ['bits']=max(summ['bits'],cert['bits'])
    print(c);print(summ)
    for key in ['dfs','index','fan','sorted','group']:
        print(key,sum(r[key][0]==2*int(s[1:].split('_')[0])+int(s.split('_')[1]) for s,r in rows.items()),sum(type(r[key][1])==int for r in rows.values()),sum(r[key][2] for r in rows.values()))
    print('wall rss',now()-t,resource.getrusage(0).ru_maxrss)
    json.dump([c,summ,rows],open('audit.json','w'))
if __name__=='__main__':main()
