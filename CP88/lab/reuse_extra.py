"""Exploratory stress test after two panels gave no requests."""
from reuse_test import *
def extra():
    rng=Random(8014)
    n=6
    banks=[{}, {}, {}]
    for _ in range(40):
        order=rng.sample(range(n),n)
        inverse=list(map(order.index,range(n)))
        for bank,fn in zip(banks,[lambda x,y:(x+y)%6,
                             lambda x,y:3*(x//3)+y%3,
                             lambda x,y:(x-y)%6]):
            f=table(n,lambda x,y:order[fn(inverse[x],inverse[y])])
            bank[f]=None
            i,j=rng.sample(range(n),2)
            new=(f[i][j]+rng.randrange(1,6))%n
            bank[table(n,lambda x,y:new if {x,y}=={i,j} else f[x][y])]=None
            bank[table(n,lambda x,y:new if (x,y)==(i,j) else f[x][y])]=None
    return list(dict.fromkeys(t for bank in banks for t in bank))
def medial(f):
    return all(f[f[x][y]][f[z][w]]==f[f[x][z]][f[y][w]]
               for x,y,z,w in product(range(len(f)),repeat=4))
def main():
    a=Arena()
    seed=start(a,load_c1(a))
    tables=extra()
    w=World(a,tables)
    labels=[requests(load_c1(a),tables)[0],sum(1<<k for k,t in enumerate(tables) if not medial(t))]
    seen=set()
    run=[]
    tags=[]
    for name,bad in zip(('closure','medial'),labels):
        qs,_,_=w.ask(seed,bad)
        for q in qs:
            _,x,y=q.args
            key=tuple(sorted((x.atom,y.atom)))
            if key in seen:continue
            seen.add(key)
            run.append((q,(tables[x.atom],tables[y.atom])))
            tags.append(name)
    print('structures',len(tables),Counter(tags),flush=True)
    model=read('reuse_model.json')
    results={}
    for style in ['cold','frozen','expanded','recent','library']:
        b=Arena()
        rr=[(b.unpack(a.pack(q)),pair) for q,pair in run]
        compile_law.cache_clear()
        totals,rows=trial(b,rr,model,style)
        elapsed=totals.pop('time')
        print(style,*[totals[k] for k in ('solved','selected','direct','pairs','reads')],round(elapsed,3),flush=True)
        results[style]=dict(totals=dict(totals),rows=rows)
    save('reuse_extra.json',dict(tasks=[[n,p] for n,(q,p) in zip(tags,run)],arms=results))
if __name__=='__main__':main()
