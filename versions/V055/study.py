from product import *
from collections import Counter
import sys
def evaluate(L,M):
    ok=[]
    for i,Q in enumerate(L):
        if fits(Q,M):ok.append(i)
    return ok
def learned(L,records):
    F=(1<<len(records))-1
    hits=[0]*len(L);ranked=[]
    for i,r in enumerate(records):
        for j in r['ok']:hits[j]|=1<<i
    left=F
    while left:
        j=max(range(len(L)),key=lambda j:(hits[j]&left).bit_count())
        add=(hits[j]&left).bit_count()
        if not add:break
        ranked.append([j,add,left.bit_count()]);left&=~hits[j]
    order=[r[0] for r in ranked]
    order+=sorted(set(range(len(L)))-set(order),key=lambda j:(-hits[j].bit_count(),j))
    return dict(n=len(records),picks=ranked,order=order)
def run(test):
    t=now();L=language();T=Counter(grammar=now()-t)
    if test:orders=load('orders.json')
    r=Random(550003);records=[]
    for f,i,M,S in inputs(test):
        k=kind(M)
        t1=now();ok=evaluate(L,M);T['exhaustive']+=now()-t1
        record=dict(family=f,index=i,source=S,M=M,kind=k,ok=ok)
        if test:
            t1=now();U=unbounded(M);T['unbounded']+=now()-t1
            t1=now();Q,b,c=bounded(U['edges'],M[2:]);T['bounded_given_product']+=now()-t1
            record.update(U=U,solution=Q,subsets=b,eliminations=c)
            assert bool(ok)==bool(Q)
            if Q:
                assert len(Q)==len(L[ok[0]]) and all(v is None for v in U['hom'])
                coords={j for e in Q for j in (e[0],e[2])}
                for n,D in enumerate(M[:2]):
                    assert all(D[a][U['states'][x][n]]>>U['states'][y][n]&1 for x,a,y in Q)
                names={u:v for v,u in enumerate(sorted(coords))}
                pattern=canonical([(names[x],a,names[y]) for x,a,y in Q])
                assert pattern in {L[j] for j in ok}
            for j in ok:
                if nv(L[j])==len(L[j])+1:assert all(s[0]&1==0 for s in U['simulation'])
            target=set(ok)
            def first(order):
                for rank,j in enumerate(order,1):
                    if j in target:return [rank,j]
                return None
            record['first']={key:first(order) for key,order in [
                ('short',range(len(L))),('pooled',orders['pooled']['order']),('typed',orders[k]['order'])]}
            record['random']=[first(r.sample(range(len(L)),len(L))) for _ in range(32)]
        records.append(record)
        if i==(47 if test else 31):print(f,'complete',flush=True)
    if not test:
        t1=now()
        save('orders.json',{k:learned(L,[v for v in records if k=='pooled' or v['kind']==k]) for k in ['pooled','bij','total','other']})
        T['learn']=now()-t1
        save('patterns.json',L)
    key='test' if test else 'train'
    save(key+'.json',records);T['total']=now()-t;save(key+'_ns.json',T)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    run({'train':False,'test':True}[sys.argv[1]])
