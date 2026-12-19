"""Evaluate frozen CP95 orderings at the full CP94 search budget."""
import argparse
from statistics import mean
from experiment import measurements, ordering
from views import (Arena, HERE, Problem, cp94, panel, source, encode, search,
                   np, json, baseline)
from full import BatchProblem, HOLDOUT, dataset, ranker, bill, curve, stop_at


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    paths, h = source()
    task = BatchProblem(a, paths, h)
    leaves = task.leaves[:]
    method = cp94(a)
    original, *probes = a.unpack(json.loads((HERE/'results.json').read_text())['state']).args
    varied = a.unpack(json.loads((HERE/'transfer.json').read_text())['state'])
    m = panel(paths, h[:len(paths)])
    ref = measurements(probes, m)
    records = []
    for seed in range(96000,96006):
        view, ids, _ = encode(a, m, seed, 'private')
        f = measurements(probes, view)
        assert np.array_equal(ref[ids], f)
        rank = ordering(a, f, len(probes))
        for arm, order, proc in [('fixed', range(len(ids)), baseline(a)),
                                 ('raw', range(len(ids)), method),
                                 ('original', rank(original), method),
                                 ('varied', rank(varied), method)]:
            task.leaves = [leaves[ids[i]] for i in order]
            trial = search(task, proc, seed, width=12, batch=64)
            winner = trial.pop('winner')
            val = task.cache.pop(winner)
            assert Problem.score(task, winner) == val
            records.append(dict(seed=seed, arm=arm, first=task.leaves[0].atom,
                                state=a.pack(winner), search=trial))
        print('frozen', seed, flush=True)
    cal, _, large = dataset(a)
    predictor = ranker(a, cal.pool)
    tests = [curve(cal, large, predictor, seed) for seed in range(96100,96124)]
    for row in records:
        p = a.unpack(row['state'])
        costs = [bill(tests, len(large.tasks), j, [stop_at(p, path, j) for path in tests], p)
                 for j in HOLDOUT]
        row.update(costs=costs, price=mean(x['per_solve'] for x in costs),
                   coverage=mean(x['coverage'] for x in costs))
    for arm in ('fixed','raw','original','varied'):
        rows = [r for r in records if r['arm']==arm]
        print(arm, mean(r['search']['price'] for r in rows),
              mean(r['price'] for r in rows), mean(r['coverage'] for r in rows))
    content = json.dumps(dict(jobs=HOLDOUT, rows=records), separators=(',', ':'))+'\n'
    path = HERE/'deployment.json'
    if args.verify:
        if path.read_text()!=content:
            raise ValueError('deployment replay mismatch')
    else:
        path.write_text(content)


if __name__=='__main__':
    main()
