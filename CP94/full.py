"""Full CP93 budget and independent deployment test. Requires NumPy."""
import argparse
import json
from statistics import mean
import numpy as np

from engine import Arena, Problem, HERE, FIELDS, search, size, source, raw, stop_at
from discovery import methods
from policy import dataset, ranker, curve
import sys
sys.path.insert(1, str(HERE.parent / "CP93"))
from run import bill

HOLDOUT = (5, 17, 49, 85, 175, 500, 811)
SEEDS = (93001, 94300, 94301, 94302, 94303, 94304)


class BatchProblem(Problem):
    """Vectorize the same bounded integer evaluator over CP93 states."""
    def __init__(self, a, paths, horizons):
        self.env = {k: np.array([[s['state'][k] for s in path[:-1]] for path in paths],
                                dtype=np.int64)[None, :, :] for k in FIELDS if k != 'jobs'}
        self.env['jobs'] = np.array(horizons, dtype=np.int64)[:, None, None]
        self.arrays = {k: np.array([[s[k] for s in path] for path in paths])
                       for k in ('setup', 'reads', 'checks', 'solved')}
        self.shape = len(horizons), len(paths), len(paths[0])-1
        self.row = np.arange(len(paths))
        super().__init__(a, paths, horizons)

    def expr(self, p):
        if p.kind == 'atom':
            return self.env[p.atom] if type(p.atom) is str else np.int64(p.atom)
        x, y = map(self.expr, p.args)
        match p.op:
            case 'add': z = x+y
            case 'sub': z = x-y
            case 'mul': z = x*y
            case 'min': z = np.minimum(x, y)
            case 'max': z = np.maximum(x, y)
            case 'lt': z = (x < y).astype(np.int64)
            case 'div': z = x // np.where(y == 0, 1, y)
            case 'mod': z = x % np.maximum(np.abs(y), 1)
            case _: raise ValueError(p.op)
        return np.clip(z, -2**31, 2**31-1)

    def score(self, p):
        if p not in self.cache:
            stop = np.broadcast_to(self.expr(p) <= 0, self.shape)
            k = np.where(stop.any(axis=2), stop.argmax(axis=2), self.shape[2])
            setup, reads, checks, solved = (self.arrays[name][self.row, k].sum(axis=1)
                                            for name in ('setup','reads','checks','solved'))
            overhead = size(p) * np.minimum(k+1, self.shape[2]).sum(axis=1)
            cost = self.n*(setup+overhead) + np.array(self.horizons)*(reads+checks)
            total = 0.0
            for value in (cost/(np.array(self.horizons)*solved)).tolist():
                total += value
            price = total/len(self.horizons)
            self.cache[p] = price, k.astype('uint8').tobytes()
        return self.cache[p]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    data = json.loads((HERE/'results.json').read_text())
    paths, horizons = source()
    task = BatchProblem(a, paths, horizons)
    original = json.loads((HERE.parent/'CP93/expanded.json').read_text())['run']
    method = a.unpack(data['method'])
    strategies = methods(a, method)
    strategies['joint'] = a.unpack(data['joint'])
    frozen = {}
    for seed in SEEDS:
        group = {}
        for arm, proc in strategies.items():
            key = proc, arm == 'no_history'
            if key not in group:
                result = search(task, proc, seed, width=12, batch=64, blank=key[1])
                p = result.pop('winner')
                result['state'] = a.pack(p)
                # Compare with the scalar CP93 semantics for every finalist.
                saved = task.cache.pop(p)
                assert Problem.score(task, p) == saved
                group[key] = result
            frozen[seed, arm] = group[key]
        if seed == 93001:
            base = frozen[seed, 'fixed']
            assert base['curve'] == [r['price'] for r in original['history'][1:]]
            assert base['state'] == a.pack(a.unpack(original['state']).args[0])
        print(seed, {arm: round(frozen[seed, arm]['price'],2) for arm in strategies}, flush=True)
    # Freeze all winners before generating fresh order-6/7 evaluation curves.
    cal, _, large = dataset(a)
    predictor = ranker(a, cal.pool)
    tests = [curve(cal, large, predictor, seed) for seed in range(9900, 9924)]
    records = []
    for (seed, arm), result in frozen.items():
        p = a.unpack(result['state'])
        costs = [bill(tests, len(large.tasks), h, [stop_at(p, path, h) for path in tests], p)
                 for h in HOLDOUT]
        records.append(dict(seed=seed, arm=arm, search=result, program=raw(p),
                            deployment=costs, price=mean(r['per_solve'] for r in costs),
                            coverage=mean(r['coverage'] for r in costs)))
    for name in strategies:
        rows = [r for r in records if r['arm'] == name]
        print(name, 'training', mean(r['search']['price'] for r in rows),
              'deployment', mean(r['price'] for r in rows),
              'coverage', mean(r['coverage'] for r in rows))
    out = HERE/'full.json'
    content = json.dumps(dict(jobs=HOLDOUT, rows=records), separators=(',', ':'))+'\n'
    if args.verify:
        if out.read_text() != content:
            raise ValueError('full replay mismatch')
    else:
        out.write_text(content)


if __name__ == '__main__':
    main()
