"""N182 lemma value under explicit cost models.

Schemas are universal linear statements about f: Q -> Q, given as functions (x[, y]) -> list of (coef, point);
an instance is the ground equation sum coef * f(point) = 0.  Search = goal-directed closure scheme of N181
(level d instantiates every schema over P_{d-1}); search cost of a query = number of instances generated
up to and including the first level at which the query relation is in the span (cap -> unresolved).
"""
from fractions import Fraction as Fr
import itertools

CAUCHY = ('Cauchy f(x+y)=f(x)+f(y)', 2, lambda a, b: [(1, a + b), (-1, a), (-1, b)])
def L_mul(k): return ('L%s: f(%sx)=%sf(x)' % (k, k, k), 1, lambda a, k=Fr(k): [(1, k * a), (-k, a)])

class Span:
    """incremental exact row space over Fractions, keyed by points; pivot = smallest key in a fixed order"""
    def __init__(self, protected):
        self.rows = {}; self.protected = set(protected)
    def key(self, p):  # eliminate non-protected points first
        return (p in self.protected, abs(p), p)
    def add(self, row):
        r = {p: c for p, c in row.items() if c}
        while r:
            piv = min(r, key=self.key)
            if piv in self.rows:
                b = self.rows[piv]; c = r[piv] / b[piv]
                for p, v in b.items():
                    nv = r.get(p, 0) - c * v
                    if nv: r[p] = nv
                    else: r.pop(p, None)
            else:
                self.rows[piv] = r; return True
        return False
    def contains(self, row):
        r = {p: c for p, c in row.items() if c}
        while r:
            piv = min(r, key=self.key)
            if piv not in self.rows: return False
            b = self.rows[piv]; c = r[piv] / b[piv]
            for p, v in b.items():
                nv = r.get(p, 0) - c * v
                if nv: r[p] = nv
                else: r.pop(p, None)
        return True

def to_row(terms):
    row = {}
    for c, p in terms: row[Fr(p)] = row.get(Fr(p), 0) + Fr(c)
    return row

def search_cost(schemas, query_row, seeds, max_level=6, cap=60000, ground=()):
    """returns (cost, level) or (None, None) if unresolved within caps; ground = proven ground lemmas (free rows)"""
    P = set(Fr(s) for s in seeds); S = Span(query_row.keys()); cost = 0
    for g in ground: S.add(g)
    if S.contains(query_row): return 0, 0
    for level in range(1, max_level + 1):
        Pl = sorted(P); new = set()
        for name, nv, fn in schemas:
            for tup in itertools.product(Pl, repeat=nv):
                terms = fn(*tup); cost += 1
                S.add(to_row(terms)); new |= {Fr(p) for _, p in terms}
                if cost > cap: return None, None
        if S.contains(query_row): return cost, level
        P |= new
    return None, None

def query(q):
    """the ground query f(q) = q f(1)"""
    return {Fr(q): Fr(1), Fr(1): -Fr(q)} if Fr(q) != 1 else None

def lemma_cost(k, base=(CAUCHY,)):
    """cost of proving L_k: forall x f(kx)=kf(x) from the base schemas.  Cauchy is invariant under x -> cx, so a
    ground derivation of f(k)=k f(1) over points p_i is, point by point, a derivation over terms p_i * x."""
    return search_cost(list(base), query(k), [1, k])

def value(lemmas, queries, base=(CAUCHY,)):
    """total cost without lemmas minus (lemma proof costs + query costs with lemmas as extra schemas)"""
    base_costs = [search_cost(list(base), query(q), [1, q]) for q in queries]
    lem_costs = [lemma_cost(k, base) for k in lemmas]
    schemas = list(base) + [L_mul(k) for k in lemmas]
    with_costs = [search_cost(schemas, query(q), [1, q]) for q in queries]
    if any(c[0] is None for c in base_costs + lem_costs + with_costs): return None, base_costs, lem_costs, with_costs
    tot0 = sum(c[0] for c in base_costs); tot1 = sum(c[0] for c in lem_costs) + sum(c[0] for c in with_costs)
    return tot0 - tot1, base_costs, lem_costs, with_costs
