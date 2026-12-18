"""Reversible B-generated encodings of observed terminal behavior."""
from pathlib import Path
from random import Random
import sys
import json
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP94'))
sys.path.insert(1, str(HERE.parent))
from CP94.engine import (Arena, TERMS, Problem, search, source, evaluate, raw, size,
                    baseline, OPS, edit, initial, sites)

NAMES = (*TERMS, -1, 0, 1, 2)


def panel(paths, jobs):
    # Evaluate the full terminal vocabulary, without supplying names to probes.
    envs = [dict(point['state'], jobs=h) for path, h in zip(paths, jobs, strict=True)
            for point in path[:-1]]
    return np.array([[t if type(t) is int else env[t] for env in envs]
                     for t in NAMES], dtype=np.int64)


def transform(a, rng, n):
    """Propose a reordering in B. Reject duplicates of the identity.
    Sort by program outputs with input position breaking ties. This always
    gives a bijection, including when two outputs coincide.
    """
    seed = a.atom('i')
    leaves = ('i', n, *(rng.randrange(-2*n, 2*n+1) for _ in range(5)))
    for _ in range(200):
        p = seed
        for _ in range(rng.randint(1, 5)):
            p = edit(a, initial(a)[1], p, tuple(rng.getrandbits(24) for _ in range(4)), leaves)
        keys = [evaluate(p, {'i': i}) for i in range(n)]
        order = sorted(range(n), key=keys.__getitem__)
        if order != list(range(n)):
            return order, raw(p)
    raise RuntimeError('no nonidentity encoding')


def encode(a, matrix, seed, kind):
    rng = Random(seed)
    symbols, codes = np.unique(matrix, return_inverse=True)
    codes = codes.reshape(matrix.shape)
    log = []
    def perm(n):
        if kind == 'generated':
            indices, prog = transform(a, rng, n)
            log.append(prog)
            return indices
        return rng.sample(range(n), n)
    cols, rows = map(perm, matrix.shape)
    if kind == 'generated':
        tokens = np.array(perm(len(symbols))) + rng.randint(-1000, 1000)
        wire = tokens[codes]
    elif kind == 'fresh':
        tokens = np.array(rng.sample(range(-1000000, 1000000), len(symbols)))
        wire = tokens[codes]
    elif kind == 'private':
        # Extra stress test: each column even has its own codebook.
        tokens = np.array([rng.sample(range(-1000000, 1000000), len(symbols))
                           for _ in cols])
        wire = tokens[np.arange(len(cols))[:, None], codes]
    else:
        raise ValueError(kind)
    view = wire[cols][:, rows]
    # Confirm the representation can be decoded without revealing the decoder.
    unshuffled = view[np.argsort(cols)][:, np.argsort(rows)]
    for i, line in enumerate(unshuffled):
        inv = dict(zip(tokens[i] if kind == 'private' else tokens, symbols, strict=True))
        assert [inv[x] for x in line] == matrix[i].tolist()
    return view, cols, log


def cp94(a):
    return a.unpack(json.loads((HERE.parent/'CP94/results.json').read_text())['method'])


def apply_op(op, x, y):
    match op:
        case 'add': out = x+y
        case 'sub': out = x-y
        case 'mul': out = x*y
        case 'min': return np.minimum(x, y)
        case 'max': return np.maximum(x, y)
        case 'lt': return (x < y).astype(np.int64)
        case 'div': return np.clip(x // np.where(y == 0, 1, y), -2**31, 2**31-1)
        case 'mod': return x % np.maximum(np.abs(y), 1)
        case _: raise ValueError(op)
    return np.clip(out, -2**31, 2**31-1)


def probe(program, matrices):
    """One B binary map and one left fold over ordered pairs of readings."""
    x, y = matrices[..., :, None], matrices[..., None, :]
    slot = np.arange(matrices.shape[-2], dtype=np.int64)[None, :, None, None]
    def visit(node):
        if node.kind == 'atom':
            if type(node.atom) is int:
                return np.int64(node.atom)
            return {'x': x, 'y': y, 'slot': slot}[node.atom]
        return apply_op(node.op, *map(visit, node.args))
    values = visit(program.args[0])
    values = np.broadcast_to(values, (*matrices.shape, matrices.shape[-1]))
    flat = values.reshape(*matrices.shape[:2], -1)
    op = program.op
    if op == 'min': return flat.min(axis=-1)
    if op == 'max': return flat.max(axis=-1)
    if op == 'add': return flat.sum(axis=-1)
    if op == 'sub': return 2*flat[..., 0]-flat.sum(axis=-1)
    raise ValueError(op)


def scalar(program, line, slot):
    # Scalar reference for independently checking the vectorized interpreter.
    values = [evaluate(program.args[0], dict(x=int(x), y=int(y), slot=slot))
              for x in line for y in line]
    v = values[0]
    for x in values[1:]:
        v = OPS[program.op](v, x)
    return v
