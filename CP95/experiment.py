"""Freeze discovered probes, choose an ordering by synthesis cost, then test."""
import argparse
from itertools import product
from statistics import mean
from discover import learn
from views import (Arena, Problem, HERE, NAMES, Random, OPS, initial, edit, raw,
                   panel, encode, probe, scalar, search, source, cp94, size,
                   np, json, baseline)


def measurements(probes, m):
    return np.stack([probe(p, m[None])[0] for p in probes], axis=1)


def ordering(a, features, probe_count):
    # CP90 bounded arithmetic, evaluated on anonymous columns. Only slot
    # order breaks ties. The ranker cannot see decoded identities or names.
    from engine import evaluate
    names = tuple('f'+str(i) for i in range(probe_count))
    envs = [dict(zip(names, map(int, row), strict=True)) for row in features]
    def rank(p):
        keys = [evaluate(p, e) for e in envs]
        return tuple(sorted(range(len(keys)), key=keys.__getitem__))
    return rank


def rank_programs(a, n):
    terms = (*(f'f{i}' for i in range(n)), -1, 0, 1, 2, *(2**i for i in range(2,11)))
    leaves = [a.atom(t) for t in terms]
    bank = leaves + [a.call(op, x, y) for op, x, y in product(OPS, leaves, leaves)]
    rng = Random(95200)
    for _ in range(2):
        bank.extend([edit(a, initial(a)[1], p, tuple(rng.getrandbits(24) for _ in range(4)),
                          terms) for p in bank])
    return sorted(dict.fromkeys(bank), key=size)


def fit(a, paths, h, probes, method, varied=False):
    games = []
    for j in range(4):
        if varied:
            pi = [paths[(4*j+k) % len(paths)] for k in range(j+2)]
            hi = h[j::4]
        else:
            pi, hi = paths[3*j:3*j+3], h[j::4]
        m = panel(pi, hi[:len(pi)])
        task = Problem(a, pi, hi)
        for k in range(2):
            view, ids, _ = encode(a, m, 95210+2*j+k, 'generated')
            rank = ordering(a, measurements(probes, view), len(probes))
            games.append((task, [task.leaves[i] for i in ids], rank))
    bank = rank_programs(a, len(probes))
    # Map views back to B operands only at execution time.
    cache = {}
    distinct = set()
    best = None
    for p in bank:
        orders = tuple(rank(p) for _, _, rank in games)
        if orders in distinct:
            continue
        distinct.add(orders)
        scores = []
        for i, ((task, leaves, _), order) in enumerate(zip(games, orders, strict=True)):
            key = i, order
            if key not in cache:
                task.leaves = [leaves[x] for x in order]
                r = search(task, method, 95300+i)
                cache[key] = mean(r['curve'])/min(v[0] for v in task.start.values())
            scores.append(cache[key])
        if best is None or mean(scores) < best[0]:
            best = mean(scores), p
    return best[1], dict(programs=len(bank), patterns=len(distinct),
                         searches=len(cache), score=best[0])


def assess(a, paths, h, probes, rule, method):
    test_sizes = (5,17,31,49,66,85,105,135,175,220,275,320,399,440,500,560,640,720,811,900)
    tests = []
    for j in range(4):
        task = Problem(a, paths[j::4], test_sizes[j::4])
        matrix = panel(paths[j::4], test_sizes[j::4][:4])
        leaves = task.leaves[:]
        ref = measurements(probes, matrix)
        for k in range(6):
            i = j*6+k
            seed = 95400+i
            data = dict(seed=seed, views=[])
            task.leaves = leaves
            data['original'] = search(task, method, seed)['price']
            for kind in ('fresh','private'):
                view, ids, _ = encode(a, matrix, 95500+2*i+(kind=='private'), kind)
                f = measurements(probes, view)
                if k == 0:
                    for t, p in enumerate(probes):
                        for b, line in enumerate(view):
                            assert scalar(p, line, b) == f[b,t]
                matches = (ref[ids] == f).sum(axis=0).tolist()
                order = ordering(a, f, len(probes))(rule)
                rng = Random(95600+2*i+(kind=='private'))
                wrong = ordering(a, f[rng.sample(range(len(ids)), len(ids))], len(probes))(rule)
                row = dict(kind=kind, matches=matches, first=NAMES[ids[order[0]]])
                for arm, slots, proc in [('fixed',range(len(ids)),baseline(a)),
                                          ('raw',range(len(ids)),method),
                                          ('learned',order,method),('scrambled',wrong,method)]:
                    task.leaves = [leaves[ids[b]] for b in slots]
                    row[arm] = search(task, proc, seed)['price']
                data['views'].append(row)
            tests.append(data)
    return tests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    paths, h = source()
    method = cp94(a)
    stats, probes = learn(a, paths, h)
    rule, fitting = fit(a, paths, h, probes, method)
    print('probes', [raw(p) for p in probes], 'rule', raw(rule), fitting, flush=True)
    wire = a.pack(a.call('cp95', rule, *probes))
    restored = Arena().unpack(wire)
    tests = assess(a, paths, h, restored.args[1:], restored.args[0], method)
    rows = [v for t in tests for v in t['views']]
    print('matches', np.sum([r['matches'] for r in rows], axis=0), 'of',len(rows)*len(NAMES))
    print('original', mean(t['original'] for t in tests))
    for key in ('fixed','raw','learned','scrambled'):
        print(key, mean(r[key] for r in rows), 'wins/losses vs raw',
              sum(r[key] < r['raw'] for r in rows), sum(r[key] > r['raw'] for r in rows))
    out = HERE/'results.json'
    content = json.dumps(dict(discovery=stats, fitting=fitting, state=wire,
                              probes=[raw(p) for p in probes], rule=raw(rule),
                              tests=tests), separators=(',', ':'))+'\n'
    if args.verify:
        if out.read_text()!=content:
            raise ValueError('replay mismatch')
    else:
        out.write_text(content)


if __name__=='__main__':
    main()
