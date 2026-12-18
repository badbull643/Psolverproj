"""A bounded B expression interpreter and self-applicable tree editor."""
import operator
from random import Random

from search import sites, put, raw

OPS = {'add': operator.add, 'sub': operator.sub, 'mul': operator.mul,
       'mod': lambda x, y: x % (abs(y) or 1), 'min': min, 'max': max,
       'div': lambda x, y: x // (y or 1), 'lt': lambda x, y: int(x < y)}
FIELDS = ('index', 'trials', 'hits', 'reads')
DRAWS = ('u', 'v', 'w', 'z', 'size')
BOUND = 31
ROUNDS = 6
BATCH = 32


def evaluate(node, env):
    if node.kind == 'atom':
        return node.atom if type(node.atom) is int else env[node.atom]
    left, right = node.args
    result = OPS[node.op](evaluate(left, env), evaluate(right, env))
    return max(-2**31, min(2**31 - 1, result))


def initial(a):
    return a.atom('index'), a.call('graft', *(a.atom(x) for x in DRAWS[:4]))


def edit(a, editor, target, draws, fields=FIELDS):
    """Interpret graft(position, constructor, left, right) on either program."""
    meta = target.op == 'graft'
    nodes = [(p, n) for p, n in sites(target) if p or not meta]
    env = dict(zip(DRAWS, (*draws, len(nodes)), strict=True))
    pos, op, x, y = (evaluate(arg, env) for arg in editor.args)
    path = nodes[pos % len(nodes)][0]
    leaves = (*(DRAWS if meta else fields), -1, 0, 1, 2)
    bank = [n for _, n in nodes] + [a.atom(k) for k in leaves]
    left, right = bank[x % len(bank)], bank[y % len(bank)]
    form = op % (len(OPS) + 1)
    replacement = a.call(tuple(OPS)[form - 1], left, right) if form else left
    child = put(a, target, path, replacement)
    return child if sum(1 for _ in sites(child)) <= BOUND else target


def rank(program, features):
    keys = [evaluate(program, row) for row in features]
    order = sorted(range(len(keys)), key=keys.__getitem__)
    # Batch-wide charge for evaluating the expression and sorting the pool.
    size = sum(1 for _ in sites(program))
    return order, len(keys) * (size + len(keys).bit_length())


def quality(score):
    return -score['solved'], score['cost']


def evolve(a, bench, features, seed, adaptive, budgets=None, *,
           fields=FIELDS, ordering=rank, all_slots=False):
    rng = Random(seed)
    extra = Random(seed + 1000)
    parent, editor = initial(a)
    log = []
    for generation in range(ROUNDS):
        # Same random inputs in both arms, including unused meta draws.
        draws = [tuple(rng.getrandbits(24) for _ in range(4))
                 for _ in range(BATCH + 3)]
        editors = [editor]
        if adaptive:
            editors.extend(edit(a, editor, editor, d) for d in draws[BATCH:])
        if budgets is not None:
            assert not adaptive
            draws = draws[:BATCH] + [tuple(extra.getrandbits(24) for _ in range(4))
                                     for _ in range(budgets[generation] - BATCH)]
        else:
            draws = draws[:BATCH]
        contests = []
        for generator in (editors if all_slots else dict.fromkeys(editors)):
            candidates = [parent] + [edit(a, generator, parent, d, fields)
                                     for d in draws]
            results = [(bench.run(*ordering(child, features))[0], child)
                       for child in candidates]
            score, winner = min(results, key=lambda pair: quality(pair[0]))
            # Keep the incumbent on ties. Secondary criterion rewards
            # constructors producing useful offspring more consistently.
            key = (quality(score), -sum(s['solved'] for s, _ in results),
                   sum(s['cost'] for s, _ in results))
            contests.append((key, generator, winner, score))
        _, editor, parent, score = min(contests, key=lambda c: c[0])
        log.append(dict(program=raw(parent), editor=raw(editor), score=score,
                        contests=[[raw(e), k] for k, e, _, _ in contests]))
    return parent, editor, log
