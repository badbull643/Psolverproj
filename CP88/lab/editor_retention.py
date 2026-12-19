"""Post hoc retention experiment: store only distinct unsuccessful programs."""
from editor_test import *
from itertools import chain

def main():
    a=Arena()
    c1=load_c1(a)
    seed=start(a,c1)
    train=World(a,list(small()))
    bad=requests(c1,train.tables)[0]
    qs,_,_=train.ask(seed,bad)
    prim=primitives(a,seed)
    memory=[]
    origins=[]
    costs=Counter()
    for q in qs:
        i,j=q.args[1:]
        # Inspect first two levels, in the same order as cold search. Stop on a hit.
        seen={seed}
        for p in chain(prim,(compose_editor(a,r,l) for l in prim for r in prim)):
            try:g=execute(a,p,seed,costs)
            except ValueError:continue
            if g in seen:continue
            seen.add(g)
            if train.resolve(g,i.atom,j.atom,costs):break
            if p not in memory:
                origins.append([a.pack(p),a.pack(q)])
                memory.append(p)
                if len(memory)==4:break
        if len(memory)==4:break
    print('depths',list(map(depth,memory)),'cost',costs)
    saved=a.pack(a.call('archive',*memory))
    b=Arena()
    restored=b.unpack(saved).args
    base=start(b,load_c1(b))
    for p,(_,query) in zip(memory,origins):
        _,i,j=a.unpack(query).args
        insist(not train.resolve(execute(a,p,seed,Counter()),i.atom,j.atom,Counter()))
    # Permit exactly one graft between two archived scripts. Never call cold search.
    products=list(dict.fromkeys(compose_editor(b,x,y) for x,y in product(restored,repeat=2)
                                if depth(x)+depth(y)<=3))
    w=World(b,list(conservative(4)))
    labels=[requests(load_c1(b),w.tables)[0],sum(1<<k for k,t in enumerate(w.tables) if not commutes(t))]
    results=[]
    for bad in labels:
        qs,_,_=w.ask(base,bad)
        plain,_=sweep(w,qs,'only',restored)
        graft,_=sweep(w,qs,'only',list(restored)+products)
        for arm in (plain,graft):
            replay(b,w,qs,arm['rows'],bad)
        extra=[k for k,(p,g) in enumerate(zip(plain['rows'],graft['rows']))
               if not p['solved'] and g['solved']]
        print(plain['totals'],graft['totals'],'extra',len(extra))
        results.append(dict(plain=plain,grafted=graft,extra=extra))
    save('retention_followup.json',dict(archive=saved,origins=origins,cost=costs,results=results))
if __name__=='__main__':main()
