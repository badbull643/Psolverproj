"""Bounded B programs for revising an existing executable partition."""
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP96'))
from abstract import (Arena, Bench, dataset, LIMIT, np, size, raw, evaluate,
                      materialize, decode_partition, inputs_used, expressions)
sys.path.insert(1, str(HERE.parent / 'CP96'))
from transfer import restore, use
from reuse_test import samples

SIGNALS = ('trials', 'hits', 'reads')
GROUP = tuple('group_'+s for s in SIGNALS)
FIELDS = ('key', 'count', *SIGNALS, *GROUP)


def history(n, order, rows):
    """Only chargeable tests up to each stop, never counterfactual outcomes."""
    columns = np.zeros((3,n), dtype=np.int64)
    for checks in rows:
        for i, ok, reads in checks:
            columns[:,i] += (1,int(ok),reads)
    return dict(zip(SIGNALS,columns,strict=True))


def observe(bench, order):
    rows = []
    for task in bench.tasks:
        row = []
        for i in order[:LIMIT]:
            ok,reads,_ = bench.trial(task,i)
            row.append((i,ok,reads))
            if ok:
                break
        rows.append(row)
    return history(len(order),order,rows)


def context(labels, hist):
    keys, ids, sizes = np.unique(labels,return_inverse=True,return_counts=True)
    env = dict(hist,key=np.array(labels,dtype=np.int64),count=sizes[ids])
    for name in SIGNALS:
        sums = np.zeros(len(keys),dtype=np.int64)
        np.add.at(sums,ids,hist[name])
        env['group_'+name] = sums[ids]
    return env


def execute(labels, hist, program, trace=None):
    """A positive guard writes a computed class key. Zero rules is identity."""
    for rule in program.args:
        guard, value = rule.args
        env = context(labels,hist)
        out = []
        for i, old in enumerate(labels):
            row = {k:int(v[i]) for k,v in env.items()}
            out.append(evaluate(value,row) if evaluate(guard,row)>0 else old)
        if trace is not None:
            trace.append(changes(labels,out))
        labels = tuple(out)
    return labels


def changes(before, after):
    destinations, origins = defaultdict(set), defaultdict(set)
    for x,y in zip(before,after,strict=True):
        destinations[x].add(y)
        origins[y].add(x)
    return dict(groups=len(origins), moved=sum(x!=y for x,y in zip(before,after)),
                splits=sum(len(s)>1 for s in destinations.values()),
                joins=sum(len(s)>1 for s in origins.values()),
                whole_merges=sum(sum(len(destinations[x])==1 for x in s)>1
                                 for s in origins.values()))


def overhead(program,n,history_checks):
    # Upper charge for the two expression trees even if the guard is false.
    fields = set(inputs_used(program))
    meters = sum(s in fields or 'group_'+s in fields for s in SIGNALS)
    cost = history_checks*meters
    for rule in program.args:
        refs = set(inputs_used(rule))
        extra = len(refs.intersection(GROUP)) + int('count' in refs)
        cost += n*(size(rule)+extra)
    return cost


def order(n, seed):
    return Random(seed).sample(range(n),n)


def fresh(a, n, seed, family, count, excluded):
    tables = samples(n,seed)[family]
    rng = Random(seed)
    tasks = []
    for _ in range(10000):
        x,y = rng.sample(tables,2)
        pair = a.call('separate',a.datum(tuple(map(tuple,x))),a.datum(tuple(map(tuple,y))))
        tag = frozenset(pair.args)
        if tag in excluded:
            continue
        excluded.add(tag)
        tasks.append(pair)
        if len(tasks)==count:
            return tasks
    raise ValueError('pair bank exhausted')


def training(a):
    cal,small,test=dataset(a)
    pool=cal.pool
    labels,p,q=restore(a,pool)
    prior={frozenset(t.args) for b in (cal,small,test) for t in b.tasks}
    episodes=[]
    archived=list(cal.tasks)+list(small.tasks)
    for j in range(2):
        Random(9700+j).shuffle(archived)
        episodes.append((archived[:12],archived[12:]))
    for n in (4,5):
        for j,family in enumerate(('uniform','minimum','mixed')):
            tasks=fresh(a,n,97000+10*n+j,family,36,prior)
            episodes.append((tasks[:12],tasks[12:]))
    return pool,labels,p,q,episodes
