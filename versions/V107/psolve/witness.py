"""V107 · naming witnesses: the optimal objects found at small sizes become a named template that scales.

Procedure (DESIGN.md §4, applied to witnesses instead of constraints):
1. Collect the optimal objects (witnesses) of the small cases, exhaustively, for each size the time allows.
2. Represent each witness by its special part: for a colouring, the cells whose colour differs from the most common
   colour; for a set, its elements. Positions are integers or tuples of integers.
3. Anti-unify witnesses of different sizes: match the special parts element by element (in sorted order) and write
   every coordinate as an affine function a + b·n of the size. Sizes are tried all together, then by residue class.
   A third size, when there is one, is a held-out check.
4. Name the template, build it at sizes beyond the exhaustive range, check it is a valid object there, and compute
   its score. The scores form a sequence that the verb relations describe; its prediction at the stated size is a
   bound (upper for a minimum, lower for a maximum) that matched the true optimum at every exhaustive size.
"""
import itertools, time
from collections import Counter
from fractions import Fraction as F
from . import spaces as SP

def _special(x, default=None):
    """(kind, special part, default) for an object, or None if this representation does not apply. For a map the
    special part is the positions whose value differs from the default (the most common value unless given)."""
    if isinstance(x, SP.FrozenMap):
        if default is None: default = Counter(x.values()).most_common(1)[0][0]
        return 'map', tuple(sorted((k, v) for k, v in x.items() if v != default)), default
    if isinstance(x, frozenset): return 'set', tuple(sorted(x)), None
    return None

def _coords(pos):
    return pos if isinstance(pos, tuple) else (pos,)

def _optima(spec, P, deadline, cap=200000):
    """All optimal objects at the constants P, by listing (None if too many objects or out of time)."""
    S = spec.space(P)
    try:
        n = S.size()
    except Exception:
        n = None
    if n is None or n > cap: return None
    best, W = None, []
    for x in S:
        if time.time() > deadline: return None
        if not spec.holds(x, P): continue
        v = spec.val(x, P)
        if best is None or (v < best if spec.kind == 'min' else v > best): best, W = v, [x]
        elif v == best and len(W) < 400: W.append(x)
    return best, W

def _fit(sizes, parts):
    """Each part is a sorted tuple of positions (or (position, value) pairs). Fit every coordinate as a + b·n.
    Returns the template (a function of n giving the part) or None."""
    if len({len(p) for p in parts}) != 1: return None
    n0, n1 = sizes[0], sizes[1]
    tmpl = []
    for items in zip(*parts):
        val = None
        if isinstance(items[0], tuple) and len(items[0]) == 2 and not isinstance(items[0][1], int):
            if len({it[1] for it in items}) != 1: return None
            val = items[0][1]; items = [it[0] for it in items]
        cs = [_coords(it) for it in items]
        if len({len(c) for c in cs}) != 1: return None
        aff = []
        for j in range(len(cs[0])):
            y0, y1 = cs[0][j], cs[1][j]
            b = F(y1 - y0, n1 - n0); a = y0 - b * n0
            if any(a + b * n != c[j] for n, c in zip(sizes, cs)): return None
            aff.append((a, b))
        tmpl.append((aff, val, isinstance(items[0], tuple)))
    return tmpl

def _build(tmpl, n):
    out = []
    for aff, val, is_tuple in tmpl:
        c = [a + b * n for a, b in aff]
        if any(x.denominator != 1 for x in c): return None
        pos = tuple(int(x) for x in c) if is_tuple else int(c[0])
        out.append(pos if val is None else (pos, val))
    return out

def _show(tmpl):
    def aff(a, b):
        s = []
        if b: s.append(('n' if b == 1 else f'{b}·n'))
        if a or not s: s.append(str(a))
        return ' + '.join(s)
    parts = []
    for afs, val, is_tuple in tmpl:
        c = ', '.join(aff(a, b) for a, b in afs); c = f'({c})' if is_tuple else c
        parts.append(c if val is None else f'{c} -> {val}')
    return '{' + '; '.join(parts) + '}'

