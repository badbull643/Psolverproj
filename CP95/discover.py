"""Propose B observations and test equality across generated representations."""
from itertools import product
from views import (Arena, HERE, panel, encode, source, NAMES, probe, scalar,
                   OPS, size, raw, Random, edit, initial, np, json)


def proposals(a):
    terminals = ('x', 'y', 'slot', -1, 0, 1, 2)
    atoms = [a.atom(x) for x in terminals]
    base = atoms + [a.call(op, x, y) for op, x, y in product(OPS, atoms, atoms)]
    rng = Random(95001)
    expanded = [edit(a, initial(a)[1], p, tuple(rng.getrandbits(24) for _ in range(4)),
                     terminals) for p in base for _ in range(2)]
    return sorted(dict.fromkeys(base+expanded), key=size)


def learn(a, paths, horizons):
    matrices, alignment, encoding = [], [], []
    for j in range(4):
        m = panel(paths[3*j:3*j+3], horizons[j::4][:3])
        matrices.append(m)
        alignment.append(list(range(len(NAMES))))
        for k in range(4):
            view, cols, log = encode(a, m, 95100+4*j+k, 'generated')
            encoding.append(log)
            matrices.append(view)
            alignment.append(np.argsort(cols))
    matrices = np.stack(matrices)
    aligned = np.array(alignment)
    total = passed = 0
    survivors = {}
    for expr in proposals(a):
        for fold in ('add', 'sub', 'min', 'max'):
            p = a.call(fold, expr)
            total += 1
            scores = np.take_along_axis(probe(p, matrices), aligned, axis=1)
            blocks = scores.reshape(4, 5, -1)
            if not np.all(blocks == blocks[:, :1, :]):
                continue
            if not np.all(np.ptp(blocks[:, 0, :], axis=1) > 0):
                continue
            passed += 1
            key = tuple(int(v) for v in blocks[:, 0].flat)
            survivors.setdefault(key, p)
    return dict(tested=total, passed=passed, encoders=encoding), list(survivors.values())


if __name__ == '__main__':
    a = Arena()
    stats, survivors = learn(a, *source())
    print(stats['tested'], stats['passed'], len(survivors))
    for p in survivors[:15]: print(raw(p))
