"""CP90 finite equation search. Run from a checkout of Psolverproj."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / 'CP88' / 'lab'
sys.path.insert(0, str(LAB))
import continuous as finite
from lab import Arena, sites, put, raw

LIMIT = 96
SLICES = 6


def inputs(a):
    graph = json.loads((LAB / 'campaign_tasks.json').read_text())['stream']
    tasks = [t for t in a.unpack(graph).args if t.op == 'separate']
    # Equal tables never separate. This exposes the unmodified reset stream
    # without looking at the answers to any campaign job.
    table = a.datum(((0,),))
    dummy = a.call('separate', table, table)
    session = finite.Session(a, 'reset', [], bare=True)
    pool = []
    for i in range(SLICES):
        session.todo.append(dummy)
        event = session.step(resume=bool(i))
        trials = event.args[1].args
        pool.extend(row.args[0] for row in trials)
        if len(trials) < finite.LIMIT:
            break
    assert len(set(pool)) == len(pool)
    return tasks, tuple(pool)


class Bench:
    """Only the evaluator sees task outcomes. Caching charges full logical work."""
    def __init__(self, a, tasks, pool):
        self.a, self.tasks, self.pool = a, tasks, pool
        self.cache = {}
        self.work = Counter()

    def trial(self, task, i):
        key = task, i
        if key not in self.cache:
            m = Counter()
            ok, detail = finite.check(self.a, task, self.pool[i], m)
            if ok and not finite.audit(self.a, task, self.pool[i]):
                raise ValueError('witness failed independent evaluation')
            self.cache[key] = ok, m['cell_reads'], detail
        return self.cache[key]

    def run(self, order, overhead=0, record=False):
        a = self.a
        totals = Counter(solved=0, checks=0, reads=0, overhead=overhead)
        rows, events = [], []
        for task in self.tasks:
            trials = []
            reads = 0
            for count, i in enumerate(order[:LIMIT], 1):
                ok, cells, detail = self.trial(task, i)
                reads += cells
                if record:
                    trials.append(a.call('test', self.pool[i], a.atom(ok),
                                         a.atom(cells), a.datum(detail)))
                if ok:
                    break
            totals.update(solved=int(ok), checks=count, reads=reads)
            rows.append([i if ok else None, count, reads])
            if record:
                events.append(a.call('search', task, a.seq(*trials)))
        totals['cost'] = totals['checks'] + totals['reads'] + overhead
        self.work.update(totals)
        self.work['runs'] += 1
        return dict(totals), rows, a.seq(*events) if record else None


def observations(a, history, pool):
    # Aggregate the B trial graph by equation. No untried outcomes exposed.
    counts = {t: [0, 0, 0] for t in pool}
    for event in history.args:
        for test in event.args[1].args:
            t, ok, cost, _ = test.args
            row = counts[t]
            row[0] += 1
            row[1] += int(ok.atom)
            row[2] += cost.atom
    return a.seq(*(a.datum((i, *counts[t])) for i, t in enumerate(pool)))
