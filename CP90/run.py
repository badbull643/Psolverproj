"""Run CP90 and write a portable result. No changes to the default solver."""
import argparse
import hashlib
import json
from random import Random
from time import perf_counter

from search import Arena, Bench, HERE, LAB, LIMIT, inputs, observations, finite, raw
from evolve import BATCH, evolve, rank, FIELDS, initial


def digest(a, node):
    return hashlib.sha256(json.dumps(a.pack(node)).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    a = Arena()
    tasks, pool = inputs(a)
    train = [t for t in tasks if len(t.args[0].args) <= 5]
    test = [t for t in tasks if len(t.args[0].args) > 5]
    assert len(train) == 24 and len(test) == 36 and len(pool) == 473
    identity = list(range(len(pool)))
    baseline = Bench(a, train, pool)
    base, rows, history = baseline.run(identity, record=True)
    graph = observations(a, history, pool)
    features = [dict(zip(FIELDS, a.value(row), strict=True)) for row in graph.args]
    assert rank(initial(a)[0], features)[0] == identity
    result = dict(history=digest(a, history), stream=digest(a, a.seq(*pool)),
                  tasks=hashlib.sha256((LAB / 'campaign_tasks.json').read_bytes()).hexdigest(),
                  features=a.pack(graph), train=base, limit=LIMIT, runs=[])
    programs = []
    for seed in (90, 91, 92):
        budgets = None
        for arm in ('fixed', 'adaptive', 'matched'):
            adaptive = arm == 'adaptive'
            bench = Bench(a, train, pool)
            program, editor, log = evolve(a, bench, features, seed, adaptive, budgets)
            if adaptive:
                budgets = [(BATCH + 1) * len(g['contests']) - 1 for g in log]
            wire = a.pack(a.call('cp90', program, editor))
            # Replay the final policy in a separate arena from its saved state.
            restored = Arena()
            policy, maker = restored.unpack(wire).args
            data = restored.unpack(result['features'])
            assert raw(maker) == raw(editor)
            inputs2 = [dict(zip(FIELDS, restored.value(r), strict=True)) for r in data.args]
            order, overhead = rank(policy, inputs2)
            assert (order, overhead) == rank(program, features)
            programs.append((order, overhead))
            result['runs'].append(dict(seed=seed, arm=arm, log=log,
                                       training=dict(bench.work), state=wire))
            print(seed, arm, log[-1]['score'], raw(program), flush=True)
    # No evaluation on larger tables until every final policy is frozen.
    testbench = Bench(a, test, pool)
    result['test'], result['rows'], _ = testbench.run(identity)
    for run, (order, overhead) in zip(result['runs'], programs, strict=True):
        score, rows, _ = testbench.run(order, overhead)
        run.update(test=score, rows=rows)
        print(run['seed'], run['arm'], score)
    print('reset', result['test'])
    rng = Random(9000)
    result['random'] = [testbench.run(rng.sample(identity, len(pool)))[0]
                        for _ in range(100)]
    print('random', sum(r['solved'] for r in result['random']) / 100)
    for i in range(0, len(programs), 3):
        assert result['runs'][i+1]['training']['runs'] == result['runs'][i+2]['training']['runs']
    # Direct agreement with CP88 on all first slices, including misses.
    for task, row in zip(train + test, baseline.run(identity)[1] + result['rows'], strict=True):
        session = finite.Session(a, 'reset', [task], bare=True)
        event = session.step(allowance=LIMIT)
        assert event.args[3] is (a.atom(None) if row[0] is None else pool[row[0]])
        assert [t.args[0] for t in event.args[1].args] == list(pool[:row[1]])
        assert a.value(event.args[4])['cell_reads'] == row[2]
    path = HERE / 'results.json'
    content = json.dumps(result, separators=(',', ':')) + '\n'
    if args.verify:
        if path.read_text() != content:
            raise ValueError('result mismatch')
    else:
        path.write_text(content)
    print('seconds', round(perf_counter() - start, 2))


if __name__ == '__main__':
    main()
