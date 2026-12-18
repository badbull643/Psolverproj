"""Learn when to stop collecting evidence. All prices are logical units."""
import argparse
import json
from statistics import mean
from policy import (Arena, HERE, FIELDS, dataset, curve, evolve, gate_work,
                    ranker, raw, stop_at)

JOBS = (1, 12, 36, 108, 324, 972)
TRAIN = range(9500, 9516)
TEST = range(9600, 9624)
SEEDS = (90, 91, 92)


def bill(paths, n, jobs, stops, program=None):
    """Expected batch totals from the empirical workload, with setup paid once."""
    points = [path[i] for path, i in zip(paths, stops, strict=True)]
    fixed = sum(p['setup'] for p in points)
    if program is not None:
        fixed += sum(gate_work(program, i, len(paths[0])-1) for i in stops)
    solved = sum(p['solved'] for p in points)
    search = sum(p['reads'] + p['checks'] for p in points)
    return dict(steps=mean(stops), setup=fixed/len(paths), coverage=solved/(n*len(paths)),
                search=search*jobs/(n*len(paths)), per_solve=(fixed*n + search*jobs)/(jobs*solved))


def fixed_table(paths, n, jobs):
    return [bill(paths, n, jobs, [i]*len(paths)) for i in range(len(paths[0]))]


class Market:
    def __init__(self, paths, n, horizons=JOBS):
        self.horizons = horizons
        self.paths, self.n = paths, n
        self.cold = fixed_table(paths, n, 1)[0]['per_solve']
        self.cache = {}
        self.calls = 0

    def run(self, program):
        self.calls += 1
        if program not in self.cache:
            prices = []
            for jobs in self.horizons:
                stops = [stop_at(program, path, jobs) for path in self.paths]
                prices.append(bill(self.paths, self.n, jobs, stops, program)['per_solve'])
            # CP90 minimizes cost after the primary field ties.
            self.cache[program] = dict(solved=0, cost=round(1e6*mean(prices)/self.cold))
        return self.cache[program],


def train(a, paths, n, horizons=JOBS, constants=JOBS):
    runs = []
    for seed in SEEDS:
        market = Market(paths, n, horizons)
        prog, editor, log = evolve(a, market, None, seed, True,
                                   fields=(*FIELDS, *constants), all_slots=True,
                                   ordering=lambda p, _: (p,))
        assert market.calls == 792
        runs.append(dict(seed=seed, program=raw(prog), training=log[-1]['score']['cost'],
                         unique=len(market.cache), log=log,
                         state=a.pack(a.call('cp93', prog, editor))))
        print('seed', seed, runs[-1]['training'], raw(prog), flush=True)
    best = min(runs, key=lambda r: r['training'])
    fixed = {}
    for jobs in JOBS:
        prices = fixed_table(paths, n, jobs)
        fixed[jobs] = min(range(len(prices)), key=lambda i: prices[i]['per_solve'])
    return runs, best['seed'], fixed


def evaluate(paths, n, runs, fixed, horizons=JOBS):
    results = []
    for jobs in horizons:
        table = fixed_table(paths, n, jobs)
        row = dict(jobs=jobs, fixed=table, chosen=fixed[jobs], policies=[])
        print(jobs, 'fixed 0,12,trained', fixed[jobs],
              [round(table[i]['per_solve']) for i in (0, 12, fixed[jobs])])
        for r in runs:
            prog = Arena().unpack(r['state']).args[0]
            stops = [stop_at(prog, path, jobs) for path in paths]
            actual = bill(paths, n, jobs, stops, prog)
            # Rotate stopping points between schedules. Same marginal budget,
            # no association between the observed history and the chosen stop.
            shifted = [bill(paths, n, jobs, stops[j:] + stops[:j], prog)['per_solve']
                       for j in range(1, len(paths))]
            row['policies'].append(dict(seed=r['seed'], stops=stops, actual=actual,
                                       rotated=mean(shifted)))
            print(r['seed'], round(actual['steps'], 2), round(actual['per_solve']),
                  round(actual['coverage'], 3), 'rotate', round(mean(shifted)))
        results.append(row)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    cal, small, large = dataset(a)
    predictor = ranker(a, cal.pool)
    training = [curve(cal, small, predictor, seed) for seed in TRAIN]
    runs, best, fixed = train(a, training, len(small.tasks))
    print('training winner', best, flush=True)
    test = [curve(cal, large, predictor, seed) for seed in TEST]
    results = evaluate(test, len(large.tasks), runs, fixed)
    output = dict(predictor=raw(predictor), runs=runs, best=best, results=results)
    for name, data in [('results', output), ('curves', dict(train=training, test=test))]:
        path = HERE / (name + '.json')
        content = json.dumps(data, separators=(',', ':')) + '\n'
        if args.verify:
            if content != path.read_text():
                raise ValueError('replay mismatch in ' + name)
        else:
            path.write_text(content)


if __name__ == '__main__':
    main()
