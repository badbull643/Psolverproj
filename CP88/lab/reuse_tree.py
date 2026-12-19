"""CP86 bridge (local integrated fa301d8). Adapt probes and observe only."""
from collections import defaultdict
def probes(a,n,rounds,meter): return n
def observe(question,goal,n,meter): return goal(question,meter)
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
