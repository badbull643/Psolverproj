"""Follow-up checks on frozen predictors. Does trial frequency explain the gain?"""
import argparse
import json
from collections import Counter, defaultdict
from itertools import product
from random import Random
from statistics import mean

from worlds import (Arena, Bench, HERE, LIMIT, Outcomes, dataset, observe, predict,
                    rows_for, schedule, used, decode)
from run import TEST, REPEATS, report


def frequency_groups(cal, seed):
    orders, _ = schedule(len(cal.pool), cal.tasks, seed)
    counts = Counter()
    for task, order in zip(cal.tasks, orders, strict=True):
        for i in order[:LIMIT]:
            counts[i] += 1
            if cal.trial(task, i)[0]:
                break
    groups = defaultdict(list)
    for i in sorted(counts):
        groups[counts[i]].append(i)
    return groups


def relabel(a, cal):
    # Apply a bijection to both arguments and the output of each operation.
    rng = Random(920001)
    tasks = []
    for t in cal.tasks:
        tables = []
        for x in t.args:
            table = a.value(x)
            n = len(table)
            perm = rng.sample(range(n), n)
            new = [[None] * n for _ in range(n)]
            for i, j in product(range(n), repeat=2):
                new[perm[i]][perm[j]] = perm[table[i][j]]
            tables.append(a.datum(tuple(map(tuple, new))))
        tasks.append(a.call(t.op, *tables))
    return Bench(a, tasks, cal.pool)


def brute(bench):
    # Compare the fast metric with literal success-failure pairs including ties.
    ids = list(range(80))
    goal = Outcomes(bench, ids)
    assert goal.pairs > 0
    for vals in [[0]*80, [i % 7 for i in ids], ids, ids[::-1]]:
        credit = pairs = 0
        for t in bench.tasks:
            hit = [bench.trial(t, i)[0] for i in ids]
            for i in ids:
                if hit[i]:
                    for j in ids:
                        if not hit[j]:
                            pairs += 1
                            credit += 2 * (vals[i] < vals[j]) + (vals[i] == vals[j])
        assert pairs == goal.pairs
        assert credit == goal.credit(sorted(ids, key=vals.__getitem__), vals)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    cal, train, test = dataset(a)
    renamed = relabel(a, cal)
    brute(train)
    brute(test)
    saved = json.loads((HERE / 'results.json').read_text())
    goal = Outcomes(test, range(len(test.pool)))
    rows = []
    for seed in TEST:
        groups = frequency_groups(cal, seed)
        assert groups == frequency_groups(renamed, seed)
        seen = sorted(i for group in groups.values() for i in group)
        goals = goal, Outcomes(test, seen)
        for r in saved['runs']:
            if r['arm'] != 'discover':
                continue
            prog = Arena().unpack(r['state']).args[0]
            probes = [decode(k) for k in used(prog)]
            deploy, cols, _ = observe(cal, seed, probes)
            features = rows_for(cal.pool, deploy, cols)
            actual = report(test, goals, *predict(prog, features, deploy))
            reference = next(x for x in r['tests'] if x['schedule'] == seed)
            assert actual == reference['actual']
            _, changed, _ = observe(renamed, seed, probes)
            alt = rows_for(cal.pool, deploy, changed)
            renumbered = report(test, goals, *predict(prog, alt, deploy))
            rng = Random(seed + 20000)
            shuffled = []
            for _ in range(REPEATS):
                shifted = list(features)
                for group in groups.values():
                    for i, j in zip(group, rng.sample(group, len(group)), strict=True):
                        shifted[i] = dict(features[j], index=features[i]['index'])
                shuffled.append(report(test, goals, *predict(prog, shifted, deploy)))
            rows.append(dict(seed=r['seed'], schedule=seed, renamed=renumbered,
                             groups={str(k): len(v) for k, v in groups.items()},
                             matched={k: mean(s[k] for s in shuffled) for k in actual}))
    for seed in sorted({r['seed'] for r in rows}):
        for arm in ('matched', 'renamed'):
            print(seed, arm, {k: round(mean(r[arm][k] for r in rows if r['seed']==seed), 5)
                              for k in saved['metrics']})
    path = HERE / 'checks.json'
    content = json.dumps(rows, separators=(',', ':')) + '\n'
    if args.verify:
        if path.read_text() != content:
            raise ValueError('diagnostic replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
