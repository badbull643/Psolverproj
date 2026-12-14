"""V109 · naming anything, and necessary information as the source of named ideas.

1. **Anything can be named** (`name_anything`). Objects, quantities, conditions, processes (moves such as "swap two
   entries"), procedures, summaries, invariants and failures all become library entries of the same form:
   name, kind, type, definition, origin, evidence, payoff and a compression score. A named entry can be used again:
   - a named process is a move on objects (it is used to test invariants, and it is available to local search);
   - a named quantity is a function on objects (it is used as a summary, and as an invariant candidate);
   - a named condition is a part of the problem (it is tested for being indispensable).
   Encodings can name sub-terms too: `named("cover", term)` in the term language.

2. **Necessary information** (Daniel's idea; V17–V27):
   - **Sufficient summaries.** A quantity z on objects is sufficient for the question iff the per-object answer
     (valid or not, and the score) is constant on every fibre of z. The test is exact, on all objects of the small
     cases. When it fails, the ambiguity count (conflicting fibres) is the certificate of insufficiency. The cheapest
     sufficient summaries that really compress are named.
   - **Indispensable conditions.** A conjunct of the condition is indispensable iff dropping it changes a small-case
     answer. Redundant conjuncts are reported.
   - **Invariants and monovariants of named processes.** A quantity that a named move never changes (or never
     decreases) on samples is named.

3. **Ranking by compression.** Each named idea gets score = facts it accounts for − size of its definition. The
   library is ordered by this score.
"""
import itertools, random, time
from collections import defaultdict
from . import spaces as SP

# ---------------------------------------------------------------- 1 · naming anything
def name_anything(library, name, kind, definition, origin, evidence=None, type=None, facts=0, size=1, payload=None):
    e = next((x for x in library if x.get('level') == 'name' and x.get('name') == name), None)
    if e is None:
        e = dict(level='name', name=name, kind=kind, definition=definition, origin=origin, evidence=evidence,
                 type=type or kind, facts=facts, size=size, score=facts - size, uses=0)
        if payload is not None: e['payload'] = payload
        library.append(e)
    else:
        e['uses'] = e.get('uses', 0) + 1; e['facts'] = max(e.get('facts', 0), facts); e['score'] = e['facts'] - e['size']
    return e

# ---------------------------------------------------------------- named processes (moves), read off the type of the objects
def processes(S):
    """Named moves on the objects of a space: (name, definition, function x -> list of results)."""
    out = []
    if isinstance(S, SP.Permutations) or isinstance(S, SP.Sequences):
        def swap(x):
            n = len(x); return [tuple(x[k] if k not in (i, j) else (x[j] if k == i else x[i]) for k in range(n)) for i in range(n) for j in range(i + 1, n)]
        out.append(('swap two entries', 'x -> x with the entries at positions i and j exchanged', swap))
        def rot(x): return [tuple(x[1:]) + (x[0],)] if len(x) else []
        out.append(('rotate', 'x -> (x2, ..., xn, x1)', rot))
    if isinstance(S, SP.Sequences):
        def change(x):
            return [tuple(x[:i]) + (s,) + tuple(x[i + 1:]) for i in range(len(x)) for s in S.alphabet if s != x[i]]
        out.append(('change one entry', 'x -> x with one entry replaced by another symbol', change))
    if isinstance(S, SP.Functions):
        def flip(x):
            res = []
            for a in S.domain:
                for c in S.codomain:
                    if c != x[a]:
                        d = dict(x.items()); d[a] = c; res.append(SP.FrozenMap(d.items()))
            return res
        out.append(('recolour one point', 'f -> f with the value at one point changed', flip))
    if isinstance(S, SP.Subsets):
        G = S.ground
        def add(x): return [x | {e} for e in G if e not in x] if S.k is None else []
        def rem(x): return [x - {e} for e in x] if S.k is None else []
        def exch(x): return [(x - {a}) | {b} for a in x for b in G if b not in x]
        if S.k is None:
            out.append(('add one element', 'S -> S + {e}', add)); out.append(('remove one element', 'S -> S - {e}', rem))
        out.append(('exchange one element', 'S -> S - {a} + {b}', exch))
    return out

# ---------------------------------------------------------------- candidate quantities (summaries), built from parts and aggregates
def _coords(e):
    return e if isinstance(e, tuple) and all(isinstance(c, int) for c in e) else ((e,) if isinstance(e, int) else None)

