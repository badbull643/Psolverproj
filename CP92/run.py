"""CP92. Learn predictions across order changes, then intervene on the inputs."""
from random import Random
from statistics import mean
from hashlib import sha256
import argparse
import json

from worlds import (Arena, HERE, Outcomes, dataset, observe, touched, rows_for,
                    predict, label, decode, used, raw, evolve, sites)

TRAIN = range(9200, 9204)
TEST = range(9300, 9308)
SEEDS = (90, 91, 92)
REPEATS = 20


def digest(a, pool):
    return sha256(json.dumps(a.pack(a.seq(*pool))).encode()).hexdigest()


class Tournament:
    """Supply CP90's editor with prediction credit instead of solved jobs."""
    def __init__(self, target, worlds):
        self.target, self.worlds = target, worlds
        self.cache = {}
        self.calls = 0

    def run(self, program):
        self.calls += 1
        if program not in self.cache:
            credit = cost = 0
            size = sum(1 for _ in sites(program))
            for deploy, rows, counts in self.worlds:
                order, values = predict(program, rows, deploy)
                credit += self.target.credit(order, values)
                cost += size * len(rows) + sum(counts[decode(k)[0]] for k in used(program))
            self.cache[program] = dict(solved=credit, cost=cost)
        return self.cache[program],


def train(a, cal, future):
    samples = [observe(cal, seed) for seed in TRAIN]
    distinct = {}
    for k in sorted(samples[0][1], key=lambda k: (sum(c[k[0]] for _, _, c in samples), label(k))):
        distinct.setdefault(tuple(cols[k] for _, cols, _ in samples), k)
    keys = list(distinct.values())
    worlds = [(order, rows_for(cal.pool, order, {k: cols[k] for k in keys}), counts)
              for order, cols, counts in samples]
    target = Outcomes(future, range(len(cal.pool)))
    records = []
    for seed in SEEDS:
        for arm in ('position', 'discover'):
            fields = ('index',) if arm == 'position' else tuple(worlds[0][1][0])
            tournament = Tournament(target, worlds)
            prog, editor, log = evolve(a, tournament, None, seed, True, fields=fields,
                                      ordering=lambda p, _: (p,), all_slots=True)
            assert tournament.calls == 792
            auc = log[-1]['score']['solved'] / (2 * len(worlds) * target.pairs)
            print(seed, arm, round(auc, 4), raw(prog), flush=True)
            records.append(dict(seed=seed, arm=arm, state=a.pack(a.call('cp92', prog, editor)),
                                program=raw(prog), training_auc=auc, log=log,
                                unique=len(tournament.cache), tests=[]))
    return dict(stream=digest(a, cal.pool), vocabulary=keys, train_pairs=target.pairs,
                calibration=[counts for _, _, counts in samples], runs=records)


def report(bench, goals, order, values):
    score, _, _ = bench.run(order)
    return dict(auc=goals[0].auc(order, values), seen_auc=goals[1].auc(order, values),
                solved=score['solved'], checks=score['checks'], reads=score['reads'])


def test(result, cal, bench):
    n = len(cal.pool)
    goal = Outcomes(bench, range(n))
    result.update(test_pairs=goal.pairs, cold=[])
    for seed in TEST:
        seen = touched(cal, seed)
        restricted = Outcomes(bench, seen)
        goals = goal, restricted
        # Collect only sources requested by frozen programs. Do not expose
        # the diagnostic mask, candidate identity, or any evaluation results.
        for r in result['runs']:
            prog = Arena().unpack(r['state']).args[0]
            selected = [decode(k) for k in used(prog)]
            deploy, cols, counts = observe(cal, seed, selected)
            rows = rows_for(cal.pool, deploy, cols)
            order, values = predict(prog, rows, deploy)
            score = report(bench, goals, order, values)
            record = dict(schedule=seed, seen=len(seen), pairs=restricted.pairs,
                          events=counts, actual=score)
            if r is result['runs'][0]:
                result['cold'].append(report(bench, goals, deploy, [x['index'] for x in rows]))
            if r['arm'] == 'discover':
                rng = Random(seed + 10000)
                shuffled = []
                for _ in range(REPEATS):
                    shifted = list(rows)
                    for i, j in zip(seen, rng.sample(seen, len(seen)), strict=True):
                        shifted[i] = dict(rows[j], index=rows[i]['index'])
                    shuffled.append(report(bench, goals, *predict(prog, shifted, deploy)))
                record['shuffled'] = [list(s.values()) for s in shuffled]
                record['without'] = {}
                for k in used(prog):
                    blank = [dict(x, **{k: 0}) for x in rows]
                    record['without'][k] = report(bench, goals, *predict(prog, blank, deploy))
            r['tests'].append(record)
        print('schedule', seed, 'tried', len(seen), flush=True)
    result['metrics'] = list(result['cold'][0])


def summary(result):
    def averages(rows):
        return [round(mean(col), 5) for col in zip(*rows, strict=True)]
    print(result['metrics'])
    print('cold', averages([s.values() for s in result['cold']]))
    for r in result['runs']:
        tests = r['tests']
        print(r['seed'], r['arm'], averages([s['actual'].values() for s in tests]))
        if 'shuffled' in tests[0]:
            print('shuffled', averages([row for s in tests for row in s['shuffled']]))
            for k in tests[0]['without']:
                print('without', k, averages([s['without'][k].values() for s in tests]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    cal, future, bench = dataset(a)
    result = train(a, cal, future)
    test(result, cal, bench)
    summary(result)
    content = json.dumps(result, separators=(',', ':')) + '\n'
    path = HERE / 'results.json'
    if args.verify:
        if path.read_text() != content:
            raise ValueError('replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
