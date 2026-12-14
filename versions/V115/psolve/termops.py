"""V115 · operations on the problem's own term (symbol-level reasoning), credited to Daniel: the necessary information
is in the symbols of the statement (the V15 note: a|b, b|c -> a|c), and where there is no data, the statement's parts
are themselves objects that elementary operations act on.

Used for an inner `exists S in subsets(D, k): body`, where D is an unbounded range of integers. Nothing here knows any
particular problem, or any fact about divisibility beyond the declared divisibility bound (HARDCODED H2), which is
reached through the existing Bounder.

The steps, each an elementary operation on the term:
1. **Read the body as parts.** Conjuncts of the form member(t, S) (with t not involving S) name *known members*.
   Chains forall v1 in S ... forall vm in S: phi are *universal blocks*. Everything else is kept as a residual condition.
2. **Specialise (substitute and identify).** Every map from a block's variables to the symbols {known members, fresh
   element e1, fresh element e2} is applied to phi by substitution. Setting two variables equal is the map that
   sends both to the same fresh symbol. Each image is a *necessary* condition: a valid S satisfies it for every
   choice of its elements. Images with one fresh symbol are unary (on every element), with two binary (on every
   pair), with none ground (on the known members).
3. **Bound.** For each unary condition psi(e), the existing Bounder reads an upper limit for e off psi (interval
   reasoning or the declared divisibility bound). The smallest limit L makes the search finite: every element of
   a valid S lies in D' = {e in [lo, L] : every unary psi(e)}. This is exact (no sampling).
4. **Decide.** |D'| < k gives "no" at once (counting). Otherwise CP-SAT over D' with: size k, known members
   forced in, every pair that breaks a binary condition excluded, and (counterexample-guided) a cut for every tuple
   of a candidate S that breaks a universal block, or a cut against the exact set when only a residual condition
   fails. Every constraint is necessary, so "infeasible" is a proof of "no". A candidate is accepted only after
   the whole original body is evaluated on it, so "yes" comes with a checked witness.
If any step does not apply, the reduction steps aside and the old search runs unchanged.
"""
import itertools, time
import numpy as np
from . import terms as TM
from . import spaces as SP

DERIVED = []             # what the reduction derived (exact), reported with the answer
_SEEN = set()
DEADLINE = [None]        # optional wall-clock limit for one decision

def _note(s):
    if s not in _SEEN and len(DERIVED) < 40:
        _SEEN.add(s); DERIVED.append(s)

def _conj(t):
    return _conj(t.args[0]) + _conj(t.args[1]) if t.op == 'and' else [t]

def _is_var(t, name): return t.op == 'var' and t.args[0] == name

def _block(t, S):
    """forall v1 in S ... forall vm in S: phi  ->  ([v1..vm], phi), or None."""
    vs = []
    while t.op == 'forall' and _is_var(t.args[1], S):
        vs.append(t.args[0].args[0]); t = t.args[2]
    if not vs or S in TM.free_vars(t): return None
    return vs, t

# ---------------------------------------------------------------- vectorised evaluation of a condition on a range
_VOPS = {'add': np.add, 'sub': np.subtract, 'mul': np.multiply, 'mod': np.mod, 'floordiv': np.floor_divide,
         'eq': np.equal, 'ne': np.not_equal, 'lt': np.less, 'le': np.less_equal}

class _Unsupported(Exception): pass