def quantities(S):
    """Quantities on objects: an aggregate (count, coordinate sum) of a part of the object, optionally restricted to
    elements whose coordinate sum or one coordinate has a given residue, optionally reduced mod 2 or 3."""
    parts = []
    if isinstance(S, SP.Subsets): parts.append(('S', 'the set', lambda x: list(x)))
    elif isinstance(S, SP.Functions):
        for v in S.codomain: parts.append((f'{v}', f'the points with value {v}', (lambda v: lambda x: [a for a in x if x[a] == v])(v)))
    elif isinstance(S, SP.Permutations):
        # each quantity reads the object itself (its own items, in order), so it applies at every size
        parts.append(('fixed', 'the fixed points', lambda x: [i for i, (y, it) in enumerate(zip(x, sorted(x))) if y == it]))
        parts.append(('exceed', 'the positions i with x[i] > item i', lambda x: [i for i, (y, it) in enumerate(zip(x, sorted(x))) if y > it]))
        parts.append(('inv', 'the inverted pairs', lambda x: [(i, j) for i in range(len(x)) for j in range(i + 1, len(x)) if x[i] > x[j]]))
    elif isinstance(S, SP.Sequences):
        for s in S.alphabet: parts.append((f'{s}', f'the positions holding {s}', (lambda s: lambda x: [i for i, y in enumerate(x) if y == s])(s)))
    out = []
    for pn, pd, pf in parts:
        filters = [('', '', lambda e: True, 0)]
        for m in (2, 3):
            for r in range(m):
                filters.append((f'[sum%{m}={r}]', f' whose coordinate sum is {r} mod {m}', (lambda m, r: lambda e: (_coords(e) is not None and sum(_coords(e)) % m == r))(m, r), 1))
                for j in (0, 1):
                    filters.append((f'[c{j}%{m}={r}]', f' whose coordinate {j} is {r} mod {m}', (lambda m, r, j: lambda e: (_coords(e) is not None and len(_coords(e)) > j and _coords(e)[j] % m == r))(m, r, j), 1))
        for fn, fd, ff, fc in filters:
            for agg, ad, af, ac in [('#', 'the number of', lambda es: len(es), 1), ('sum', 'the coordinate sum of', lambda es: sum(sum(_coords(e)) for e in es if _coords(e) is not None), 2)]:
                for red, rd, rf, rc in [('', '', lambda v: v, 0), (' mod 2', ', mod 2', lambda v: v % 2, 1), (' mod 3', ', mod 3', lambda v: v % 3, 1)]:
                    nm = f'{agg} {pn}{fn}{red}'
                    df = f'{ad} {pd}{fd}{rd}'
                    q = (lambda pf, ff, af, rf: lambda x: rf(af([e for e in pf(x) if ff(e)])))(pf, ff, af, rf)
                    out.append((nm, df, q, 1 + fc + ac + rc))
    return out

# ---------------------------------------------------------------- 2 · necessary information
def _objects(spec, P, cap, deadline):
    S = spec.space(P)
    try: n = S.size()
    except Exception: n = None
    if n is None or n > cap: return None, S
    xs = []
    for x in S:
        if time.time() > deadline: return None, S
        xs.append(x)
    return xs, S

def _value(spec, P, x):
    ok = spec.holds(x, P)
    if spec.kind in ('max', 'min') and ok: return (True, spec.val(x, P))
    return ok

