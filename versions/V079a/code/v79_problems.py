"""
V79a problem encodings. Development cases (used to build the new moves, NOT for evaluation):
no-three-in-line, sets without geometric progressions, Costas arrays (from V78).
Evaluation cases are added after the user's choice, before freezing.
"""
import sys, os, math, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invariance_gap as ig
import v78_engine as V8

def det3(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

COLLINEAR = ig.PolynomialRule("three distinct collinear points", 3,
    lambda ps, M: (det3(*ps) == 0) if M is None else (det3(*ps) % M == 0),
    lambda rng: (lambda a, v, s, t: [a, (a[0] + s * v[0], a[1] + s * v[1]), (a[0] + t * v[0], a[1] + t * v[1])])(
        (rng.randint(-20, 20), rng.randint(-20, 20)), (rng.randint(-5, 5), rng.randint(1, 5)), *rng.sample([1, 2, 3, -1, -2, -3], 2)))

class GridMixin:
    dim = 2
    def index(self, p): return p[0] * self.n + p[1]
    def grid_maps(self):
        n = self.n; m = n - 1
        f = [lambda p: (m - p[0], p[1]), lambda p: (p[1], p[0]), lambda p: (m - p[1], p[0])]
        return [[self.index(g(p)) for p in self.points] for g in f]

class NoThree79(GridMixin, V8.NoThree):
    def __init__(self, n):
        super().__init__(n); self.side, self.lo = n, 0; self.rule = [COLLINEAR]
        self.spec = (ig.Box(n), [COLLINEAR])

class GeometricFree79(V8.GeometricFree):
    dim = 1
    def __init__(self, N):
        super().__init__(N); self.mrule = ig.MonomialRule([1, -2, 1])
        self.spec = (ig.Interval(1, N), [self.mrule])
    def index(self, p): return p[0] - 1

class Costas79(GridMixin, V8.Costas):
    def __init__(self, n):
        super().__init__(n)

DEV = {"no3": NoThree79, "gp": GeometricFree79, "costas": Costas79}

# ============================================================ evaluation problems (chosen by the user, 13 Dec)
def vsum(ps, cs): return tuple(sum(c * p[t] for c, p in zip(cs, ps)) for t in range(2))
def zero(v, M): return all((x == 0) if M is None else (x % M == 0) for x in v)

SIDON4 = ig.PolynomialRule("a + b = c + d (distinct)", 4, lambda ps, M: zero(vsum(ps, (1, 1, -1, -1)), M),
    lambda rng: (lambda a, b, c: [a, b, c, (a[0] + b[0] - c[0], a[1] + b[1] - c[1])])(
        *[(rng.randint(-30, 30), rng.randint(-30, 30)) for _ in range(3)]))
SIDON3 = ig.PolynomialRule("2a = b + c (distinct)", 3, lambda ps, M: zero(vsum(ps, (2, -1, -1)), M),
    lambda rng: (lambda a, v: [a, (a[0] + v[0], a[1] + v[1]), (a[0] - v[0], a[1] - v[1])])(
        (rng.randint(-30, 30), rng.randint(-30, 30)), (rng.randint(1, 9), rng.randint(-9, 9))))

class Sidon2D(GridMixin):
    kind, objective = "sidon2d", "max"
    def __init__(self, n):
        self.n = n; self.points = [(x, y) for x in range(n) for y in range(n)]; self.N = n * n
        self.side, self.lo = n, 0; self.rule = [SIDON3, SIDON4]; self.name = f"Sidon set in grid n={n}"
        k = 1
        while (k + 1) * k <= (2 * n - 1) ** 2 - 1: k += 1
        self.ceiling = k
        self.spec = (ig.Box(n), [ig.LinearPattern([1, 1, -1, -1])])
        self.reset()
    def reset(self): self.D, self.chosen = set(), []
    def can_add(self, i):
        p = self.points[i]; S = set()
        for j in self.chosen:
            q = self.points[j]; v = (p[0] - q[0], p[1] - q[1]); w = (-v[0], -v[1])
            if v in self.D or v in S or w in S: return False
            S.add(v); S.add(w)
        return i not in self.chosen
    def add(self, i):
        p = self.points[i]
        for j in self.chosen:
            q = self.points[j]; v = (p[0] - q[0], p[1] - q[1]); self.D.add(v); self.D.add((-v[0], -v[1]))
        self.chosen.append(i)
    def undo(self):
        i = self.chosen.pop(); p = self.points[i]
        for j in self.chosen:
            q = self.points[j]; v = (p[0] - q[0], p[1] - q[1]); self.D.discard(v); self.D.discard((-v[0], -v[1]))
    def valid(self, S):
        P = [self.points[i] for i in S]
        V = [(a[0] - b[0], a[1] - b[1]) for a, b in itertools.permutations(P, 2)]
        return len(set(P)) == len(P) and len(V) == len(set(V))

def corner_test(ps, M):
    for A, B, C in itertools.permutations(ps):
        bx, by = B[0] - A[0], B[1] - A[1]; cx, cy = C[0] - A[0], C[1] - A[1]
        if M is None:
            if by == 0 and cx == 0 and bx == cy and bx > 0: return True
        else:
            if by % M == 0 and cx % M == 0 and (bx - cy) % M == 0 and bx % M != 0: return True
    return False
CORNER = ig.PolynomialRule("corner (x,y),(x+d,y),(x,y+d), d>0", 3, corner_test,
    lambda rng: (lambda a, d: [a, (a[0] + d, a[1]), (a[0], a[1] + d)])((rng.randint(-30, 30), rng.randint(-30, 30)), rng.randint(1, 12)))

class CornerFree(GridMixin):
    kind, objective = "corner", "max"
    def __init__(self, n):
        self.n = n; self.points = [(x, y) for x in range(n) for y in range(n)]; self.N = n * n
        self.side, self.lo = n, 0; self.rule = [CORNER]; self.name = f"Corner-free set n={n}"; self.ceiling = n * n
        self.spec = (ig.Box(n), [CORNER])
        self.reset()
    def grid_maps(self):                       # only the transpose preserves corners with d > 0
        return [[self.index((p[1], p[0])) for p in self.points]]
    def reset(self): self.blocked = [0] * self.N; self.chosen = []; self.log = []
    def can_add(self, i): return self.blocked[i] == 0 and i not in self.chosen
    def thirds(self, p, q):
        out = []
        for (a, b) in ((p, q), (q, p)):
            if a[1] == b[1] and b[0] > a[0]: out.append((a[0], a[1] + b[0] - a[0]))          # a=A, b=B -> C
            if a[0] == b[0] and b[1] > a[1]: out.append((a[0] + b[1] - a[1], a[1]))          # a=A, b=C -> B
            if a[0] - b[0] > 0 and b[1] - a[1] == a[0] - b[0]: out.append((b[0], a[1]))      # a=B, b=C -> A
        return out
    def add(self, i):
        p = self.points[i]; touched = []
        for j in self.chosen:
            for t in self.thirds(p, self.points[j]):
                if 0 <= t[0] < self.n and 0 <= t[1] < self.n:
                    k = self.index(t); self.blocked[k] += 1; touched.append(k)
        self.chosen.append(i); self.log.append(touched)
    def undo(self):
        self.chosen.pop()
        for t in self.log.pop(): self.blocked[t] -= 1
    def valid(self, S):
        T = {self.points[i] for i in S}
        if len(T) < len(S): return False
        for (x, y) in T:
            for d in range(1, self.n):
                if (x + d, y) in T and (x, y + d) in T: return False
        return True

class MultSidon:
    kind, objective, dim = "msidon", "max", 1
    def __init__(self, N):
        self.Nmax = N; self.points = list(range(1, N + 1)); self.N = N; self.ceiling = N
        self.mrule = ig.MonomialRule([1, 1, -1, -1]); self.name = f"Multiplicative Sidon set N={N}"
        self.spec = (ig.Interval(1, N), [self.mrule]); self.reset()
    def index(self, p): return p[0] - 1
    def reset(self): self.prods, self.chosen = set(), []
    def can_add(self, i):
        x = self.points[i]
        if i in self.chosen: return False
        new = [x * self.points[j] for j in self.chosen] + [x * x]
        return len(set(new)) == len(new) and not any(v in self.prods for v in new)
    def add(self, i):
        x = self.points[i]
        for j in self.chosen: self.prods.add(x * self.points[j])
        self.prods.add(x * x); self.chosen.append(i)
    def undo(self):
        i = self.chosen.pop(); x = self.points[i]
        for j in self.chosen: self.prods.discard(x * self.points[j])
        self.prods.discard(x * x)
    def valid(self, S):
        V = [self.points[i] for i in S]
        P = [a * b for a, b in itertools.combinations_with_replacement(V, 2)]
        return len(set(V)) == len(V) and len(P) == len(set(P))

class Code4:
    """Binary codes of length n, minimum distance 4. kind 'cover' is the frozen engine's label for
    'sample symmetries from the hypercube group'; the objective is maximisation."""
    kind, objective = "cover", "max"
    def __init__(self, n):
        self.n = n; self.N = 2 ** n; self.points = list(range(self.N)); self.name = f"Binary code A({n},4)"
        self.ceiling = self.N
        self.spec = (ig.Group(2, n), [ig.CayleyRelation("Hamming distance < 4",
                                                         lambda a, b: 0 < sum(u != v for u, v in zip(a, b)) < 4)])
        self.reset()
    def reset(self): self.chosen = []; self.cs = set()
    def can_add(self, i): return i not in self.cs and all(bin(i ^ j).count("1") >= 4 for j in self.chosen)
    def add(self, i): self.chosen.append(i); self.cs.add(i)
    def undo(self): self.cs.discard(self.chosen.pop())
    def valid(self, S): return len(set(S)) == len(S) and all(bin(a ^ b).count("1") >= 4 for a, b in itertools.combinations(S, 2))

EVAL = {"sidon2d": Sidon2D, "corner": CornerFree, "msidon": MultSidon, "code4": Code4}
