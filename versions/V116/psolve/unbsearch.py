"""V108 · fair search of nested unbounded quantifiers (dovetailing), and ways for a search branch to close.

An inner `exists x in D: cond` (or `forall`) whose domain D is unbounded used to be searched x = lo, lo+1, ... until
an answer appeared, so one hopeless case froze everything outside it. Now:

1. **Closing a branch for certain.** Before searching, the condition is read for an upper limit on x, given the
   values of the outer variables:
   - interval reasoning over comparisons (V106), now also reading the outer variables' values;
   - divisibility: if `X % M == 0` is a conjunct, then X = 0 or |M| <= |X|. With X and M polynomials in x (the outer
     values substituted), a root bound (Fujiwara) on X and on M^2 - X^2 limits x. This is exact.
   With a limit, the branch is searched to the end and closed: "no x exists" is then certain.
2. **A stop rule checked on samples.** For a conjunct T(x) == C, where T does not decrease on every value seen so far
   (at least 64), the search stops once T(x) > C. The answer then rests on that observation, and it is labelled so.
3. **Fair interleaving.** Otherwise the branch is searched with a budget. When the budget runs out it raises
   NeedMore, the outer search moves on to other cases, and it comes back later with a larger budget (evaluate.py).
"""
import math
from . import terms as TM

BUDGET = [None]          # None: unlimited (the old behaviour); an int: inner steps allowed per inner search
ASSUMED = set()          # stop rules used that rest on sample-checked observations

class NeedMore(Exception):
    pass

def _conj(t):
    return _conj(t.args[0]) + _conj(t.args[1]) if t.op == 'and' else [t]

def _ceil_root(q, n):
    """Smallest nonnegative integer r with r**n >= exact rational q."""
    if q <= 0: return 0
    lo, hi = 0, 1
    while hi ** n < q: hi *= 2
    while hi - lo > 1:
        mid = (hi + lo) // 2
        if mid ** n >= q: hi = mid
        else: lo = mid
    return hi


def _fujiwara(coeffs):
    """Conservative integer Fujiwara bound, with no floating arithmetic.

    Zero polynomials have no root bound; callers must distinguish them.
    """
    from fractions import Fraction
    coeffs = list(coeffs)
    while coeffs and coeffs[-1] == 0: coeffs.pop()
    if not coeffs: return None
    n = len(coeffs) - 1
    if n == 0: return 0
    an = abs(Fraction(coeffs[-1]))
    return 2 * max(_ceil_root(abs(Fraction(coeffs[n-i])) / an / (2 if i == n else 1), i)
                   for i in range(1, n+1))


def _polynomial(t, x, env):
    """Read a supported exact polynomial from syntax; do not execute opaque code.

    Only exact rational constants and nonnegative integral powers are legal.
    """
    from fractions import Fraction
    from .unbounded import Poly
    o, a = t.op, t.args
    if o in ('const', 'param', 'var'):
        if o == 'var' and a[0] == x: return Poly.var(0, 1)
        v = a[0] if o == 'const' else env[a[0]]
        if type(v) not in (int, Fraction): raise ValueError('not an exact numeric constant')
        return Poly.const(v, 1)
    if o == 'named': return _polynomial(a[1], x, env)
    if o == 'neg': return -_polynomial(a[0], x, env)
    if o in ('add', 'sub', 'mul'):
        l, r = (_polynomial(z, x, env) for z in a)
        return {'add': lambda: l+r, 'sub': lambda: l-r, 'mul': lambda: l*r}[o]()
    if o == 'pow':
        p, k = (_polynomial(z, x, env) for z in a)
        if k.degree() != 0: raise ValueError('variable exponent')
        k = k.c.get((0,), Fraction(0))
        if k.denominator != 1 or k < 0: raise ValueError('not a nonnegative integer exponent')
        # Resource guard, not a claim that larger powers are impossible.
        if k > 64: raise ValueError('polynomial power cap')
        return p ** int(k)
    raise ValueError('unsupported polynomial term')


def _co(p): return [p.c.get((i,), 0) for i in range(p.degree()+1)]


