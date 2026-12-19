"""Search for search methods. No CP93 test curves are used to train them."""
import argparse
import json
from statistics import mean
from random import Random
from engine import Arena, HERE, Problem, baseline, mutate, search, raw, size, source


def learn(a, paths, h):
    tasks = [Problem(a, paths[i:i+4], h[j::4]) for j, i in enumerate(range(0, 16, 4))]
    rng = Random(94000)
    pool = [baseline(a)]
    log = []
    seen = {}
    for generation in range(11):
        if generation == 7:
            # Second stage freezes the jointly learned generator. Give the
            # parent selector its own search budget, retaining the incumbent.
            joint = winner
            pool = [joint]
            seen = {joint: seen[joint]}
            rng = Random(94001)
        if generation:
            pool = [p for p in pool] + [mutate(a, p, rng, 0 if generation >= 7 else None) for p in pool for _ in range(8 if generation < 7 else 6)]
        for method in pool:
            if method in seen:
                continue
            scores = []
            for i, task in enumerate(tasks):
                start = min(price for price, _ in task.start.values())
                for j in range(2):
                    trial = search(task, method, 94100 + 2*i + j)
                    scores.append(mean(trial['curve'])/start)
            seen[method] = (mean(scores), size(method), scores)
        # Keep four procedures with different measured search trajectories.
        pool = []
        distinct = set()
        for p in sorted(seen, key=seen.get):
            key = tuple(seen[p][2])
            if key in distinct:
                continue
            distinct.add(key)
            pool.append(p)
            if len(pool) == 4:
                break
        winner = pool[0]
        log.append(dict(generation=generation, tried=len(seen), method=raw(winner),
                        relative=seen[winner][0], scores=seen[winner][2]))
        print('outer', generation, len(seen), round(seen[winner][0],6), raw(winner), flush=True)
    return winner, joint, log


def methods(a, method):
    base = baseline(a)
    return {'fixed': base, 'generator': a.call('method', base.args[0], *method.args[1:]),
            'selector': a.call('method', method.args[0], *base.args[1:]),
            'both': method, 'no_history': method}


def compare(a, method, paths, horizons):
    # New combinations of calibration paths, batch sizes and random words.
    rows = []
    for j in range(4):
        task = Problem(a, paths[j::4], horizons[j::4])
        for trial in range(6):
            seed = 94200 + 6*j + trial
            row = {}
            for arm, m in methods(a, method).items():
                r = search(task, m, seed, blank=arm=='no_history')
                r['winner'] = raw(r['winner'])
                row[arm] = r
            rows.append(row)
    for arm in rows[0]:
        print(arm, 'final', round(mean(r[arm]['price'] for r in rows),3),
              'trajectory', round(mean(mean(r[arm]['curve']) for r in rows),3),
              'unique', round(mean(r[arm]['unique'] for r in rows),2),
              'wins', sum(r[arm]['price'] < r['fixed']['price'] for r in rows),
              'losses', sum(r[arm]['price'] > r['fixed']['price'] for r in rows), flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    paths, h = source()
    method, joint, log = learn(a, paths, h)
    wire = a.pack(method)
    restored = Arena().unpack(wire)
    assert raw(method) == raw(restored)
    rows = compare(a, a.unpack(wire), paths, (5, 17, 31, 49, 66, 85, 105, 135, 175, 220,
                                       275, 320, 399, 440, 500, 560, 640, 720, 811, 900))
    result = dict(method=wire, joint=a.pack(joint), log=log, pairs=rows)
    path = HERE/'results.json'
    content = json.dumps(result, separators=(',', ':'))+'\n'
    if args.verify:
        if content != path.read_text():
            raise ValueError('discovery replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