def _vec(t, env, x, arr, dtype, track):
    o, a = t.op, t.args
    if o == 'const':
        v = a[0]
        if isinstance(v, bool) or not isinstance(v, int): raise _Unsupported(o)
        r = np.full(arr.shape, v, dtype=dtype)
    elif o in ('var', 'param'):
        if a[0] == x: r = arr.astype(dtype)
        else:
            v = env[a[0]]
            if isinstance(v, bool) or not isinstance(v, int): raise _Unsupported('non-integer value')
            r = np.full(arr.shape, v, dtype=dtype)
    elif o in _VOPS:
        l = _vec(a[0], env, x, arr, dtype, track); rr = _vec(a[1], env, x, arr, dtype, track)
        if o in ('mod', 'floordiv') and np.any(rr == 0): raise _Unsupported('division by zero')
        r = _VOPS[o](l, rr)
    elif o == 'pow':
        if a[1].op != 'const' or not isinstance(a[1].args[0], int) or a[1].args[0] < 0: raise _Unsupported(o)
        r = _vec(a[0], env, x, arr, dtype, track) ** a[1].args[0]
    elif o in ('and', 'or'):
        l = _vec(a[0], env, x, arr, dtype, track).astype(bool); rr = _vec(a[1], env, x, arr, dtype, track).astype(bool)
        r = (l & rr) if o == 'and' else (l | rr)
    elif o == 'not': r = ~_vec(a[0], env, x, arr, dtype, track).astype(bool)
    elif o == 'neg': r = -_vec(a[0], env, x, arr, dtype, track)
    elif o == 'abs': r = np.abs(_vec(a[0], env, x, arr, dtype, track))
    elif o == 'named': return _vec(a[1], env, x, arr, dtype, track)
    else: raise _Unsupported(o)
    if track is not None and r.dtype != bool and r.size: track[0] = max(track[0], float(np.max(np.abs(r))))
    return r

def filter_range(conds, env, x, lo, hi):
    """The values of x in [lo, hi] satisfying every condition. Vectorised when exact in 64-bit integers (checked by
    a float pass that measures every intermediate value), otherwise evaluated one value at a time."""
    arr = np.arange(lo, hi + 1, dtype=np.int64); keep = np.ones(arr.shape, dtype=bool)
    try:
        for c in conds:
            idx = np.nonzero(keep)[0]
            if not idx.size: break
            sub = arr[idx]; track = [0.0]
            _vec(c, env, x, sub.astype(np.float64), np.float64, track)
            if track[0] >= 2.0 ** 52: raise _Unsupported('values too large for exact 64-bit evaluation')
            keep[idx] = _vec(c, env, x, sub, np.int64, None).astype(bool)
        return [int(v) for v in arr[keep]]
    except _Unsupported:
        fs = [TM.fast(c) for c in conds]; out = []; e = dict(env)
        for v in range(lo, hi + 1):
            e[x] = v
            if all(f(e) for f in fs): out.append(v)
            if DEADLINE[0] and v % 4096 == 0 and time.time() > DEADLINE[0]: raise TimeoutError
        return out

