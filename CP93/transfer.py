"""Post-run diagnostic on new schedules and batch sizes between grid points."""
import argparse
import json
from random import Random
from policy import Arena, HERE, curve, dataset, ranker, execute, setup, stop_at
from run import evaluate, train, fixed_table

EXTRA = (5, 17, 49, 85, 175, 500, 811)
SCHEDULES = range(9700, 9724)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    cal, small, large = dataset(a)
    rank = ranker(a, cal.pool)
    original = json.loads((HERE / 'results.json').read_text())
    first = next(r for r in original['runs'] if r['seed'] == original['best'])
    training = json.loads((HERE / 'curves.json').read_text())['train']
    rng = Random(9381)
    horizons = sorted(set(round(972 ** rng.random()) for _ in range(24)) - set(EXTRA))
    runs, winner, _ = train(a, training, len(small.tasks), horizons,
                            tuple(2**i for i in range(2, 11)))
    second = next(r for r in runs if r['seed'] == winner)
    fixed = {}
    for jobs in EXTRA:
        table = fixed_table(training, len(small.tasks), jobs)
        fixed[jobs] = min(range(len(table)), key=lambda i: table[i]['per_solve'])
    paths = [curve(cal, large, rank, s) for s in SCHEDULES]
    results = evaluate(paths, len(large.tasks), [first, second], fixed, EXTRA)
    # Direct live stopping, with no prefix table available to the program.
    # Recheck every distinct decision length for the first two schedules.
    checked = []
    for i in range(2):
        for r, sizes in [(first, EXTRA + (1, 108, 324, 972)), (second, EXTRA)]:
            prog = a.unpack(r['state']).args[0]
            seen = set()
            for jobs in sizes:
                k = stop_at(prog, paths[i], jobs)
                if k in seen:
                    continue
                seen.add(k)
                order, state = execute(cal, rank, SCHEDULES[i], prog, jobs)
                point = paths[i][k]
                assert all(state[key] == v for key, v in point['state'].items())
                assert setup(state) - state['gate'] == point['setup']
                score = large.run(order)[0]
                assert all(score[key] == point[key] for key in ('solved','reads','checks'))
                checked.append([SCHEDULES[i], jobs, k])
    output = dict(horizons=horizons, runs=runs, winner=winner, results=results, checked=checked)
    path = HERE / 'transfer.json'
    content = json.dumps(output, separators=(',', ':')) + '\n'
    if args.verify:
        if path.read_text() != content:
            raise ValueError('transfer replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