class Bounder:
    def __init__(self, x, lo_term, cond):
        self.x = x; self.cond = cond
        self.cs = _conj(cond)
        self.fv = sorted((TM.free_vars(cond) - {x}))
        self.divs = []; self.mono = None; self.red = None
        for c in self.cs:
            if c.op == 'eq':
                l, r = c.args
                if l.op == 'mod' and r.op == 'const' and r.args[0] == 0: self.divs.append(tuple(l.args))
                elif r.op == 'mod' and l.op == 'const' and l.args[0] == 0: self.divs.append(tuple(r.args))
                elif self.mono is None:
                    lf, rf = TM.free_vars(l), TM.free_vars(r)
                    if x in lf and x not in rf: self.mono = (TM.fast(l), TM.fast(r))
                    elif x in rf and x not in lf: self.mono = (TM.fast(r), TM.fast(l))

    def limit(self, env, lo):
        """A necessary upper limit for integer x, or None (no proof found)."""
        limits = []
        from fractions import Fraction
        for c in self.cs:
            if c.op not in ('eq', 'lt', 'le'): continue
            try:
                l, r = (_polynomial(a, self.x, env) for a in c.args)
                d = l-r
                if d.degree() != 1: continue
                a, b = d.c.get((1,), 0), d.c.get((0,), 0)
                if a > 0 or c.op == 'eq':
                    root = -Fraction(b) / Fraction(a)
                    limits.append(math.ceil(root)-1 if c.op == 'lt' else math.floor(root))
            except (ValueError, TypeError, ArithmeticError, KeyError): continue
        for Xt, Mt in self.divs:
            try:
                X, M = (_polynomial(t, self.x, env) for t in (Xt, Mt))
                # An identically zero dividend is divisible by every nonzero M.
                if not X.c: continue
                if X.degree() == 0 and M.degree() == 1:
                    # |M(x)| <= |X|; the zero case has already been excluded.
                    a, b = M.c.get((1,), 0), M.c.get((0,), 0)
                    q = abs(X.c.get((0,), 0))
                    limits.append(math.floor(max((q-b)/a, (-q-b)/a)))
                    continue
                G = M*M-X*X
                if G.degree() > 0 and _co(G)[-1] > 0:
                    limits.append(max(_fujiwara(_co(G)), _fujiwara(_co(X))))
            except (ValueError, TypeError, ArithmeticError, KeyError): continue
        return min(limits) if limits else None


_STATE = {}              # resumable inner searches: (bounder, outer values) -> (iterator, steps, prev, nondecr, seen)

def unbounded(q, D, pred, B, env):
    """Evaluate `exists` / `forall` over an unbounded domain D: closed by a limit, by the stop rule, or budgeted.
    A budgeted search that runs out is kept and resumed where it stopped when it is asked again."""
    red = getattr(B, 'red', None)
    if red is not None and q == 'exists':
        r = red.decide(env)
        if r is not None: return r
    lo = getattr(D, 'lo', None); ascending = getattr(D, 'hi', 0) is None and lo is not None
    if ascending and q == 'forall' and B.limit(env, lo) is not None:
        # A necessary finite upper bound for truth rules out truth everywhere
        # on an ascending infinite integer domain. Never treat it as a
        # sufficient domain for a universal quantifier.
        return False
    try: key = (id(B), tuple(sorted(env.items())))
    except TypeError: key = None
    st = _STATE.pop(key, None) if key is not None else None
    if st is None:
        hi = B.limit(env, lo) if ascending and q == 'exists' else None
        it = iter(D); prev = None; nondecr = True; seen = 0
    else:
        it, hi, prev, nondecr, seen = st
    budget = BUDGET[0]; n = 0
    c = None
    if q == 'exists' and B.mono is not None and ascending:
        try: c = B.mono[1](env)
        except Exception: c = None
    menv = dict(env)
    for x in it:
        if hi is not None and x > hi: return q == 'forall'
        r = pred(x)
        if q == 'exists' and r: return True
        if q == 'forall' and not r: return False
        if c is not None:
            try:
                menv[B.x] = x; t = B.mono[0](menv)
                if prev is not None and t < prev: nondecr = False
                prev = t; seen += 1
                if nondecr and seen >= 64 and t > c:
                    ASSUMED.add('stop rule: a term equal to a target did not decrease on every value seen, so the search '
                                'stopped once it passed the target')
                    return False
            except Exception:
                pass
        n += 1
        if budget is not None and n >= budget:
            if key is not None and len(_STATE) < 200000: _STATE[key] = (it, hi, prev, nondecr, seen)
            raise NeedMore()
    return q == 'forall'

def has_unbounded_inner(t):
    """Does the condition contain exists/forall over an unbounded domain?"""
    for u in TM.walk(t):
        if u.op in ('exists', 'forall') and not TM._finite_static(u.args[1]): return True
    return False
