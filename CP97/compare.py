"""Frozen CP97 evaluation. No target results are visible to the rule."""
import argparse
from statistics import mean
from refine import (Arena,Bench,Counter,HERE,LIMIT,Random,changes,dataset,decode_partition,
                    execute,fresh,json,materialize,np,observe,order,overhead,restore,
                    size,use,evaluate)


def saved(a):
    return a.unpack(json.loads((HERE/'model.json').read_text())['state'])


def separate(pool,old,new,p,q,deploy):
    # Preserve old boundaries inside each destination. Keep destination
    # priorities and quotas, with independent turns for the fragments.
    blocks={}
    for i in deploy:
        blocks.setdefault((old[i],new[i]),[]).append(i)
    groups=[]
    for (_,key),members in blocks.items():
        env=dict(key=key,count=len(members))
        groups.append((evaluate(p,env),max(1,evaluate(q,env)),members))
    groups.sort(key=lambda g:g[0])
    plan=[]
    rounds=0
    while len(plan)<len(pool):
        for _,take,members in groups:
            plan.extend(members[rounds*take:(rounds+1)*take])
        rounds+=1
    n,k=len(pool),len(groups)
    return plan,n+k+k*(size(p)+size(q))+k*k.bit_length()+n+k*rounds


def score_episode(bench,hist,base,prog,seed):
    pool=bench.pool
    old,p,q=base
    n=len(pool)
    deploy=order(n,seed)
    checks=int(hist['trials'].sum())
    extra=overhead(prog,n,checks)
    new=execute(old,hist,prog)
    # Interventions are diagnostics only. Keep the same rule charges.
    rng=Random(seed+10000)
    perm=list(range(n))
    for k in sorted(set(old)):
        ids=[i for i,v in enumerate(old) if v==k]
        for i,j in zip(ids,rng.sample(ids,len(ids)),strict=True):
            perm[i]=j
    shuffled=execute(old,{k:v[perm] for k,v in hist.items()},prog)
    assert Counter(shuffled)==Counter(new)
    blank=execute(old,{k:np.zeros_like(v) for k,v in hist.items()},prog)
    mode={k:Counter(y for x,y in zip(old,new) if x==k).most_common(1)[0][0]
          for k in set(old)}
    unsplit=tuple(mode[k] for k in old)
    arms={}
    for arm,labels in [('cp96',old),('cp97',new),('blank',blank),('shuffled',shuffled),
                       ('no_split',unsplit),('no_merge',new),('relabel',unsplit)]:
        if arm in ('no_merge','relabel'):
            plan,cost=separate(pool,old,labels,p,q,deploy)
        else:
            plan,cost=use(pool,labels,p,q,deploy)
        assert sorted(plan)==list(range(n))
        if arm!='cp96':
            cost+=extra
        totals,rows,_=bench.run(plan,cost)
        arms[arm]=dict(score=totals,hits=[i for i,r in enumerate(rows) if r[0] is not None])
        if arm in ('cp96','cp97'):
            arms[arm]['rows']=rows
    return dict(seed=seed,transition=changes(old,new),extra=extra,arms=arms),new


def summary(rows):
    totals={}
    for name in rows[0]['arms']:
        sums=Counter()
        gain=loss=0
        for r in rows:
            original=set(r['arms']['cp96']['hits'])
            hits=set(r['arms'][name]['hits'])
            gain+=len(hits-original)
            loss+=len(original-hits)
            sums.update(r['arms'][name]['score'])
        totals[name]=dict(sums,gained=gain,lost=loss,
                          per_solution=sums['cost']/max(1,sums['solved']))
    return totals


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    a=Arena()
    cal,small,large=dataset(a)
    pool=cal.pool
    base=restore(a,pool)
    prog=saved(a)
    n=len(pool)
    def experience(tasks,seed):
        plan,bill=use(pool,*base,order(n,seed))
        past=Bench(a,tasks,pool)
        hist=observe(past,plan)
        return hist,past.run(plan,bill)[0]
    prev={frozenset(t.args) for b in (cal,small,large) for t in b.tasks}
    families=('uniform','minimum','mixed')
    # Exclude the 432 previous CP96 pairs before drawing the new set.
    for i in range(4):
        for f in families:
            fresh(a,6,962000+i,f,36,prev)
    first=None
    batches={'archive':[],'fresh':[],'switch':[]}
    for i in range(12):
        tasks=Random(97400+i).sample(list(cal.tasks)+list(small.tasks),12)
        hist,spent=experience(tasks,97500+i)
        row,new=score_episode(large,hist,base,prog,97600+i)
        row.update(history=spent)
        batches['archive'].append(row)
    for i in range(4):
        banks=[fresh(a,6,97700+3*i+j,f,48,prev) for j,f in enumerate(families)]
        histories=[experience(ts[:12],97800+3*i+j) for j,ts in enumerate(banks)]
        for j,ts in enumerate(banks):
            bench=Bench(a,ts[12:],pool)
            for group,idx in [('fresh',j),('switch',(j+1)%3)]:
                hist,spent=histories[idx]
                row,new=score_episode(bench,hist,base,prog,97900+3*i+j)
                row.update(history=spent,source=families[idx],family=families[j])
                batches[group].append(row)
                if first is None:
                    first=a.pack(materialize(a,pool,prog,new))
                    assert decode_partition(a.unpack(first),pool)==new
    results={}
    for k,rows in batches.items():
        results[k]=summary(rows)
        print(k,flush=True)
        for arm,r in results[k].items():
            print(arm,r['solved'],r['checks'],r['cost'],r['gained'],r['lost'],flush=True)
    for name,obj in [('results',dict(summary=results,batches=batches)),('example',first)]:
        file=HERE/(name+'.json')
        content=json.dumps(obj,separators=(',',':'))+'\n'
        if args.verify:
            if file.read_text()!=content:raise ValueError('mismatch '+name)
        else:file.write_text(content)


if __name__=='__main__':
    main()
