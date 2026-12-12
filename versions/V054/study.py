import sys,json
from collections import Counter
from solver import *
from check import *
def save(file,x):
    with open(file,'w') as h:json.dump(x,h,sort_keys=True,separators=(',',':'))
def benchmark(test):
    start=clock();L=json.load(open('orders.json'));rng=Random(540003)
    logs=[];times=Counter()
    def timed(k,fn,*args):
        a=clock();v=fn(*args);times[k]+=clock()-a;return v
    for family,i,M,spec in data(test):
        edges=reference(M);n=len(M[0])
        def select(fn):return sum(1<<j for j,(x,y) in enumerate(edges) if fn(x,y))
        TL=timed('trace',trace_family,M)
        path=0
        for t in TL:path|=cuts(n,t)
        P=timed('simulation',simulation,M)
        col=timed('colour',colours,M)
        possible=select(lambda x,y:(x,y) not in P or (y,x) not in P)
        colour=select(lambda x,y:col[x]!=col[y])
        assert path&~possible==possible&~colour==0
        hard=possible&~path
        info=dict(family=family,index=i,M=M,spec=spec,paths=path,words=len(TL),
                  possible=possible,colour=colour,hard=hard,results={})
        def record(method,D,full=True,store=True):
            cost=timed('checking',audit,M,D,P if full else None)
            hit=0;trace=[];first={}
            for j,(_,_,_,t) in enumerate(D.steps,1):
                h=cuts(n,t)
                for u in bits(h&hard&~hit):first[u]=[j,cost[j]]
                hit|=h;trace.append(hit)
            assert hit&~possible==0 and (not full or hit==possible)
            if store:
                info['results'][method]=dict(steps=D.steps,rounds=D.rounds,work=D.work,seed_end=D.seed_end,
                   first=first,hit=[(trace[b-1] if b<=len(trace) else hit) for b in [16,32,64]]+[hit])
            return [(v.bit_count(),(v&hard).bit_count()) for v in [(trace[b-1] if b<=len(trace) else hit) for b in [16,32,64]]]
        D,C=timed('semantic',enumerate_cost,M)
        record('semantic',D,False)
        info['mincost']={u:min((k for t,k in C.items() if cuts(n,t)>>u&1),default=None) for u in bits(hard)}
        record('characteristic',timed('characteristic',characteristic,M))
        for k,seq in [('none',[]),('short',words[:8]),('pooled',L['pooled']['seq']),('typed',L[str(high(M))]['seq'])]:
            record(k,timed(k,synth,M,seq))
        info['random']=[record('random',timed('random16',synth,M,random_order(rng)),store=False) for _ in range(16)]
        logs.append(info)
        if i==(63 if test else 47):print(family,'complete',flush=True)
    name='test' if test else 'development'
    save(name+'.json',logs);times['total']=clock()-start;save(name+'_ns.json',times)
if __name__=='__main__':
    assert __debug__
    benchmark({'dev':False,'test':True}[sys.argv[1]])
