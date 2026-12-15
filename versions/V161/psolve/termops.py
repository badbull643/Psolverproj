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
from . import reasoning as R
from . import obligations as O
from . import synthesis as Y

DERIVED = []             # what the reduction derived, reported with the answer
DERIVATIONS = []         # replayable conditional symbolic facts used in reduction
OBLIGATIONS = []         # V117 search results (bounded diagnostic log)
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
    if not vs or len(set(vs)) != len(vs) or S in vs or S in TM.free_vars(t): return None
    if set(vs) & {u.args[0] for u in TM.walk(t) if u.op == 'param'}: return None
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
        if o == 'var' and a[0] == x: r = arr.astype(dtype)
        else:
            v = env[a[0]]
            if isinstance(v, bool) or not isinstance(v, int): raise _Unsupported('non-integer value')
            r = np.full(arr.shape, v, dtype=dtype)
    elif o in _VOPS:
        l = _vec(a[0], env, x, arr, dtype, track); rr = _vec(a[1], env, x, arr, dtype, track)
        if o in ('mod', 'floordiv') and np.any(rr == 0): raise _Unsupported('division by zero')
        if o in ('add', 'sub', 'mul', 'mod', 'floordiv'):
            l, rr = l.astype(dtype, copy=False), rr.astype(dtype, copy=False)
        r = _VOPS[o](l, rr)
    elif o == 'pow':
        if a[1].op != 'const' or not isinstance(a[1].args[0], int) or a[1].args[0] < 0: raise _Unsupported(o)
        r = _vec(a[0], env, x, arr, dtype, track).astype(dtype, copy=False) ** a[1].args[0]
    elif o in ('and', 'or'):
        l = _vec(a[0], env, x, arr, dtype, track).astype(bool); rr = _vec(a[1], env, x, arr, dtype, track).astype(bool)
        r = (l & rr) if o == 'and' else (l | rr)
    elif o == 'not': r = ~_vec(a[0], env, x, arr, dtype, track).astype(bool)
    elif o == 'neg': r = -_vec(a[0], env, x, arr, dtype, track).astype(dtype, copy=False)
    elif o == 'abs': r = np.abs(_vec(a[0], env, x, arr, dtype, track))
    elif o == 'named': return _vec(a[1], env, x, arr, dtype, track)
    else: raise _Unsupported(o)
    if track is not None and r.dtype != bool and r.size: track[0] = max(track[0], float(np.max(np.abs(r))))
    return r

def _magnitude(t, env, x, magnitude):
    """Prove an integer magnitude envelope for every vector intermediate."""
    o, a = t.op, t.args
    cap = 2**62
    if o == 'const':
        if type(a[0]) is not int: raise _Unsupported(o)
        r = abs(a[0])
    elif o in ('var', 'param'):
        if o == 'var' and a[0] == x: r = magnitude
        else:
            v = env[a[0]]
            if type(v) is not int: raise _Unsupported(o)
            r = abs(v)
    elif o in _VOPS or o in ('and', 'or'):
        l, h = (_magnitude(v, env, x, magnitude) for v in a)
        if o in ('add', 'sub'): r = l+h
        elif o == 'mul': r = l*h
        elif o == 'mod': r = h
        elif o == 'floordiv': r = l
        else: r = 1
    elif o == 'pow':
        if a[1].op != 'const' or type(a[1].args[0]) is not int or a[1].args[0] < 0: raise _Unsupported(o)
        base, exponent = _magnitude(a[0], env, x, magnitude), a[1].args[0]
        # Avoid huge intermediate Python integers during the guard itself.
        if exponent > 62: raise _Unsupported('power magnitude')
        r = base ** exponent
    elif o in ('neg', 'abs', 'not'):
        r = _magnitude(a[0], env, x, magnitude)
        if o == 'not': r = 1
    elif o == 'named': return _magnitude(a[1], env, x, magnitude)
    else: raise _Unsupported(o)
    if r >= cap: raise _Unsupported('integer magnitude not proved safe')
    return r


def filter_range(conds, env, x, lo, hi):
    """Exact vector arithmetic only after a conservative integer envelope check.

    Iterate in chunks, so huge implied domains do not allocate huge arrays at
    once. Unsupported expressions retain the scalar behaviour.
    """
    if hi < lo: return []
    try:
        for c in conds: _magnitude(c, env, x, max(abs(lo), abs(hi)))
        if max(abs(lo), abs(hi)) >= 2**62: raise _Unsupported('range too large')
    except _Unsupported:
        return _scalar_range(conds, env, x, lo, hi)
    out = []
    for start in range(lo, hi+1, 65536):
        if DEADLINE[0] and time.time() > DEADLINE[0]: raise TimeoutError
        arr = np.arange(start, min(start+65536, hi+1), dtype=np.int64)
        try:
            for c in conds:
                if not arr.size: break
                arr = arr[_vec(c, env, x, arr, np.int64, None).astype(bool)]
            out.extend(int(v) for v in arr)
        except _Unsupported:
            out.extend(_scalar_range(conds, env, x, start, min(start+65535, hi)))
    return out