def sufficient_summaries(spec, P, p, deadline, log, cap=20000):
    """Test quantities (and pairs) for sufficiency on all objects of the small cases. Returns the named summaries."""
    cases = []
    for n in range(1, 12):
        if time.time() > deadline: break
        Q = dict(P, **{p: n})
        try: xs, S = _objects(spec, Q, cap, deadline)
        except Exception: continue
        if xs is None:
            if cases: break
            continue
        if len(xs) < 8: continue
        try: vals = [_value(spec, Q, x) for x in xs]
        except Exception: continue
        if len(set(map(repr, vals))) < 2: continue
        cases.append((n, S, xs, vals))
        if len(cases) >= 3: break
    if not cases:
        log.append('Necessary information: no small case with enough objects and more than one answer'); return []
    qs = quantities(cases[-1][1])
    if not qs: log.append('Necessary information: no quantities are defined for these objects'); return []
    found = []; best_amb = None
    def test(fs):
        amb_total = 0; fib_total = 0; obj_total = 0
        for n, S, xs, vals in cases:
            fib = defaultdict(set)
            try:
                for x, v in zip(xs, vals): fib[tuple(f(x) for f in fs)].add(repr(v))
            except Exception: return None
            amb_total += sum(1 for s in fib.values() if len(s) > 1); fib_total += len(fib); obj_total += len(xs)
        return amb_total, fib_total, obj_total
    singles = []
    for nm, df, f, size in qs:
        if time.time() > deadline: break
        r = test([f])
        if r is None: continue
        amb, fib, obj = r; singles.append((amb, size, nm, df, f))
        if best_amb is None or amb < best_amb[0]: best_amb = (amb, nm)
        if amb == 0 and fib * 4 <= obj: found.append((size, nm, df, fib, obj))
    if not found:
        singles.sort(key=lambda t: (t[0], t[1]))
        for (a1, s1, n1, d1, f1), (a2, s2, n2, d2, f2) in itertools.combinations(singles[:12], 2):
            if time.time() > deadline: break
            r = test([f1, f2])
            if r and r[0] == 0 and r[1] * 4 <= r[2]: found.append((s1 + s2, f'({n1}, {n2})', f'the pair ({d1}; {d2})', r[1], r[2]))
    found.sort()
    sizes = [c[0] for c in cases]
    if found:
        for size, nm, df, fib, obj in found[:3]:
            log.append(f'Necessary information: "{nm}" ({df}) is a sufficient summary on every small case (sizes {sizes}): '
                       f'the answer is constant on each of its {fib} fibres over {obj} objects')
    elif best_amb is not None:
        log.append(f'Necessary information: no quantity in the grammar (or pair) is sufficient on sizes {sizes}; '
                   f'least ambiguity {best_amb[0]} conflicting fibres, for "{best_amb[1]}" (certificate of insufficiency)')
    return [dict(name=nm, definition=df, fibres=fib, objects=obj, size=size, sizes=sizes) for size, nm, df, fib, obj in found[:3]]

def _conj(t):
    return _conj(t.args[0]) + _conj(t.args[1]) if t.op == 'and' else [t]

def indispensable_conditions(spec, P, p, deadline, log, cap=20000):
    """Drop each top-level conjunct of the condition; it is indispensable iff some small-case answer changes."""
    from . import terms as TM
    if getattr(spec, 'cond_term', None) is None: return []
    cs = _conj(spec.cond_term)
    if len(cs) < 2: return []
    sizes = []
    for n in range(1, 10):
        if time.time() > deadline: break
        Q = dict(P, **{p: n})
        try: xs, S = _objects(spec, Q, cap, deadline)
        except Exception: continue
        if xs: sizes.append((n, Q, xs))
        if len(sizes) >= 3: break
    if not sizes: return []
    def answer(okf, Q, xs):
        good = [x for x in xs if okf(x)]
        if spec.kind == 'count': return len(good)
        if spec.kind in ('max', 'min'):
            vs = [spec.val(x, Q) for x in good]; return (max(vs) if spec.kind == 'max' else min(vs)) if vs else None
        return bool(good)
    out = []
    vn = spec.var_name
    for i, c in enumerate(cs):
        if time.time() > deadline: break
        rest = [d for j, d in enumerate(cs) if j != i]
        t = rest[0]
        for d in rest[1:]: t = TM.Node('and', t, d)
        f = TM.fast(t)
        changed = False
        for n, Q, xs in sizes:
            try:
                a0 = answer(lambda x: spec.holds(x, Q), Q, xs)
                a1 = answer(lambda x: bool(f(dict(Q, **{vn: x}))), Q, xs)
            except Exception:
                changed = None; break
            if a0 != a1: changed = True; break
        if changed is None: continue
        out.append(dict(conjunct=TM.show(c)[:120], indispensable=changed))
    if out:
        ind = [o['conjunct'] for o in out if o['indispensable']]; red = [o['conjunct'] for o in out if not o['indispensable']]
        log.append(f'Necessary information: {len(ind)} of {len(out)} conditions are indispensable on sizes {[s[0] for s in sizes]}' +
                   (f'; redundant there: {"; ".join(red)}' if red else ''))
    return out

