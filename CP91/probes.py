"""CPython 3.12 local return events. No source edits or result-specific selectors."""
import sys
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from types import CodeType
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / 'CP90'))
from search import Arena, Bench, LIMIT, inputs, observations, finite, raw, sites
from evolve import OPS, rank, evolve, FIELDS


def descendants(code):
    yield code
    for x in code.co_consts:
        if isinstance(x, CodeType):
            yield from descendants(x)


# Scope of instrumentation, including nested function bodies.
CODES = {c.co_qualname: c for f in (finite.check, finite.truth)
         for c in descendants(f.__code__)}


@contextmanager
def monitor(names, receive):
    m = sys.monitoring
    tool = next(i for i in range(6) if m.get_tool(i) is None)
    m.use_tool_id(tool, 'CP91')
    event = m.events.PY_RETURN
    try:
        m.register_callback(tool, event, receive)
        for name in names:
            m.set_local_events(tool, CODES[name], event)
        yield
    finally:
        for name in names:
            m.set_local_events(tool, CODES[name], 0)
        m.register_callback(tool, event, None)
        m.free_tool_id(tool)


def leaves(value, path=()):
    if type(value) in (int, bool):
        yield path, int(value)
    elif isinstance(value, (list, tuple)):
        for i, child in enumerate(value):
            yield from leaves(child, path + (i,))


def collect(a, pool, tasks, selected=None, *, orders=None, after_task=None):
    """None explores the schema. Otherwise stream only requested reductions."""
    full = selected is None
    sources = {} if full else {name: [] for name, _, _ in selected}
    for name, path, op in selected or ():
        sources[name].append((path, op))
    columns = {}
    counts = Counter()

    def receive(code, offset, value):
        name = code.co_qualname
        counts[name] += 1
        if full:
            for path, v in [(None, 1), *leaves(value)]:
                for op in OPS:
                    update((name, path, op), v)
        else:
            for path, op in sources[name]:
                v = value
                for j in path or ():
                    v = v[j]
                update((name, path, op), 1 if path is None else int(v))

    def update(key, v):
        col = columns.get(key)
        if col is None:
            col = columns[key] = [None] * len(pool)
        prev = col[index]
        x = v if prev is None else OPS[key[2]](prev, v)
        col[index] = max(-2**31, min(2**31 - 1, x))

    # Re-execute the cold search directly. No saved trace is needed.
    if full or selected:
        with monitor(CODES if full else sources, receive):
            if orders is None:
                orders = [range(len(pool))] * len(tasks)
            reads = checks = 0
            for task, order in zip(tasks, orders, strict=True):
                for index in order[:LIMIT]:
                    term = pool[index]
                    meter = Counter()
                    ok, _ = finite.check(a, task, term, meter)
                    if after_task is not None:
                        checks += 1
                        reads += meter['cell_reads']
                    if ok:
                        break
                if after_task is not None and not after_task(columns, counts, checks, reads):
                    break
    return {k: tuple(x or 0 for x in col) for k, col in columns.items()}, dict(counts)


def label(key):
    return json.dumps(key, separators=(',', ':'))


def decode(key):
    name, path, op = json.loads(key)
    return name, None if path is None else tuple(path), op


def used(program):
    return sorted({n.atom for _, n in sites(program)
                   if isinstance(n.atom, str) and n.atom != 'index'})


def features(pool, columns):
    return [dict(index=i, **{label(k): col[i] for k, col in columns.items()})
            for i in range(len(pool))]


def charge(program, rows, counts):
    order, cost = rank(program, rows)
    # Charge each selected scalar fold for every event, even when cached.
    return order, cost + sum(counts[decode(k)[0]] for k in used(program))
