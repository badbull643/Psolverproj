"""Separate changes in encoding from changes in sample length."""
import argparse
from statistics import mean
from collections import Counter
from experiment import fit, measurements, ordering
from views import (Arena, HERE, Problem, NAMES, cp94, panel, source, encode, search,
                   np, json, raw, Random)
from order import SIZES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    method = cp94(a)
    paths, h = source()
    wire = json.loads((HERE/'results.json').read_text())['state']
    original, *probes = a.unpack(wire).args
    varied, fitting = fit(a, paths, h, probes, method, varied=True)
    print('varied', raw(varied), fitting, flush=True)
    tests = []
    for j in range(4):
        task = Problem(a, paths[j::4], SIZES[j::4])
        leaves = task.leaves[:]
        for k in range(6):
            seed = 95900+j*6+k
            rng = Random(seed)
            panel_paths = rng.sample(paths, 7)
            jobs = rng.sample(SIZES, 7)
            for count in (3, 4, 7):
                m = panel(panel_paths[:count], jobs[:count])
                view, ids, _ = encode(a, m, seed+1000, 'private')
                values = measurements(probes, view)
                assert np.array_equal(values, measurements(probes, m)[ids])
                rank = ordering(a, values, len(probes))
                record = dict(seed=seed, count=count)
                for key, slots in [('raw',range(len(ids))), ('original',rank(original)),
                                   ('varied',rank(varied))]:
                    task.leaves = [leaves[ids[b]] for b in slots]
                    result = search(task, method, seed)
                    record[key] = dict(first=task.leaves[0].atom, price=result['price'])
                tests.append(record)
    for count in (3,4,7):
        rows = [r for r in tests if r['count']==count]
        for key in ('raw','original','varied'):
            print(count, key, mean(r[key]['price'] for r in rows),
                  Counter(r[key]['first'] for r in rows))
    out = HERE/'transfer.json'
    content = json.dumps(dict(rule=raw(varied), state=a.pack(varied), fitting=fitting,
                              tests=tests), separators=(',', ':'))+'\n'
    if args.verify:
        if out.read_text()!=content:
            raise ValueError('transfer replay mismatch')
    else:
        out.write_text(content)


if __name__=='__main__':
    main()
