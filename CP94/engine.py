"""B search procedures over CP93's stopping programs."""
from itertools import product
from pathlib import Path
from random import Random
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP93'))
from policy import Arena, FIELDS, evaluate, raw, size, stop_at
from evolve import OPS, edit, initial, sites, put, BOUND

TERMS = (*FIELDS, *(2**i for i in range(2, 11)))
HISTORY = ('birth', 'parent', 'attempts', 'last', 'total', 'repeats')
INPUTS = ('price', 'size', 'round', *HISTORY)
RANDOM = ('u', 'v', 'w', 'z')


def baseline(a):
    return a.call('method', a.atom('price'), *initial(a)[1].args)


def mutate(a, method, rng, slot=None):
    # CP90 edits one expression in the search procedure. Both components
    # can change. No particular field, operator or direction is preferred.
    pos = rng.randrange(5) if slot is None else slot
    args = list(method.args)
    fields = INPUTS if pos == 0 else (*INPUTS, *RANDOM)
    args[pos] = edit(a, initial(a)[1], args[pos],
                     tuple(rng.getrandbits(24) for _ in RANDOM), fields)
    return a.call('method', *args) if sum(map(size, args)) <= BOUND else method


def graft(a, exprs, program, env, draws, leaves):
    context = dict(env, **dict(zip(RANDOM, draws, strict=True)))
    pos, op, x, y = (evaluate(e, context) for e in exprs)
    nodes = list(sites(program))
    bank = [n for _, n in nodes] + leaves
    left, right = bank[x % len(bank)], bank[y % len(bank)]
    op %= len(OPS) + 1
    repl = a.call(tuple(OPS)[op-1], left, right) if op else left
    child = put(a, program, nodes[pos % len(nodes)][0], repl)
    return child if size(child) <= BOUND else program


class Problem:
    """A synthesis task. Only calibration prefixes and order-5 scores enter."""
    def __init__(self, a, paths, horizons, n=12):
        self.a, self.paths, self.horizons, self.n = a, paths, horizons, n
        self.leaves = [a.atom(x) for x in (*TERMS, -1, 0, 1, 2)]
        self.cache = {}
        self.start = {}
        pool = self.leaves + [a.call(op, x, y) for op, x, y in
                              product(OPS, self.leaves, self.leaves)]
        self.seen = set(pool)
        for p in pool:
            price, behavior = self.score(p)
            if behavior not in self.start or price < self.start[behavior][0]:
                self.start[behavior] = (price, p)

    def score(self, p):
        if p not in self.cache:
            total = 0
            key = []
            nodes = size(p)
            for h in self.horizons:
                cost = solved = 0
                for path in self.paths:
                    k = stop_at(p, path, h)
                    key.append(k)
                    point = path[k]
                    cost += self.n*(point['setup'] + nodes*min(k+1, len(path)-1))
                    cost += h*(point['reads'] + point['checks'])
                    solved += point['solved']
                total += cost / (h * solved)
            self.cache[p] = (total/len(self.horizons), bytes(key))
        return self.cache[p]


def search(task, method, seed, width=4, batch=6, rounds=6, blank=False, trace=None):
    """Same stream of random words and same proposal slots for every method."""
    rng = Random(seed)
    priority, *generator = method.args
    archive = task.start.copy()
    seen = task.seen.copy()
    history = {}
    curve = []
    best = min(archive.values(), key=lambda x: x[0])
    for epoch in range(rounds):
        choices = []
        for price, p in archive.values():
            env = dict.fromkeys(HISTORY, 0)
            if not blank:
                env.update(history.get(p, {}))
            env.update(price=round(price*1000), size=size(p), round=epoch)
            choices.append((evaluate(priority, env), p, env))
        parents = sorted(choices, key=lambda x: x[0])[:width]
        assert len(parents) == width
        for _, p, env in parents:
            past = history.setdefault(p, dict.fromkeys(HISTORY, 0))
            for _ in range(batch):
                draws = tuple(rng.getrandbits(24) for _ in RANDOM)
                child = graft(task.a, generator, p, env, draws, task.leaves)
                price, behavior = task.score(child)
                duplicate = child in seen
                past['attempts'] += 1
                past['last'] = round(price*1000)
                past['total'] += past['last']
                past['repeats'] += int(duplicate)
                if trace is not None:
                    trace.append([epoch, raw(p), raw(child), price, duplicate])
                if duplicate:
                    continue
                seen.add(child)
                history[child] = dict.fromkeys(HISTORY, 0)
                history[child].update(birth=epoch+1, parent=env['price'])
                if behavior not in archive or price < archive[behavior][0]:
                    archive[behavior] = (price, child)
                if price < best[0]:
                    best = (price, child)
        curve.append(best[0])
    return dict(price=best[0], curve=curve, unique=len(seen)-len(task.seen),
                behaviors=len(archive), winner=best[1])


def source():
    root = HERE.parent / 'CP93'
    return (json.loads((root/'curves.json').read_text())['train'],
            json.loads((root/'transfer.json').read_text())['horizons'])
