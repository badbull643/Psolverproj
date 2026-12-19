"""CP86. Use B nodes for observations, policies and their arguments."""
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'CP85/full_engine'), str(HERE/'pilot/CP86')]
from psolve.base_objects import Arena
from core import columns, search, audit


def supports(routes):
    """Minimal observed sufficient routes and minimal sets hitting every route."""
    families = set(map(frozenset, routes))
    if not families:
        return set(), set()
    small = {r for r in families if not any(s < r for s in families)}
    cuts = {frozenset()}
    for route in small:
        expanded = {c | {x} for c in cuts for x in route}
        cuts = {c for c in expanded if not any(d < c for d in expanded)}
    return small, cuts


def mask(node, inputs, full, meter):
    if node.kind == 'atom':
        j = node.atom
        if type(j) is not int or not 0 <= j < len(inputs):
            raise ValueError('index')
        return inputs[j]
    if node.op != 'nand' or len(node.args) != 2:
        raise ValueError('unknown expression')
    x, y = (mask(k, inputs, full, meter) for k in node.args)
    meter['gate'] += 1
    return full ^ (x & y)


def observe(node, goal, n, meter):
    meter['count'] += 1
    if node.op == 'weight':
        return goal.bit_count()
    if node.op != 'overlap' or len(node.args) != 1:
        raise ValueError('unknown observation')
    meter['and'] += 1
    return (goal & mask(node.args[0], columns(n), (1 << (1 << n))-1, meter)).bit_count()


def probes(a, n, rounds, meter):
    pool = dict(zip(columns(n), (a.atom(i) for i in range(n))))
    for _ in range(rounds):
        old = list(pool.values())
        for i, x in enumerate(old):
            for y in old[i:]:
                p = a.call('nand', x, y)
                z = mask(p, columns(n), (1 << (1 << n))-1, meter)
                pool.setdefault(z, p)
    return [a.call('weight')] + [a.call('overlap', p) for p in pool.values()]


def choice(rows):
    # row = (goal, FIFO success, NAND success, FIFO cost, NAND cost)
    return max((0, 1), key=lambda j: (sum(r[1+j] for r in rows),
                                       -sum(r[3+j] for r in rows)))


def learn(a, n, rows, rounds, depth, meter, trace):
    questions = probes(a, n, rounds, meter)
    vals = {p: {r[0]: observe(p, r[0], n, meter) for r in rows} for p in questions}

    def build(group, left):
        leaf = a.atom(choice(group))
        if not left:
            return leaf
        pos = [r[0] for r in group if r[1] and not r[2]]
        neg = [r[0] for r in group if r[2] and not r[1]]
        if not pos or not neg:
            return leaf
        # Two opposite exclusive winners form a contrast. Refine only
        # where a measurement separates at least one such training pair.
        best = 0
        selected = None
        for p in questions:
            v = vals[p]
            split = sum(v[x] != v[y] for x in pos for y in neg)
            meter['contrast'] += len(pos)*len(neg)
            if split > best:
                selected, best = p, split
        if selected is None:
            trace.append([pos[0], neg[0], 0, None])
            return leaf
        v = vals[selected]
        witness = next((x,y) for x in pos for y in neg if v[x] != v[y])
        trace.append([*witness, best, a.pack(selected)])
        parts = defaultdict(list)
        for r in group:
            parts[v[r[0]]].append(r)
        return a.call('ask', selected, leaf,
                      *(a.call('case', a.atom(k), build(sub, left-1))
                        for k, sub in sorted(parts.items())))
    return build(rows, depth)


def decide(tree, goal, n, meter):
    while tree.op == 'ask':
        question, fallback, *cases = tree.args
        answer = observe(question, goal, n, meter)
        tree = fallback
        for case in cases:
            meter['compare'] += 1
            if case.args[0].atom == answer:
                tree = case.args[1]
                break
    if tree.kind != 'atom' or type(tree.atom) is not int or tree.atom not in (0,1):
        raise ValueError('policy')
    return tree.atom


def attempt(n, goal, route, budget):
    if budget < 0:
        raise ValueError('exceeded budget')
    return search(n, goal, (None, (0,1))[route], [], budget, 0)
