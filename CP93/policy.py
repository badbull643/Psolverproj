"""Causal stopping decisions for a frozen CP92 equation ranker."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP92'))
from worlds import (Arena, Bench, collect, dataset, decode, evaluate, evolve,
                    predict, raw, rows_for, schedule, sites, used)


def ranker(a, pool):
    cp = json.loads((HERE.parent / 'CP92/results.json').read_text())
    if hashlib.sha256(json.dumps(a.pack(a.seq(*pool))).encode()).hexdigest() != cp['stream']:
        raise ValueError('CP92 candidate stream changed')
    best = max((r for r in cp['runs'] if r['arm'] == 'discover'),
               key=lambda r: r['training_auc'])
    return a.unpack(best['state']).args[0]


def size(program):
    return sum(1 for _ in sites(program))


FIELDS = ('index', 'jobs', 'checks', 'reads', 'updates', 'last_checks', 'last_reads')


def decide(program, state, jobs):
    return evaluate(program, dict(state, jobs=jobs)) > 0


def gate_work(program, stop, limit):
    return size(program) * min(stop + 1, limit)


def execute(cal, predictor, seed, program=None, jobs=None, record=None):
    """Collect once, stopping before the next calibration task. No target data."""
    orders, deploy = schedule(len(cal.pool), cal.tasks, seed)
    probes = [decode(k) for k in used(predictor)]
    state = dict.fromkeys(FIELDS, 0)
    del state['jobs']
    ranking = len(deploy) * (size(predictor) + len(deploy).bit_length())

    def plan(cols):
        if state['index'] == 0:
            return deploy, 0
        filled = {k: tuple(x or 0 for x in col) for k, col in cols.items()}
        order, _ = predict(predictor, rows_for(cal.pool, deploy, filled), deploy)
        return order, ranking

    def proceed(cols):
        if record is not None:
            order, cost = plan(cols)
            record.append((state.copy(), order, cost))
        if state['index'] == len(cal.tasks):
            return False
        return program is None or decide(program, state, jobs)

    def after(cols, counts, checks, reads):
        state.update(index=state['index'] + 1, checks=checks, reads=reads,
                     updates=sum(counts[name] for name, _, _ in probes),
                     last_checks=checks-state['checks'], last_reads=reads-state['reads'])
        return proceed(cols)

    cols = {}
    if proceed(cols):
        cols, _ = collect(cal.a, cal.pool, cal.tasks, probes, orders=orders, after_task=after)
    order, cost = plan(cols)
    gate = 0 if program is None else gate_work(program, state['index'], len(cal.tasks))
    return order, dict(state, ranking=cost, gate=gate)


def setup(state):
    return sum(state[k] for k in ('checks', 'reads', 'updates', 'ranking', 'gate'))


def curve(cal, target, predictor, seed):
    trace = []
    execute(cal, predictor, seed, record=trace)
    out = []
    for state, order, cost in trace:
        score = target.run(order)[0]
        out.append(dict(state=state, setup=setup(dict(state, ranking=cost, gate=0)),
                        solved=score['solved'], checks=score['checks'], reads=score['reads']))
    return out


def stop_at(program, path, jobs):
    for i, point in enumerate(path[:-1]):
        if not decide(program, point['state'], jobs):
            return i
    return len(path)-1