def _scalar_range(conds, env, x, lo, hi):
    fs = [TM.fast(c) for c in conds]; out = []; e = dict(env)
    for v in range(lo, hi+1):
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
        # Do not silently call a heuristic unbounded subsolver in a proof.
        if any(u.op in ('forall', 'exists') and not TM._finite_static(u.args[1]) for u in TM.walk(body)): return
        try: R.encode(body); R.encode(Dterm)
        except TypeError: return
        known, blocks, resid = [], [], []
        for c in _conj(body):
            if c.op == 'member' and _is_var(c.args[1], Svar) and Svar not in TM.free_vars(c.args[0]): known.append(c.args[0]); continue
            b = _block(c, Svar)
            if b is not None: blocks.append((c, *b)); continue
            resid.append(c)
        # The obligation does not require the old contiguous block shape.
        try:
            self.obligation = O.UpperBoundObligation.create(Svar,Dterm,body)
            self.proof_space = None  # V117 is constructed only if new synthesis is open
            self.procedure_session = Y.ProcedureSession(self.obligation)
        except (ValueError, TypeError, KeyError, AttributeError, IndexError):
            self.obligation = self.proof_space = self.procedure_session = None
        if not blocks and self.obligation is None: return
        self.known, self.blocks, self.resid = known, blocks, resid
        self.unary, self.binary, self.ground = [], [], []
        used_names = TM.names(body) | TM.names(Dterm) | {Svar}
        E = self.elements = [TM.fresh_name(used_names, '_e'), TM.fresh_name(used_names, '_e')]
        self.instances = []
        for source, vs, phi in blocks:
            syms = [('k', i) for i in range(len(known))] + [('e', 0), ('e', 1)]
            # The old unary/binary prefilter can be skipped on large grammars.
            # Any retained instances are necessary; a cap never proves no.
            for img in itertools.islice(itertools.product(syms, repeat=len(vs)),4096):
                if len(self.instances) >= 4096: break
                fresh = [s[1] for s in img if s[0] == 'e']
                if 1 in fresh and (0 not in fresh or fresh.index(0) > fresh.index(1)): continue   # canonical naming
                args = [known[s[1]] if s[0] == 'k' else TM.var(E[s[1]]) for s in img]
                proof = R.apply('instantiate', source, *args)
                if not proof.verify(): raise ValueError('universal instance failed structural replay')
                # Every eliminated quantifier ran over S; membership is known
                # or assumed for each fresh element of S, never for all integers.
                expected = [TM.member(arg, TM.var(Svar)) for arg in args]
                if not all(R.same(p, q) for p, q in zip(proof.premises[1:], expected)):
                    raise ValueError('instance membership premise not justified')
                self.instances.append(proof)
                t = proof.conclusion
                n = len(set(fresh))
                desc = ', '.join(f'{v}={TM.show(known[s[1]]) if s[0] == "k" else ("x", "y")[s[1]]}' for v, s in zip(vs, img))
                (self.ground, self.unary, self.binary)[n].append((t, desc))
        self.body_f = TM.fast(body)
        self.block_fs = [(vs, TM.fast(phi)) for _, vs, phi in blocks]
        self.ok = bool(self.unary) or self.obligation is not None

    def decide(self, env):
        from .unbsearch import Bounder
        D = TM.evaluate(self.Dterm, env)
        if not isinstance(D, SP.IntSubsets) or D.ints.lo is None: return None
        lo, k = D.ints.lo, D.k
        if k == 0:
            return bool(self.body_f(dict(env, **{self.S: frozenset()})))
        if type(lo) is not int or type(k) is not int or k < 0: return None
        # ground conditions on the known members
        for t, desc in self.ground:
            if not TM.evaluate(t, env): _note(f'the condition with {desc} fails on the known members, so no set exists'); return False
        # V118: the engine seeks a legal program in its own existential term.
        certificate = None
        if self.procedure_session is not None:
            certificate,data = self.procedure_session.solve(env,DEADLINE[0])
            if len(OBLIGATIONS)<40 and data not in OBLIGATIONS: OBLIGATIONS.append(data)
            if certificate is not None:
                if data.get('incremental') and data.get('information_actions'):
                    _note('V124: a carried proof-carrying information state supplied a symbolic consequence')
                if data.get('information_actions'):
                    _note('V123: shared certified information classes supplied a symbolic consequence')
                if data.get('shared_actions'):
                    _note('V122: shared certified equivalence classes supplied a representation proof')
                if data.get('rewrite_actions'):
                    _note('V121: a certified representation change simplified an established arithmetic condition')
                if data.get('lemma_actions'):
                    _note('V120: a learned mathematical lemma supplied a checked arithmetic consequence')
                if data.get('macro_actions'):
                    _note('V119: a learned composite operation was selected and expanded into checked primitive steps')
                else: _note('V118: the ordinary existential evaluator constructed or replayed a legal symbolic program')
        # V117 forward closure is a labelled fallback, not the V118 candidate generator.
        if certificate is None and self.obligation is not None:
            if self.proof_space is None:
                self.proof_space=O.ProofSpace(self.obligation,deadline=time.time()+0.25)
            result=self.proof_space.solve(env,DEADLINE[0])
            certificate=result.certificate
            if len(OBLIGATIONS)<40:
                data=result.to_data(); data['route']='V117_fallback'
                if data not in OBLIGATIONS: OBLIGATIONS.append(data)
            if certificate is not None: _note('V117 fallback: forward proof-space search discharged the obligation')
        L=certificate.limit if certificate is not None else None
        if certificate is not None and not certificate.verify(self.obligation,env):
            raise ValueError('bound certificate failed replay')
        # Keep the old instance records and the old route as a labelled fallback.
        legacy_L = None; used = None; chosen = None
        for t, desc in self.unary:
            b = Bounder(self.elements[0], None, t).limit(env, lo)
            if b is not None and (legacy_L is None or b < legacy_L): legacy_L, used, chosen = b, desc, t
        if L is None:
            if legacy_L is None: return None
            L = legacy_L
            _note(f'V116 fallback: substituting {used} gives a unary condition and a finite limit')
        if legacy_L is not None and len(DERIVATIONS) < 40:
            proof = next(p for p in self.instances if p.conclusion is chosen)
            data = proof.to_data()
            if data not in DERIVATIONS: DERIVATIONS.append(data)
        # The proof search supplies the bound; legacy filters are optional
        # necessary conditions. No legacy pattern is required for exact fallback.
        # Refuse an impractically large enumeration rather than interpret a
        # resource cap as impossibility. The old unbounded search can continue.
        if L-lo+1 > 1_000_000: return None
        try:
            if certificate is None:
                Dp = filter_range([t for t, _ in self.unary], env, self.elements[0], lo, L)
            else:
                # Use the proved predicate, expressed with the legacy filter's
                # element name. It remains a necessary condition on any member.
                proven = TM.substitute(certificate.program.run(),self.obligation.element,TM.var(self.elements[0]))
                Dp = filter_range([proven]+[t for t,_ in self.unary],env,self.elements[0],lo,L)
            kv = [TM.evaluate(t, env) for t in self.known]
            if certificate is not None:
                # The set has positive size: the arbitrary member assumption
                # may be discharged for a derived membership independent of it.
                for fact in O.replay(self.obligation,certificate.program.steps):
                    if (fact.op == 'member' and _is_var(fact.args[1],self.S)
                        and not (TM.free_vars(fact.args[0]) & {self.S,self.obligation.element})):
                        v = TM.evaluate(fact.args[0],env)
                        if type(v) is int and v not in kv: kv.append(v)
        except (ArithmeticError, TypeError, KeyError, ValueError):
            return None
        if any(v not in set(Dp) for v in kv): return False
        if len(Dp) < k: return False
        if self.unary or self.binary:
            _note('Universal instances supply necessary unary/pair restrictions on the finite domain')
        else:
            _note('A finite member domain was proved without the contiguous universal-block pattern')
        return self._solve(env, Dp, k, kv)

    def _solve(self, env, Dp, k, kv):
        try:
            from ortools.sat.python import cp_model
        except ImportError:
            return self._finite_fallback(env, Dp, k, kv)
        idx = {v: i for i, v in enumerate(Dp)}
        bfs = [TM.fast(t) for t, _ in self.binary]
        e = dict(env); conflicts = []
        if bfs:
            for i, u in enumerate(Dp):
                e[self.elements[0]] = u
                for j in range(i + 1, len(Dp)):
                    v = Dp[j]; bad = False
                    for f in bfs:
                        e[self.elements[1]] = v
                        if not f(e): bad = True; break
                        e[self.elements[0]], e[self.elements[1]] = v, u
                        ok = f(e); e[self.elements[0]] = u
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

    def _finite_fallback(self, env, Dp, k, kv):
        """Small exact dependency-free fallback, not a negative proof on a cap."""
        import math
        known = frozenset(kv)
        if len(known) > k: return False
        remaining = [v for v in Dp if v not in known]
        if k-len(known) > len(remaining): return False
        if math.comb(len(remaining), k-len(known)) > 100000: return None
        for others in itertools.combinations(remaining, k-len(known)):
            if DEADLINE[0] and time.time() > DEADLINE[0]: raise TimeoutError
            candidate = known | frozenset(others)
            if self.body_f(dict(env, **{self.S: candidate})):
                _note('a set found by finite enumeration satisfies the whole original condition (checked directly)')
                return True
        return False

_CACHE = {}

def reduction_for(name, Dterm, body):
    key = (name, id(Dterm), id(body))
    if key not in _CACHE:
        try: _CACHE[key] = SetReduction(name, Dterm, body)
        except Exception: _CACHE[key] = None
    r = _CACHE[key]
    return r if r is not None and r.ok else None