def invariants(spec, P, p, deadline, log, samples=150):
    """Quantities that a named process never changes (invariant) or never decreases (monovariant), on samples of
    valid objects. A quantity that is constant over all objects is not counted."""
    rng = random.Random(3)
    Q = None
    for n in (6, 5, 4, 3):
        Qc = dict(P, **{p: n})
        try:
            S = spec.space(Qc); S.sample(rng); Q = Qc; break
        except Exception: continue
    if Q is None: return []
    moves = processes(S); qs = quantities(S)
    if not moves or not qs: return []
    xs = []
    for _ in range(samples * 20):
        if time.time() > deadline or len(xs) >= samples: break
        x = S.sample(rng)
        try:
            if spec.holds(x, Q): xs.append(x)
        except Exception: pass
    if len(xs) < 10: xs = [S.sample(rng) for _ in range(samples)]
    arb = [S.sample(rng) for _ in range(40)]
    def structural(mf, qf, mono):
        # a quantity the move preserves on arbitrary objects is a property of the move, not of the problem: skip it
        for x in arb:
            a = qf(x); ys = mf(x)
            for y in (rng.sample(ys, 10) if len(ys) > 10 else ys):
                b = qf(y)
                if (b != a) if not mono else (b < a): return False
        return True
    found = []
    for mn, md, mf in moves:
        for qn, qd, qf, size in qs:
            if time.time() > deadline: break
            try:
                vals = {qf(x) for x in xs}
                if len(vals) < 2: continue
                inv = True; mono = True; seen = 0
                for x in xs[:60]:
                    a = qf(x); ys = mf(x)
                    for y in (rng.sample(ys, 20) if len(ys) > 20 else ys):
                        b = qf(y); seen += 1
                        if b != a: inv = False
                        if b < a: mono = False
                    if not inv and not mono: break
                if seen and (inv or mono) and not structural(mf, qf, not inv):
                    found.append((size, 'invariant' if inv else 'monovariant', mn, md, qn, qd, seen))
            except Exception:
                continue
    found.sort()
    for size, kind, mn, md, qn, qd, seen in found[:4]:
        log.append(f'Named {kind}: "{qn}" ({qd}) is {"unchanged" if kind == "invariant" else "never decreased"} by the named process '
                   f'"{mn}" ({md}) on {seen} sampled moves')
    return [dict(kind=k, process=mn, quantity=qn, definition=qd, checks=seen, size=size) for size, k, mn, md, qn, qd, seen in found[:4]]

def stage(spec, P, deadline, library, log):
    """Run the necessary-information analysis for each numeric constant; name what it finds."""
    if spec.kind not in ('count', 'max', 'min', 'exists', 'forall'): return
    nps = spec.numeric_params()
    if not nps: return
    p = nps[0]; t0 = time.time(); share = (deadline - t0) / 3
    try: S0 = spec.space(spec.params)
    except Exception: return
    for nm, md, mf in processes(S0):
        name_anything(library, f'process: {nm}', 'process', md, origin=f'the type of the objects in {spec.name}', type='Op(object -> object)', size=1)
    for s in sufficient_summaries(spec, P, p, t0 + share, log):
        name_anything(library, f'{spec.name}: summary {s["name"]}', 'sufficient summary', s['definition'], origin=spec.name,
                      evidence=f'answer constant on all {s["fibres"]} fibres over {s["objects"]} objects (sizes {s["sizes"]})',
                      type='Func(object, value)', facts=s['objects'] // max(1, s['fibres']), size=s['size'])
    for c in indispensable_conditions(spec, P, p, t0 + 2 * share, log):
        name_anything(library, f'{spec.name}: condition {c["conjunct"][:60]}', 'indispensable condition' if c['indispensable'] else 'redundant condition',
                      c['conjunct'], origin=spec.name, type='Bool', size=1, facts=1 if c['indispensable'] else 0)
    for v in invariants(spec, P, p, deadline, log):
        name_anything(library, f'{spec.name}: {v["kind"]} {v["quantity"]} under {v["process"]}', v['kind'], f'{v["definition"]} under {v["process"]}',
                      origin=spec.name, evidence=f'{v["checks"]} sampled moves', type='Func(object, value)', facts=v['checks'] // 20, size=v['size'])
