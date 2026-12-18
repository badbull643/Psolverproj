"""Test frozen abstractions, including group membership and expansion controls."""
from collections import Counter
from statistics import mean
from hashlib import sha256
from abstract import (Arena, HERE, LIMIT, learned, inspect, materialize, decode_partition,
                      inputs_used, partition, schedule, charge, dataset, size, raw,
                      json, Random, evaluate)


def digest(a, pool):
    return sha256(json.dumps(a.pack(a.seq(*pool))).encode()).hexdigest()


def load_model(a):
    return a.unpack(json.loads((HERE/'model.json').read_text())['state']).args


def prepare(a, pool, key):
    data, charges = inspect(pool, learned(a), inputs_used(key))
    labels = partition(key,data,len(pool))
    graph = materialize(a,pool,key,labels)
    assert decode_partition(graph,pool)==labels
    return graph, charges


def summary(rows):
    totals = {k:mean(r[k] for r in rows) for k in ('solved','checks','reads','overhead','cost')}
    totals['per_solve'] = totals['cost']/totals['solved']
    return totals


def evaluate_all():
    a = Arena()
    _,_,bench = dataset(a)
    pool,n = bench.pool,len(bench.pool)
    key,prio,quota,flat = load_model(a)
    graph,charges = prepare(a,pool,key)
    # Save the actual classes as a B graph, then restore before using them.
    wire = a.pack(graph)
    labels = decode_partition(a.unpack(wire),pool)
    flatdata,fc = inspect(pool,learned(a),inputs_used(flat))
    flatkeys = partition(flat,flatdata,n)
    flatcost = sum(map(size,pool))+sum(fc.values())+n*(size(flat)+n.bit_length())
    counts = Counter(labels)
    whole = a.atom(n)
    cases = []
    for seed in range(961000,961048):
        order = Random(seed).sample(range(n),n)
        scrambled = Random(seed+1000).sample(labels,n)
        results = {}
        for arm,assignment,turn in [('learned',labels,quota),('scrambled',scrambled,quota),
                                    ('whole',labels,whole),('one',labels,a.atom(1))]:
            plan,rounds = schedule(assignment,order,prio,turn)
            assert sorted(plan)==list(range(n))
            overhead = charge(pool,key,charges,assignment,prio,turn,rounds)
            score,rows,_ = bench.run(plan,sum(overhead.values()))
            results[arm]=dict(score=score,hits=[i for i,row in enumerate(rows) if row[0] is not None])
            if arm=='learned':
                detail = overhead
                results[arm]['rows'] = rows
        for arm,plan,bill in [('incoming',order,0),('flat',sorted(order,key=flatkeys.__getitem__),flatcost)]:
            score,rows,_ = bench.run(plan,bill)
            results[arm]=dict(score=score,hits=[i for i,row in enumerate(rows) if row[0] is not None])
        cases.append(dict(seed=seed,arms=results))
    stats = {}
    for arm in results:
        rows=[case['arms'][arm]['score'] for case in cases]
        stats[arm]=summary(rows)
        diff=[row['cost']-c['arms']['incoming']['score']['cost'] for row,c in zip(rows,cases)]
        stats[arm]['cheaper']=sum(d<0 for d in diff)
        for field,reverse in [('gained',False),('lost',True)]:
            total=0
            for c in cases:
                x,y = (set(c['arms'][k]['hits']) for k in (arm,'incoming'))
                total+=len(y-x if reverse else x-y)
            stats[arm][field]=total
        print(arm, {k:round(v,2) for k,v in stats[arm].items()},flush=True)
    # CP88 reset in native order. No setup is charged.
    reset = bench.run(list(range(n)))[0]
    # Diagnostics only. Do not feed these results into synthesis.
    purity=[]
    for tag in sorted(counts):
        ids = [i for i in range(n) if labels[i]==tag]
        patterns = Counter(tuple(bench.trial(t,i)[0] for t in bench.tasks) for i in ids)
        purity.append(dict(key=tag, count=len(ids), distinct_success_patterns=len(patterns),
                          mixed_jobs=sum(len({p[j] for p in patterns})>1 for j in range(len(bench.tasks))),
                          sample=raw(pool[ids[0]])))
    print('reset',reset,'mixed groups',sum(s['mixed_jobs']>0 for s in purity))
    return dict(pool=digest(a,pool),reset=reset,overhead=detail,summary=stats,
                groups=purity,cases=cases),dict(pool=digest(a,pool),classes=wire)


def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    for name, obj in zip(('results','classes'),evaluate_all(),strict=True):
        path=HERE/(name+'.json')
        content=json.dumps(obj,separators=(',',':'))+'\n'
        if args.verify:
            if path.read_text()!=content:
                raise ValueError('mismatch in '+name)
        else:
            path.write_text(content)


if __name__=='__main__':
    main()
