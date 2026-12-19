"""Randomized observation schedules and an independent deployment order."""
from pathlib import Path
from random import Random
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP91'))
from probes import Arena, Bench, collect, features, inputs, label, decode, used, raw
from evolve import evaluate, evolve, sites
from search import LIMIT


def schedule(n, tasks, seed):
    rng = Random(seed)
    return [rng.sample(range(n), n) for _ in tasks], rng.sample(range(n), n)


def observe(bench, seed, selected=None):
    orders, deploy = schedule(len(bench.pool), bench.tasks, seed)
    cols, counts = collect(bench.a, bench.pool, bench.tasks, selected, orders=orders)
    return deploy, cols, counts


def touched(bench, seed):
    # Diagnostic only. Never pass the visited mask to the learned program.
    orders, _ = schedule(len(bench.pool), bench.tasks, seed)
    seen = set()
    for task, order in zip(bench.tasks, orders, strict=True):
        for i in order[:LIMIT]:
            seen.add(i)
            if bench.trial(task, i)[0]:
                break
    return sorted(seen)


def dataset(a):
    tasks, pool = inputs(a)
    groups = [[t for t in tasks if len(t.args[0].args) in sizes]
              for sizes in ((4,), (5,), (6, 7))]
    assert list(map(len, groups)) == [12, 12, 36]
    return [Bench(a, ts, pool) for ts in groups]


def rows_for(pool, deploy, cols):
    rows = features(pool, cols)
    for position, i in enumerate(deploy):
        rows[i]['index'] = position
    return rows


def predict(prog, rows, deploy):
    values = [evaluate(prog, row) for row in rows]
    return sorted(deploy, key=values.__getitem__), values


class Outcomes:
    """Exact pairwise discrimination on future tasks, half credit for ties."""
    def __init__(self, bench, ids):
        self.ids = ids
        self.wins = dict.fromkeys(ids, 0)
        self.pairs = self.offset = 0
        for task in bench.tasks:
            hits = [i for i in ids if bench.trial(task, i)[0]]
            k = len(hits)
            self.pairs += k * (len(ids) - k)
            self.offset += k * (k - 1)
            for i in hits:
                self.wins[i] += 1

    def credit(self, order, values):
        # For each success count everything ranked after it, then remove
        # all success-success comparisons. Units are half-pairs.
        result = -self.offset
        end = len(order)
        while end:
            j = end - 1
            v = values[order[j]]
            wins = self.wins[order[j]]
            while j and values[order[j-1]] == v:
                j -= 1
                wins += self.wins[order[j]]
            result += wins * (2 * (len(order) - end) + end - j - 1)
            end = j
        return result

    def auc(self, order, values):
        restricted = [i for i in order if i in self.wins]
        if not self.pairs:
            return None
        return round(self.credit(restricted, values) / (2 * self.pairs), 6)
