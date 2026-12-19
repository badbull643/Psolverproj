"""CP96. B partitions of executable equations, with ordered member expansion."""
import json
import sys
from collections import defaultdict
from pathlib import Path
from random import Random
from itertools import product

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP95'))
from views import Arena, raw, sites, OPS, evaluate, edit, initial, probe, np, size
from worlds import dataset, Bench, LIMIT


def learned(a):
    saved = json.loads((HERE.parent/'CP95/results.json').read_text())
    return a.unpack(saved['state']).args[1:]


def streams(program):
    # Generic tree inspection, with no tests for particular mathematical laws.
    nodes = list(sites(program))
    yield 'atom', [n.atom for _, n in nodes if n.kind == 'atom']
    yield 'operator', [n.op for _, n in nodes if n.kind == 'apply']
    yield 'depth', [len(path) for path, n in nodes]
    yield 'arity', [len(n.args) for _, n in nodes]


def inspect(pool, probes, required=None):
    # Expressions are evaluated on per-program opaque labels, one stream at
    # a time. Programs of equal stream length share a NumPy batch.
    buckets = defaultdict(list)
    for i, p in enumerate(pool):
        for name, values in streams(p):
            labels = {}
            seq = [labels.setdefault(x, len(labels)) for x in values]
            buckets[name, len(seq)].append((i, seq))
    data, charges = {}, {}
    for (name, n), rows in buckets.items():
        for j, program in enumerate(probes):
            key = f'{name}_{j}'
            if required is not None and key not in required:
                continue
            col = data.setdefault(key, [None]*len(pool))
            xs = np.array([r for _,r in rows], dtype=np.int64)
            vals = probe(program, xs[None])[0]
            for (i, _), val in zip(rows, vals, strict=True):
                col[i] = int(val)
            # CP95 saved map is one comparison per ordered pair and one
            # reduction per further pair. Charge labels and stream extraction.
            charges[key] = charges.get(key, 0) + len(rows)*(n + 2*n*n-1)
    return data, charges


def inputs_used(expr):
    return sorted({n.atom for _, n in sites(expr) if type(n.atom) is str})


def partition(expr, data, n):
    names = inputs_used(expr)
    return tuple(evaluate(expr, {k: data[k][i] for k in names}) for i in range(n))


def materialize(a, pool, key, labels):
    grouped = defaultdict(list)
    for p, label in zip(pool, labels, strict=True):
        grouped[label].append(p)
    return a.call('partition', key, *(a.call('class', a.atom(k), a.seq(*members))
                                      for k, members in grouped.items()))


def decode_partition(graph, pool):
    ids = {p: i for i, p in enumerate(pool)}
    result = [None]*len(pool)
    for group in graph.args[1:]:
        label, members = group.args
        for p in members.args:
            i = ids[p]
            if result[i] is not None:
                raise ValueError('duplicate member')
            result[i] = label.atom
    if None in result:
        raise ValueError('incomplete partition')
    return tuple(result)


def schedule(labels, deploy, priority, quota):
    groups = {}
    for i in deploy:
        groups.setdefault(labels[i], []).append(i)
    plan = []
    for k, members in groups.items():
        env = {'key': k, 'count': len(members)}
        price = evaluate(priority, env)
        take = max(1, evaluate(quota, env))
        plan.append((price, members, take))
    # Ties follow first occurrence in the incoming order. No member is lost.
    plan.sort(key=lambda entry: entry[0])
    order = []
    rounds = 0
    while len(order) < len(deploy):
        for _, members, take in plan:
            order.extend(members[rounds*take:(rounds+1)*take])
        rounds += 1
    return order, rounds


def charge(pool, key, charges, labels, priority, quota, rounds):
    n, k = len(pool), len(set(labels))
    return dict(traversal=sum(map(size, pool)),
                probes=sum(charges[name] for name in inputs_used(key)),
                keys=n*size(key), grouping=n+k, dispatch=n+k,
                rules=k*(size(priority)+size(quota)),
                sorting=k*k.bit_length(), expansion=n+k*rounds)


def expressions(a, fields, seed, mutations):
    terminals = (*fields, -1, 0, 1, 2, 4, 8, 16, 32)
    atoms = [a.atom(k) for k in terminals]
    bank = atoms + [a.call(op,x,y) for op,x,y in product(OPS,atoms,atoms)]
    rng = Random(seed)
    for _ in range(mutations):
        bank.extend([edit(a, initial(a)[1], p, tuple(rng.getrandbits(24) for _ in range(4)),
                          terminals) for p in bank])
    return sorted(dict.fromkeys(bank), key=size)
