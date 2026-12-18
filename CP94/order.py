"""Follow-up: permute operand slots without changing the initial archive."""
import argparse
import json
from random import Random
from statistics import mean
from engine import Arena, HERE, Problem, search, baseline, source

SIZES = (5, 17, 31, 49, 66, 85, 105, 135, 175, 220, 275, 320, 399, 440, 500, 560, 640, 720, 811, 900)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    data = json.loads((HERE/'results.json').read_text())
    paths, _ = source()
    method = a.unpack(data['method'])
    trials = []
    for j in range(4):
        task = Problem(a, paths[j::4], SIZES[j::4])
        leaves = task.leaves[:]
        for k in range(6):
            i = 6*j + k
            seed = 94200 + i
            for repeat in range(5):
                task.leaves = leaves[:]
                if repeat:
                    Random(94400+4*i+repeat).shuffle(task.leaves)
                row = dict(seed=seed, repeat=repeat, first=task.leaves[0].atom)
                for name, proc in [('fixed', baseline(a)), ('both', method), ('no_history', method)]:
                    r = search(task, proc, seed, blank=name=='no_history')
                    if not repeat:
                        assert r['curve'] == data['pairs'][i][name]['curve']
                    row[name] = r['price']
                trials.append(row)
    for shuffled in (False, True):
        rows = [r for r in trials if bool(r['repeat']) == shuffled]
        for key in ('fixed','both','no_history'):
            print(shuffled, key, mean(r[key] for r in rows),
                  sum(r[key] < r['fixed'] for r in rows),
                  sum(r[key] > r['fixed'] for r in rows))
    output = HERE/'order.json'
    content = json.dumps(trials, separators=(',', ':'))+'\n'
    if args.verify:
        if output.read_text() != content:
            raise ValueError('order diagnostic mismatch')
    else:
        output.write_text(content)


if __name__ == '__main__':
    main()
