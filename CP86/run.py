"""Frozen solver-only comparison. No updates on evaluation rows."""
import json
import random
from collections import Counter
from bridge import Arena, columns, attempt, supports, learn, decide


def panel(n):
    rng = random.Random(86187)
    if n == 3:
        goals = [i for i in range(256) if i not in columns(n)]
        rng.shuffle(goals)
        return goals[:128], goals[128:]
    goals = {}
    full = (1 << (1 << n))-1
    # New structured four-input tasks. No generating tree enters training.
    for _ in range(100000):
        bank = columns(n)
        for _ in range(rng.randint(5, 26)):
            bank.append(full ^ (rng.choice(bank) & rng.choice(bank)))
        t = bank[-1]
        if all(any(((t >> i) ^ (t >> (i ^ (1 << j)))) & 1
                   for i in range(1 << n)) for j in range(n)):
            goals[t] = None
        if len(goals) == 256:
            return list(goals)[:128], list(goals)[128:]
    raise RuntimeError('panel incomplete')


def experiment(n, cap):
    train, test = panel(n)
    rows, evidence = [], []
    for t in train:
        outcomes = [attempt(n, t, j, cap) for j in (0,1)]
        available = [[j] for j,(p,_) in enumerate(outcomes) if p is not None]
        minimal, _ = supports(available)
        rows.append((t, *(frozenset([j]) in minimal for j in (0,1)),
                     *(c for _,c in outcomes)))
        evidence.append([t, outcomes])
    yield dict(n=n, cap=cap, arm='train', rows=evidence)
    for arm, rounds, depth in [('fifo',0,0), ('nand',0,0), ('share',0,0),
                               ('global',0,0), ('basic1',0,1), ('generated1',2,1),
                               ('basic3',0,3), ('generated3',2,3)]:
        trace, fit, a = [], Counter(), Arena()
        if arm in ('fifo','nand','share'):
            policy = a.atom(int(arm=='nand'))
        else:
            policy = learn(a, n, rows, rounds, depth, fit, trace)
        packed = a.pack(policy)
        b = Arena()
        tree = b.unpack(json.loads(json.dumps(packed)))
        results = []
        for t in test:
            meter = Counter()
            j = decide(tree, t, n, meter)
            paid = sum(meter.values())
            plan = [(j, cap-paid)] if arm != 'share' else [(0,cap//2),(1,cap-cap//2)]
            tries = []
            for route, limit in plan:
                p, c = attempt(n, t, route, limit)
                tries.append([route, limit, p, c])
                if p is not None:
                    break
            results.append([t, meter, tries])
        yield dict(n=n, cap=cap, arm=arm, fit=fit, trace=trace,
                   tree=packed, rows=results)


if __name__ == '__main__':
    for n in (3,4):
        for cap in (180,720,2880):
            for rec in experiment(n,cap):
                print(json.dumps(rec,separators=(',',':')),flush=True)
