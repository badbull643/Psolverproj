"""V105b · verbs on terms (sets, conditions, whole problems), and compare-as-anti-unification.

Each verb takes terms and returns a term together with its return obligation (how the result relates back).
These are the operations naming is built from, and level-2 abstraction uses `compare` on named objects.

  restrict(t, x, value)        fix a variable:           t[x := value]                  obligation: holds for this x only
  transform(t, S, image)       replace a variable by an image (e.g. S by {e})            obligation: the map S -> image
  collect(e, D, cond)          the set {e in D | cond}                                   obligation: membership
  lift(t, S, D)                a quantifier over S re-ranged over D                      obligation: S is a subset of D
  combine(op, a, b)            pair, sum, product, conjunction ...                       obligation: projections
  compare(a, b)                anti-unification: the shared template and the places where a and b differ
  name(t, label, evidence)     a defined symbol                                          obligation: the definition
"""
from . import terms as TM

class Result:
    def __init__(self, term, verb, obligation):
        self.term, self.verb, self.obligation = term, verb, obligation
    def __repr__(self): return f'{self.verb}: {TM.show(self.term)}  [{self.obligation}]'

def restrict(t, x, value):
    return Result(TM.substitute(t, x, TM.wrap(value)), 'restrict', f'holds for {x} = {TM.show(TM.wrap(value))} only')

def transform(t, S, image):
    return Result(TM.substitute(t, S, image), 'transform', f'{S} replaced by {TM.show(image)}')

def collect(e, D, cond):
    return Result(TM.setof(e, D, cond), 'collect', f'membership: an element is in the set exactly when the condition holds')

def lift(t, S, D):
    """Re-range every quantifier over the variable S so that it ranges over D (S a subset of D)."""
    def go(u):
        if u.op in TM.BINDERS and u.args[1].op == 'var' and u.args[1].args[0] == S:
            return TM.Node(u.op, u.args[0], D, *[go(x) if isinstance(x, TM.Node) else x for x in u.args[2:]])
        if u.op in ('const',): return u
        return TM.Node(u.op, *[go(x) if isinstance(x, TM.Node) else x for x in u.args])
    return Result(go(t), 'lift', f'quantifiers over {S} now range over the whole ground set')

def combine(op, a, b):
    return Result(TM.Node(op, TM.wrap(a), TM.wrap(b)), 'combine', f'{op} of the two parts')

def name(t, label, evidence):
    return Result(t, 'name', f'{label} := {TM.show(t)} ({evidence})')

# ---------------------------------------------------------------- compare: anti-unification
class Hole:
    def __init__(self, k, a, b): self.k, self.a, self.b = k, a, b
    def __repr__(self): return f'?{self.k}'

def _rename_bound(t, mapping, counter=None):
    """Bound-variable names are irrelevant to structure: rename them canonically (in order of appearance)."""
    counter = counter if counter is not None else [0]
    if t.op == 'var': return TM.Node('var', mapping.get(t.args[0], t.args[0]))
    if t.op in TM.BINDERS:
        v = t.args[0].args[0]; nv = f'_b{counter[0]}'; counter[0] += 1; m = dict(mapping); m[v] = nv
        return TM.Node(t.op, TM.Node('var', nv), _rename_bound(t.args[1], mapping, counter),
                       *[_rename_bound(x, m, counter) if isinstance(x, TM.Node) else x for x in t.args[2:]])
    if t.op == 'const': return t
    return TM.Node(t.op, *[_rename_bound(x, mapping, counter) if isinstance(x, TM.Node) else x for x in t.args])

def compare(a, b, free_a=(), free_b=()):
    """Anti-unify two terms: the most specific template T with holes such that T[holes := parts of a] = a and
    T[holes := parts of b] = b. Free variables listed in free_a / free_b (e.g. each problem's index variable) are
    treated as the same position. Returns (template, holes, shared_fraction)."""
    ra = _rename_bound(a, {v: f'_f{i}' for i, v in enumerate(free_a)})
    rb = _rename_bound(b, {v: f'_f{i}' for i, v in enumerate(free_b)})
    holes = []; same = [0, 0]
    def go(x, y):
        same[1] += 1
        if isinstance(x, TM.Node) and isinstance(y, TM.Node) and x.op == y.op and len(x.args) == len(y.args):
            if x.op == 'const':
                if _eqc(x.args[0], y.args[0]): same[0] += 1; return x
            elif x.op in ('var', 'param'):
                if x.args[0] == y.args[0]: same[0] += 1; return x
            else:
                same[0] += 1
                return TM.Node(x.op, *[go(p, q) if isinstance(p, TM.Node) else p for p, q in zip(x.args, y.args)])
        h = Hole(len(holes), x, y); holes.append(h)
        return TM.Node('hole', h)
    T = go(ra, rb)
    return T, holes, same[0] / max(1, same[1])

def _eqc(x, y):
    try: return x == y and type(x) == type(y)
    except Exception: return False

def show_template(T):
    def s(t):
        if t.op == 'hole': return repr(t.args[0])
        if t.op in ('var', 'param', 'const'): return TM.show(t)
        return TM.show(TM.Node(t.op, *[TM.Node('var', repr(x.args[0])) if isinstance(x, TM.Node) and x.op == 'hole' else x for x in t.args])) \
            if not any(isinstance(x, TM.Node) and x.op != 'hole' and _has_hole(x) for x in t.args) else \
            TM.show(TM.Node(t.op, *[TM.Node('var', s(x)) if isinstance(x, TM.Node) else x for x in t.args]))
    return s(T)

def _has_hole(t):
    return any(x.op == 'hole' for x in TM.walk(t)) if isinstance(t, TM.Node) else False

# ---------------------------------------------------------------- simplify (one-point rules): a verb that rewrites terms
def simplify(t):
    """member(x, {e}) -> x = e;   exists(q in {e}: P(q)) -> P(e);   forall(q in {e}: P(q)) -> P(e)."""
    if not isinstance(t, TM.Node) or t.op in ('const', 'var', 'param'): return t
    args = [simplify(x) if isinstance(x, TM.Node) else x for x in t.args]
    if t.op == 'member' and args[1].op == 'singleton':
        return TM.Node('eq', args[0], args[1].args[0])
    if t.op in ('exists', 'forall') and args[1].op == 'singleton':
        return simplify(TM.substitute(args[2], args[0].args[0], args[1].args[0]))
    return TM.Node(t.op, *args)

def family_term(index_var, ground_name, clause_data):
    """The family {e in ground : clause} as a term, with the ground set as a named variable."""
    clause = simplify(TM.from_data(clause_data))
    return TM.setof(TM.var('__e'), TM.var(ground_name), clause)
