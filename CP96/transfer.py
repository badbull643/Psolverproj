"""Apply the same saved classes to new unfiltered CP88 sample pairs."""
from abstract import (Arena, HERE, Bench, Random, dataset, json,
                      decode_partition, schedule, size)
from check import digest, load_model
from reuse_test import samples


def restore(a,pool):
    obj=json.loads((HERE/'classes.json').read_text())
    if digest(a,pool)!=obj['pool']:
        raise ValueError('candidate pool changed')
    graph=a.unpack(obj['classes'])
    key,prio,quota,_=load_model(a)
    if graph.args[0] is not key:
        raise ValueError('partition is from another policy')
    return decode_partition(graph,pool),prio,quota


def use(pool,labels,prio,quota,deploy):
    plan,rounds=schedule(labels,deploy,prio,quota)
    n,k=len(pool),len(set(labels))
    return plan,n+k+k*(size(prio)+size(quota))+k*k.bit_length()+n+k*rounds


def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    a=Arena()
    cal,small,large=dataset(a)
    pool=cal.pool
    labels,p,q=restore(a,pool)
    prior={frozenset(t.args) for b in (cal,small,large) for t in b.tasks}
    records=[]
    for i in range(4):
        seed=962000+i
        for family,tables in samples(6,seed).items():
            rng=Random(seed)
            tasks=[]
            while len(tasks)<36:
                x,y=rng.sample(tables,2)
                t=a.call('separate',a.datum(tuple(map(tuple,x))),a.datum(tuple(map(tuple,y))))
                pair=frozenset(t.args)
                if pair not in prior:
                    prior.add(pair)
                    tasks.append(t)
            bench=Bench(a,tasks,pool)
            deploy=Random(seed+1000).sample(range(len(pool)),len(pool))
            plan,warm=use(pool,labels,p,q,deploy)
            assert sorted(plan)==list(range(len(pool)))
            result={}
            for name,order,bill in [('incoming',deploy,0),('reset',list(range(len(pool))),0),
                                    ('reuse',plan,warm)]:
                score,rows,_=bench.run(order,bill)
                result[name]=dict(score=score,rows=rows)
            records.append(dict(family=family,seed=seed,arms=result))
    totals={}
    for f in ('uniform','minimum','mixed','all'):
        group=[r['arms'] for r in records if f=='all' or r['family']==f]
        stats={}
        for arm in ('incoming','reset','reuse'):
            scores=[r[arm]['score'] for r in group]
            total={k:sum(s[k] for s in scores) for k in scores[0]}
            gains=losses=0
            for row in group:
                for new,old in zip(row[arm]['rows'],row['incoming']['rows'],strict=True):
                    gains+=int(new[0] is not None and old[0] is None)
                    losses+=int(new[0] is None and old[0] is not None)
            stats[arm]=dict(total=total,gained=gains,lost=losses)
            print(f,arm,total,gains,losses,flush=True)
        totals[f]=stats
    out=HERE/'transfer.json'
    content=json.dumps(dict(summary=totals,batches=records),separators=(',',':'))+'\n'
    if args.verify:
        if out.read_text()!=content:
            raise ValueError('transfer mismatch')
    else:
        out.write_text(content)


if __name__=='__main__':
    main()