def stage(spec, P, p, deadline, log, describe):
    """Witness naming for the constant p. describe(seq, deadline) returns (text, predictor, ...) or None."""
    if spec.kind not in ('min', 'max'): return None
    t0 = time.time()
    found = {}
    for n in range(1, 40):
        if time.time() > deadline - (deadline - t0) * 0.5: break
        Q = dict(P, **{p: n})
        try: r = _optima(spec, Q, deadline - (deadline - t0) * 0.5)
        except Exception: r = None
        if r is None:
            if n > 3: break
            continue
        best, W = r
        if best is None: continue
        found[n] = (best, W)
    if len(found) < 2: log.append('Witness naming: fewer than two sizes could be solved exhaustively'); return None
    log.append('Witness naming: optimal objects collected at sizes ' + ', '.join(f'{n} ({len(W)} optimal, value {b})' for n, (b, W) in found.items()))
    sizes_all = sorted(found)
    groups = [sizes_all] + [[n for n in sizes_all if n % m == r] for m in (2, 3) for r in range(m)]
    tried = set()
    for g in groups:
        g = tuple(g)
        if len(g) < 2 or g in tried: continue
        tried.add(g)
        first = found[g[0]][1][0]
        defaults = sorted({v for n in g for w in found[n][1] for v in w.values()}, key=repr) if isinstance(first, SP.FrozenMap) else [None]
        def combos_for(dflt):
            reps = []
            for n in g:
                sp = [_special(w, dflt) for w in found[n][1]]
                if any(s is None for s in sp): return iter(())
                reps.append(sorted(sp, key=lambda s: (len(s[1]), s[1])))
            return itertools.product(*[r[:6] for r in reps])
        for combo in itertools.islice(itertools.chain(*[combos_for(d) for d in defaults]), 4000):
            if time.time() > deadline: return None
            if len({c[2] for c in combo}) != 1: continue
            tmpl = _fit(list(g), [c[1] for c in combo])
            if tmpl is None: continue
            kind, default = combo[0][0], combo[0][2]
            name = f'{spec.name}:witness[{p}]'
            log.append(f'Witness naming: named {name} := {_show(tmpl)}' + (f' (all other positions {default})' if kind == 'map' else '') +
                       f', fitted on sizes {list(g)}' + (f', {len(g) - 2} held-out' if len(g) > 2 else ''))
            # build at larger sizes of the same class, check validity, compute the score
            step = (g[1] - g[0]) if len(g) > 1 else 1
            seq = {i: found[n][0] for i, n in enumerate(g)}
            n = g[-1]; i = len(g) - 1
            build_until = time.time() + max(1.0, (deadline - time.time()) * 0.6)
            while time.time() < build_until and len(seq) < 14:
                n += step; i += 1
                part = _build(tmpl, n)
                if part is None: break
                Q = dict(P, **{p: n})
                try:
                    S = spec.space(Q)
                    if kind == 'map':
                        dom = S.domain if hasattr(S, 'domain') else None
                        d = {k: default for k in dom}; d.update(dict(part)); x = SP.FrozenMap(d.items())
                    else: x = frozenset(part)
                    if not spec.holds(x, Q): log.append(f'  the template is not a valid object at size {n}'); break
                    seq[i] = spec.val(x, Q)
                except Exception as e:
                    log.append(f'  building the template at size {n} failed: {e!r}'[:200]); break
            log.append(f'  template scores by size: ' + ', '.join(f'{g[0] + step * k}: {v}' for k, v in sorted(seq.items())))
            target = P[p]
            if (target - g[0]) % step: log.append('  the stated size is not in this class'); continue
            k_t = (target - g[0]) // step
            d = describe(seq, max(deadline, time.time() + 5))
            if not d: log.append('  no relation describes the template scores'); continue
            text, pred = d[0], d[1]
            v = pred(k_t)
            if isinstance(v, F) and v.denominator == 1: v = int(v)
            bound = 'upper' if spec.kind == 'min' else 'lower'
            log.append(f'  template scores satisfy {text}; at {p} = {target}: {v} (an {bound} bound, equal to the optimum at sizes {list(g)})')
            return ('pattern', v, f'named witness template {_show(tmpl)}, scaled to {p} = {target}; '
                                  f'its value is an {bound} bound that matched the exhaustive optimum at sizes {list(g)}'), \
                   dict(name=name, kind='witness template', definition=_show(tmpl), default=str(default), sizes=list(g),
                        type=f'Func(size, Set(positions))')
    log.append('Witness naming: no template with coordinates affine in the size fits the witnesses (recorded as a naming certificate)')
    return None