# ---------------------------------------------------------------- the reduction
class SetReduction:
    """Built once from the term; decide(env) answers `exists S` exactly, or returns None when it does not apply."""
    def __init__(self, Svar, Dterm, body):
        self.S, self.Dterm, self.body = Svar, Dterm, body
        self.ok = False
        if Dterm.op != 'dom_subsets': return
        known, blocks, resid = [], [], []
        for c in _conj(body):
            if c.op == 'member' and _is_var(c.args[1], Svar) and Svar not in TM.free_vars(c.args[0]): known.append(c.args[0]); continue
            b = _block(c, Svar)
            if b is not None: blocks.append(b); continue
            resid.append(c)
        if not blocks: return
        self.known, self.blocks, self.resid = known, blocks, resid
        self.unary, self.binary, self.ground = [], [], []
        E = ['_e1', '_e2']
        for vs, phi in blocks:
            syms = [('k', i) for i in range(len(known))] + [('e', 0), ('e', 1)]
            for img in itertools.product(syms, repeat=len(vs)):
                fresh = [s[1] for s in img if s[0] == 'e']
                if 1 in fresh and (0 not in fresh or fresh.index(0) > fresh.index(1)): continue   # canonical naming
                t = phi
                for v, s in zip(vs, img):
                    t = TM.substitute(t, v, known[s[1]] if s[0] == 'k' else TM.var(E[s[1]]))
                n = len(set(fresh))
                desc = ', '.join(f'{v}={TM.show(known[s[1]]) if s[0] == "k" else ("x", "y")[s[1]]}' for v, s in zip(vs, img))
                (self.ground, self.unary, self.binary)[n].append((t, desc))
        self.body_f = TM.fast(body)
        self.block_fs = [(vs, TM.fast(phi)) for vs, phi in blocks]
        self.ok = bool(self.unary)

    def decide(self, env):
        from .unbsearch import Bounder
        D = TM.evaluate(self.Dterm, env)
        if not isinstance(D, SP.IntSubsets) or D.ints.lo is None: return None
        lo, k = D.ints.lo, D.k
        # ground conditions on the known members
        for t, desc in self.ground:
            if not TM.evaluate(t, env): _note(f'the condition with {desc} fails on the known members, so no set exists'); return False
        # bound from a unary condition
        L = None; used = None
        for t, desc in self.unary:
            b = Bounder('_e1', None, t).limit(env, lo)
            if b is not None and (L is None or b < L): L, used = b, desc
        if L is None: return None
        _note(f'Substituting {used} in the universal condition gives a condition on every element alone; a limit read '
              f'off it (Bounder) makes the inner search finite')
        Dp = filter_range([t for t, _ in self.unary], env, '_e1', lo, L)
        kv = [TM.evaluate(t, env) for t in self.known]
        if any(v not in set(Dp) for v in kv): return False
        if len(Dp) < k: return False
        _note('Specialising the universal condition (setting its variables equal, or to known members) gives conditions '
              'on single elements and on pairs; every element lies in the finite set they allow, pairs that break them '
              'are excluded, and the solver works on that set')
        return self._solve(env, Dp, k, kv)

    def _solve(self, env, Dp, k, kv):
        from ortools.sat.python import cp_model
        idx = {v: i for i, v in enumerate(Dp)}
        bfs = [TM.fast(t) for t, _ in self.binary]
        e = dict(env); conflicts = []
        if bfs:
            for i, u in enumerate(Dp):
                e['_e1'] = u
                for j in range(i + 1, len(Dp)):
                    v = Dp[j]; bad = False
                    for f in bfs:
                        e['_e2'] = v
                        if not f(e): bad = True; break
                        e['_e1'], e['_e2'] = v, u
                        ok = f(e); e['_e1'] = u
                        if not ok: bad = True; break
                    if bad: conflicts.append((i, j))
        cuts = []
        for rnd in range(400):
            if DEADLINE[0] and time.time() > DEADLINE[0]: raise TimeoutError
            m = cp_model.CpModel(); x = [m.NewBoolVar('') for _ in Dp]
            m.Add(sum(x) == k)
            for v in kv: m.Add(x[idx[v]] == 1)
            for i, j in conflicts: m.AddBoolOr([x[i].Not(), x[j].Not()])
            for c in cuts: m.AddBoolOr([x[i].Not() for i in c])
            s = cp_model.CpSolver(); s.parameters.num_workers = 2
            s.parameters.max_time_in_seconds = 60.0 if not DEADLINE[0] else max(0.5, DEADLINE[0] - time.time())
            st = s.Solve(m)
            if st == cp_model.INFEASIBLE: return False
            if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return None
            Sx = frozenset(Dp[i] for i in range(len(Dp)) if s.Value(x[i]))
            ee = dict(env); ee[self.S] = Sx
            if self.body_f(ee):
                _note(f'a set found by the solver satisfies the whole original condition (checked directly)')
                return True
            new = []
            for vs, f in self.block_fs:
                for tup in itertools.product(sorted(Sx), repeat=len(vs)):
                    e2 = dict(env, **dict(zip(vs, tup)))
                    if not f(e2): new.append(sorted({idx[v] for v in tup}))
                    if len(new) >= 200: break
            cuts.extend(new if new else [[idx[v] for v in Sx]])
        return None

_CACHE = {}

def reduction_for(name, Dterm, body):
    key = (name, id(Dterm), id(body))
    if key not in _CACHE:
        try: _CACHE[key] = SetReduction(name, Dterm, body)
        except Exception: _CACHE[key] = None
    r = _CACHE[key]
    return r if r is not None and r.ok else None
