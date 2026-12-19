"""Discover return-stream observers and replay their selective collection."""
import argparse
import hashlib
import json
from random import Random
from statistics import mean

from probes import (Arena, Bench, HERE, inputs, observations, raw, rank, evolve,
                    FIELDS, collect, label, decode, features, used, charge)


def digest(a, node):
    return hashlib.sha256(json.dumps(a.pack(node)).encode()).hexdigest()


def replay(a, pool, tasks, program):
    selected = [decode(k) for k in used(program)]
    cols, counts = collect(a, pool, tasks, selected)
    return charge(program, features(pool, cols), counts), cols, counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    a = Arena()
    tasks, pool = inputs(a)
    train = [t for t in tasks if len(t.args[0].args) <= 5]
    test = [t for t in tasks if len(t.args[0].args) > 5]
    identity = list(range(len(pool)))
    base, _, history = Bench(a, train, pool).run(identity, record=True)
    cp90 = json.loads((HERE.parent / 'CP90/results.json').read_text())
    assert digest(a, history) == cp90['history']
    assert digest(a, a.seq(*pool)) == cp90['stream']
    columns, counts = collect(a, pool, train)
    # Remove identical columns using only the training stream. Keep cheapest.
    distinct = {}
    for k in sorted(columns, key=lambda k: (counts[k[0]], label(k))):
        distinct.setdefault(columns[k], k)
    bank = {k: columns[k] for k in distinct.values()}
    discovered = features(pool, bank)
    fixed = [dict(zip(FIELDS, a.value(row), strict=True))
             for row in observations(a, history, pool).args]
    arms = [('index', ('index',), features(pool, {}), rank),
            ('cp90', FIELDS, fixed, rank),
            ('discover', tuple(discovered[0]), discovered,
             lambda prog, rows: charge(prog, rows, counts))]
    result = dict(history=cp90['history'], stream=cp90['stream'], train=base,
                  events=counts, proposals=len(columns), distinct=list(bank), runs=[])
    plans = []
    for seed in (90, 91, 92):
        for arm, fields, rows, ordering in arms:
            bench = Bench(a, train, pool)
            prog, editor, log = evolve(a, bench, rows, seed, True, fields=fields,
                                       ordering=ordering, all_slots=True)
            assert bench.work['runs'] == 792
            state = a.pack(a.call('cp91', prog, editor))
            restored = Arena().unpack(state).args[0]
            plan = ordering(restored, rows)
            record = dict(seed=seed, arm=arm, state=state, log=log,
                          training=dict(bench.work))
            if arm == 'discover':
                selective, cols, events = replay(a, pool, train, restored)
                assert selective == plan
                assert cols == {decode(k): bank[decode(k)] for k in used(prog)}
                assert set(events) == {k[0] for k in cols}
                record.update(selected=list(cols), events=events)
            plans.append((record, restored, plan))
            print(seed, arm, raw(prog), log[-1]['score'], flush=True)
    # No larger task is evaluated during discovery or selection.
    testbench = Bench(a, test, pool)
    result['reset'] = testbench.run(identity)[0]
    for record, prog, plan in plans:
        score, rows, _ = testbench.run(*plan)
        record.update(test=score, rows=rows)
        if record['arm'] == 'discover':
            keys = used(prog)
            # Hold the program fixed and intervene on its measured inputs.
            record['ablations'] = []
            omissions = [keys]
            if len(keys) > 1:
                omissions.extend([k] for k in keys)
            for omit in omissions:
                blanked = [dict(row, **dict.fromkeys(omit, 0)) for row in discovered]
                alt, _ = rank(prog, blanked)
                record['ablations'].append(dict(omit=omit, score=testbench.run(alt)[0]))
            rng = Random(record['seed'])
            shuffled = []
            for _ in range(20):
                perm = rng.sample(identity, len(pool))
                shifted = [dict(discovered[j], index=i) for i, j in enumerate(perm)]
                alt, _ = rank(prog, shifted)
                shuffled.append(testbench.run(alt)[0]['solved'])
            record['shuffled'] = shuffled
            # Diagnostic added after inspecting the first round of ablations.
            # Preserve which equations were attempted, permute their values.
            seen = [i for i in identity if fixed[i]['trials']]
            masked = [dict(row, **dict.fromkeys(keys, int(i in seen)))
                      for i, row in enumerate(discovered)]
            record['presence'] = testbench.run(rank(prog, masked)[0])[0]
            within = []
            for _ in range(100):
                shifted = list(discovered)
                for i, j in zip(seen, rng.sample(seen, len(seen)), strict=True):
                    shifted[i] = dict(discovered[j], index=i)
                alt, _ = rank(prog, shifted)
                s = testbench.run(alt)[0]
                within.append([s['solved'], s['checks'], s['reads']])
            record['within'] = within
            print('presence', record['presence'], 'within', [mean(col) for col in zip(*within)])
            print('off', record['ablations'][0]['score'], 'shuffle', mean(shuffled))
        print(record['seed'], record['arm'], score)
        result['runs'].append(record)
    path = HERE / 'results.json'
    content = json.dumps(result, separators=(',', ':')) + '\n'
    if args.verify:
        if path.read_text() != content:
            raise ValueError('replay mismatch')
    else:
        path.write_text(content)


if __name__ == '__main__':
    main()
