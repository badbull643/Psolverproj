"""Follow-up: cover the one-operation space before applying generic B edits."""
import argparse
import json
from itertools import product
from random import Random
from policy import Arena, HERE, FIELDS, dataset, ranker, curve, raw, stop_at, size
from evolve import edit, initial, OPS
from run import fixed_table, evaluate
from transfer import EXTRA


def fit(a, paths, horizons, n):
    fields = (*FIELDS, *(2**i for i in range(2, 11)))
    atoms = [a.atom(x) for x in (*fields, -1, 0, 1, 2)]
    pool = atoms + [a.call(op, x, y) for op, x, y in product(OPS, atoms, atoms)]
    rng = Random(93001)
    editor = initial(a)[1]
    seen = set()
    history = []
    # Cache identical states. Programs can only see the current prefix.
    states = {}
    ids = []
    for path in paths:
        row = []
        for point in path[:-1]:
            key = tuple(point['state'].values())
            states.setdefault(key, (len(states), point['state']))
            row.append(states[key][0])
        ids.append(row)
    environments = [[dict(state, jobs=h) for _, state in states.values()] for h in horizons]
    from evolve import evaluate as interpret
    def score(p):
        score_sum = 0
        behavior = []
        nodes = size(p)
        for h, envs in zip(horizons, environments):
            cache = {}
            cost = solved = 0
            for path, indices in zip(paths, ids):
                i = 0
                for j in indices:
                    if j not in cache:
                        cache[j] = interpret(p, envs[j]) > 0
                    if not cache[j]:
                        break
                    i += 1
                behavior.append(i)
                point = path[i]
                setup = point['setup'] + nodes * min(i+1, len(indices))
                cost += n*setup + h*(point['reads'] + point['checks'])
                solved += point['solved']
            score_sum += cost/(h*solved)
        return score_sum/len(horizons), tuple(behavior)

    best = {}
    for generation in range(7):
        for prog in pool:
            if prog in seen:
                continue
            seen.add(prog)
            price, key = score(prog)
            if key not in best or price < best[key][0]:
                best[key] = price, prog
        leaders = sorted(best.values(), key=lambda pair: pair[0])[:12]
        price, winner = leaders[0]
        history.append(dict(program=raw(winner), price=price, unique=len(seen),
                            behaviors=len(best)))
        print(generation, history[-1], flush=True)
        pool = [edit(a, editor, p, tuple(rng.getrandbits(24) for _ in range(4)), fields)
                for _, p in leaders for _ in range(64)]
    return winner, history


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    cal, small, large = dataset(a)
    predictor = ranker(a, cal.pool)
    paths = json.loads((HERE/'curves.json').read_text())['train']
    horizons = json.loads((HERE/'transfer.json').read_text())['horizons']
    prog, history = fit(a, paths, horizons, len(small.tasks))
    from run import bill
    from statistics import mean
    prices = [bill(paths, len(small.tasks), h, [stop_at(prog, path, h) for path in paths],
                   prog)['per_solve'] for h in horizons]
    assert abs(mean(prices) - history[-1]['price']) < 1e-7
    run = dict(seed=93001, state=a.pack(a.call('cp93', prog)), history=history)
    table = {}
    for h in EXTRA:
        controls = fixed_table(paths, len(small.tasks), h)
        table[h] = min(range(len(controls)), key=lambda k: controls[k]['per_solve'])
    tests = [curve(cal, large, predictor, s) for s in range(9800, 9824)]
    results = evaluate(tests, len(large.tasks), [run], table, EXTRA)
    path = HERE / 'expanded.json'
    content = json.dumps(dict(run=run, results=results), separators=(',', ':')) + '\n'
    if args.verify:
        if content != path.read_text():
            raise ValueError('expanded replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
