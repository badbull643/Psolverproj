"""
Shape of a Problem - V78 frozen engine, problems and baselines (13 December 2026)

Problems (chosen by the user from the V78 shortlist): Costas arrays, no-three-in-line, sets without 3-term
geometric progressions, binary covering codes K(n,1). Each problem provides
  * a SPEC for the invariance-gap routine (domain + constraints), from which features and moves are computed;
  * an incremental validity ORACLE (can_add / add / undo), or a covering structure for K(n,1);
  * its points, a trivial ceiling (or a sphere-covering floor), and its symmetry maps BY NAME, so that the
    engine can turn the symmetries the analysis found into permutations of the points.

Policies (fixed in PROTOCOL.md before the evaluation runs):
  direct   generic branch-and-bound in the original space, the whole budget T
  engine   compare.symmetry_gap, then moves.propose. Every proposed move that has an executor for this problem
           is run; direct search gets T/2 (all of T if no other move is executable); orbit languages, then
           stabilizer descent, share the rest. Keep the best answer (the incumbent) throughout.
  specialist  row-wise backtracking where a standard one exists (Costas, no-three-in-line); none otherwise.
Ablation: the engine with one core move disabled.
"""
import sys, os, time, math, random, itertools, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invariance_gap as ig
import moves as mv

# ================================================================== problems
class Costas:
    kind, objective = "costas", "max"
    def __init__(self, n):
        self.n = n; self.points = [(r, c) for r in range(n) for c in range(n)]; self.N = len(self.points)
        self.ceiling = n; self.name = f"Costas n={n}"
        self.spec = (ig.Box(n), [ig.LinearPattern([1, 1, -1, -1]),
                                 ig.CayleyRelation("same row or column", lambda a, b: a != b and (a[0] == b[0] or a[1] == b[1]))])
        self.reset()
    def reset(self): self.rows, self.cols, self.D, self.chosen = set(), set(), set(), []
    def can_add(self, i):
        r, c = self.points[i]
        if r in self.rows or c in self.cols: return False
        V = [(r - self.points[j][0], c - self.points[j][1]) for j in self.chosen]
        S = set()
        for v in V:
            w = (-v[0], -v[1])
            if v in self.D or v in S or w in S: return False
            S.add(v); S.add(w)
        return True
    def add(self, i):
        r, c = self.points[i]
        for j in self.chosen:
            v = (r - self.points[j][0], c - self.points[j][1]); self.D.add(v); self.D.add((-v[0], -v[1]))
        self.rows.add(r); self.cols.add(c); self.chosen.append(i)
    def undo(self):
        i = self.chosen.pop(); r, c = self.points[i]; self.rows.discard(r); self.cols.discard(c)
        for j in self.chosen:
            v = (r - self.points[j][0], c - self.points[j][1]); self.D.discard(v); self.D.discard((-v[0], -v[1]))
    def valid(self, S):
        P = [self.points[i] for i in S]
        if len({p[0] for p in P}) < len(P) or len({p[1] for p in P}) < len(P): return False
        V = [(a[0] - b[0], a[1] - b[1]) for a, b in itertools.permutations(P, 2)]
        return len(V) == len(set(V))

class NoThree:
    kind, objective = "no3", "max"
    def __init__(self, n):
        self.n = n; self.points = [(x, y) for x in range(n) for y in range(n)]; self.N = len(self.points)
        self.ceiling = 2 * n; self.name = f"No-three-in-line n={n}"
        def samp(rng):
            a = (rng.randint(-20, 20), rng.randint(-20, 20)); v = (rng.randint(-5, 5), rng.randint(1, 5))
            s, t = rng.sample([k for k in range(-6, 7) if k != 0], 2)
            return [a, (a[0] + s * v[0], a[1] + s * v[1]), (a[0] + t * v[0], a[1] + t * v[1])]
        def coll(ys):
            (a, b), (c, d), (e, f) = ys
            return len(set(ys)) == 3 and (c - a) * (f - b) - (d - b) * (e - a) == 0
        self.spec = (ig.Box(n), [ig.SampledConstraint("three collinear points", samp, coll)])
        self.reset()
    def reset(self): self.blocked = [0] * self.N; self.chosen = []; self.log = []
    def can_add(self, i): return self.blocked[i] == 0 and i not in self.chosen
    def add(self, i):
        x, y = self.points[i]; touched = []
        for j in self.chosen:
            u, v = self.points[j]; dx, dy = u - x, v - y; g = math.gcd(dx, dy); dx //= g; dy //= g
            for sgn in (1, -1):
                k = 1
                while True:
                    a, b = x + sgn * k * dx, y + sgn * k * dy
                    if not (0 <= a < self.n and 0 <= b < self.n): break
                    t = a * self.n + b
                    if t != j: self.blocked[t] += 1; touched.append(t)
                    k += 1
        self.chosen.append(i); self.log.append(touched)
    def undo(self):
        self.chosen.pop()
        for t in self.log.pop(): self.blocked[t] -= 1
    def valid(self, S):
        P = [self.points[i] for i in S]
        if len(set(P)) < len(P): return False
        for a, b, c in itertools.combinations(P, 3):
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) == 0: return False
        return True

class GeometricFree:
    kind, objective = "gp", "max"
    def __init__(self, N):
        self.Nmax = N; self.points = list(range(1, N + 1)); self.N = N
        self.ceiling = N; self.name = f"No geometric progression N={N}"
        def samp(rng):
            a, r = rng.randint(1, 20), rng.randint(2, 5); return [a, a * r, a * r * r]
        self.spec = (ig.Interval(1, N), [ig.SampledConstraint("x*z = y^2, distinct", samp,
                                                               lambda ys: ys[0] * ys[2] == ys[1] ** 2 and len(set(ys)) == 3)])
        self.reset()
    def reset(self): self.blocked = [0] * (self.N + 1); self.chosen = []; self.log = []
    def can_add(self, i): return self.blocked[self.points[i]] == 0 and i not in self.chosen
    def add(self, i):
        p = self.points[i]; touched = []
        for j in self.chosen:
            a, b = sorted((p, self.points[j]))
            cands = []
            if (b * b) % a == 0: cands.append(b * b // a)
            if (a * a) % b == 0: cands.append(a * a // b)
            r = math.isqrt(a * b)
            if r * r == a * b: cands.append(r)
            for c in cands:
                if 1 <= c <= self.N and c != a and c != b: self.blocked[c] += 1; touched.append(c)
        self.chosen.append(i); self.log.append(touched)
    def undo(self):
        self.chosen.pop()
        for t in self.log.pop(): self.blocked[t] -= 1
    def valid(self, S):
        V = sorted(self.points[i] for i in S); T = set(V)
        if len(T) < len(V): return False
        for a, b in itertools.combinations(V, 2):
            if (b * b) % a == 0 and b * b // a in T and b * b // a != b: return False
        return True

class Covering:
    kind, objective = "cover", "min"
    def __init__(self, n):
        self.n = n; self.N = 2 ** n; self.points = list(range(self.N)); self.name = f"Covering code K({n},1)"
        self.floor = -(-self.N // (n + 1))                      # sphere-covering bound
        self.ball = [[x] + [x ^ (1 << k) for k in range(n)] for x in range(self.N)]
        bits = lambda x: tuple((x >> (n - 1 - k)) & 1 for k in range(n))
        self.spec = (ig.Group(2, n), [ig.CayleyRelation("covers (distance <= 1)",
                                                         lambda a, b: a != b and sum(u != v for u, v in zip(a, b)) <= 1)])
        self.bits = bits
    def valid(self, S):
        cov = set()
        for x in S: cov.update(self.ball[x])
        return len(cov) == self.N

def make(problem, size):
    return {"costas": Costas, "no3": NoThree, "gp": GeometricFree, "cover": Covering}[problem](size)

# ================================================================== symmetry maps -> permutations
def point_maps(P, names):
    """Turn named symmetries (found by the analysis) into permutations of P.points."""
    if P.kind in ("costas", "no3"):
        n = P.n; m = n - 1
        f = {"reflection m-x": lambda p: (m - p[0], p[1]), "transpose": lambda p: (p[1], p[0]),
             "quarter turn": lambda p: (m - p[1], p[0])}
        out = []
        for nm in names:
            if nm in f: out.append([f[nm](p)[0] * n + f[nm](p)[1] for p in P.points])
        return out
    if P.kind == "cover":
        return []          # covering uses sampled elements of the full group (below)
    return []

def close_group(gens, N, cap=5000):
    ident = tuple(range(N)); G = {ident}; frontier = [ident]
    gens = [tuple(g) for g in gens]
    while frontier and len(G) < cap:
        new = []
        for h in frontier:
            for g in gens:
                k = tuple(g[h[i]] for i in range(N))
                if k not in G: G.add(k); new.append(k)
        frontier = new
    return list(G)

def orbits_of(gens, N):
    lab = list(range(N))
    def find(x):
        while lab[x] != x: lab[x] = lab[lab[x]]; x = lab[x]
        return x
    for g in gens:
        for i in range(N):
            a, b = find(i), find(g[i])
            if a != b: lab[max(a, b)] = min(a, b)
    groups = {}
    for i in range(N): groups.setdefault(find(i), []).append(i)
    return sorted(groups.values(), key=lambda o: (-len(o), o[0]))

def random_cover_element(P, rng):
    n = P.n; perm = list(range(n)); rng.shuffle(perm); t = rng.randrange(P.N)
    def f(x):
        y = 0
        for k in range(n):
            if (x >> (n - 1 - k)) & 1: y |= 1 << (n - 1 - perm[k])
        return y ^ t
    return [f(x) for x in range(P.N)]

# ================================================================== searches
class Clock:
    def __init__(self, T): self.t0 = time.perf_counter(); self.T = T
    def left(self): return self.T - (time.perf_counter() - self.t0)
    def now(self): return time.perf_counter() - self.t0

def max_search(P, units, incumbent, t_end, log, label, clock):
    """Branch and bound over units (lists of points): the largest valid union. Keeps the incumbent."""
    best = [list(incumbent)]; P.reset()
    sizes = [len(u) for u in units]
    def addable(u):
        k = 0
        for i in u:
            if not P.can_add(i): break
            P.add(i); k += 1
        ok = k == len(u)
        for _ in range(k): P.undo()
        return ok
    def rec(start, size):
        if time.perf_counter() > t_end: return
        if size > len(best[0]):
            best[0] = list(P.chosen); log.append((round(clock.now(), 3), size, label))
        if size >= P.ceiling: return
        cand = [j for j in range(start, len(units)) if addable(units[j])]
        bound = size + sum(sizes[j] for j in cand)
        if min(bound, P.ceiling) <= len(best[0]): return
        for idx, j in enumerate(cand):
            rest = sum(sizes[k] for k in cand[idx:])
            if min(size + rest, P.ceiling) <= len(best[0]): return
            u = units[j]; k = 0
            for i in u:
                if not P.can_add(i): break
                P.add(i); k += 1
            if k == len(u): rec(j + 1, size + len(u))
            for _ in range(k): P.undo()
            if time.perf_counter() > t_end: return
    rec(0, 0)
    P.reset()
    return best[0]

def min_cover(P, units, incumbent, t_end, log, label, clock):
    """Branch and bound for the smallest union of units that covers every vector. Keeps the incumbent."""
    best = [list(incumbent) if incumbent else None]
    cov_of = [set(itertools.chain.from_iterable(P.ball[x] for x in u)) for u in units]
    covers = [[] for _ in range(P.N)]
    for j, c in enumerate(cov_of):
        for v in c: covers[v].append(j)
    count = [0] * P.N; chosen = []; size = [0]
    def rec():
        if time.perf_counter() > t_end: return
        unc = [v for v in range(P.N) if count[v] == 0]
        if not unc:
            if best[0] is None or size[0] < len(best[0]):
                best[0] = [x for j in chosen for x in units[j]]; log.append((round(clock.now(), 3), size[0], label))
            return
        if best[0] is not None and size[0] + -(-len(unc) // (P.n + 1)) >= len(best[0]): return
        v = min(unc, key=lambda v: len(covers[v]))
        opts = sorted(covers[v], key=lambda j: -sum(1 for w in cov_of[j] if count[w] == 0) / len(units[j]))
        for j in opts:
            if best[0] is not None and size[0] + len(units[j]) >= len(best[0]): continue
            chosen.append(j); size[0] += len(units[j])
            for w in cov_of[j]: count[w] += 1
            rec()
            for w in cov_of[j]: count[w] -= 1
            chosen.pop(); size[0] -= len(units[j])
            if time.perf_counter() > t_end: return
    rec()
    return best[0] or []

def better(P, a, b):
    if P.objective == "max": return len(a) > len(b)
    return (len(a) > 0 and (len(b) == 0 or len(a) < len(b)))

def direct(P, T, incumbent=(), log=None, clock=None):
    clock = clock or Clock(T); log = log if log is not None else []
    units = [[i] for i in range(P.N)]
    t_end = time.perf_counter() + T
    if P.objective == "max": return max_search(P, units, incumbent, t_end, log, "search.direct", clock), log
    return min_cover(P, units, incumbent, t_end, log, "search.direct", clock), log

# ================================================================== specialist baselines
def specialist(P, T, log=None, clock=None):
    clock = clock or Clock(T); log = log if log is not None else []; t_end = time.perf_counter() + T
    best = [[]]; P.reset() if hasattr(P, "reset") else None
    if P.kind == "costas":
        n = P.n
        def rec(r):
            if time.perf_counter() > t_end: return True
            if r == n: best[0] = list(P.chosen); log.append((round(clock.now(), 3), n, "specialist")); return True
            if r > len(best[0]): best[0] = list(P.chosen); log.append((round(clock.now(), 3), r, "specialist"))
            for c in range(n):
                i = r * n + c
                if P.can_add(i):
                    P.add(i)
                    if rec(r + 1): return True
                    P.undo()
            return False
        rec(0); P.reset(); return best[0], log
    if P.kind == "no3":
        n = P.n
        def rec(r):
            if time.perf_counter() > t_end: return True
            if len(P.chosen) > len(best[0]): best[0] = list(P.chosen); log.append((round(clock.now(), 3), len(P.chosen), "specialist"))
            if r == n: return len(P.chosen) == 2 * n
            for a, b in itertools.combinations(range(n), 2):
                i, j = r * n + a, r * n + b
                if P.can_add(i):
                    P.add(i)
                    if P.can_add(j):
                        P.add(j)
                        if rec(r + 1): return True
                        P.undo()
                    P.undo()
            return False
        rec(0); P.reset(); return best[0], log
    return None, log

# ================================================================== engine
def engine(P, T, disabled=frozenset(), seed=0):
    clock = Clock(T); log = []; trace = []
    dom, cons = P.spec
    f = mv.features(P.name, dom, cons, incumbent=None)
    av, bl = mv.propose(f, disabled)
    trace.append(dict(stage="compare.symmetry_gap", seconds=round(clock.now(), 3), problem_symmetries=f["problem_symmetries"],
                      gap=f["gap"], available=av, blocked=[b[0] + ": " + b[1] for b in bl]))
    executable = set()
    if "group.orbits" in av and (point_maps(P, f["problem_symmetries"]) or P.kind == "cover"): executable.add("group.orbits")
    not_exec = [m for m in av if m not in executable and m not in ("compare.symmetry_gap", "search.direct")]
    # stabilizer descent and size witness run inside orbit languages; they need group.orbits to be executable
    use_stab = "restrict.stabilizer" not in disabled and "group.orbits" in executable
    use_witness = "count.size_witness" in av and "group.orbits" in executable
    trace.append(dict(stage="plan", executable=sorted(executable) + (["restrict.stabilizer"] if use_stab else []) +
                      (["count.size_witness"] if use_witness else []),
                      proposed_not_executable=[m for m in not_exec if m not in ("restrict.stabilizer", "count.size_witness")]))
    d_time = clock.left() / 2 if executable else clock.left()
    best, _ = direct(P, d_time, (), log, clock)
    trace.append(dict(stage="search.direct", seconds=round(clock.now(), 3), value=len(best)))
    if executable:
        rng = random.Random(seed)
        groups = []
        if P.kind == "cover":
            for _ in range(400):
                groups.append([random_cover_element(P, rng) for _ in range(rng.choice((1, 2)))])
        else:
            G = close_group(point_maps(P, f["problem_symmetries"]), P.N)
            nontriv = [g for g in G if list(g) != list(range(P.N))]
            pairs = [[g] for g in nontriv] + [[g, h] for g, h in itertools.combinations(nontriv, 2)]
            groups = pairs
        seen = set(); n_lang = n_witness = 0
        half = clock.left() * (0.6 if use_stab else 1.0)
        t_stop = time.perf_counter() + half
        for gens in groups:
            if time.perf_counter() > t_stop: break
            orb = orbits_of(gens, P.N); key = tuple(map(tuple, orb))
            if key in seen or len(orb) == P.N: continue
            seen.add(key); n_lang += 1
            if use_witness and P.objective == "max":
                r = 1
                for o in orb: r |= (r << len(o)) & ((1 << (P.ceiling + 1)) - 1)
                if (r >> (len(best) + 1)) == 0: n_witness += 1; continue
            budget_end = min(t_stop, time.perf_counter() + max(1.0, half / 8))
            if P.objective == "max": cand = max_search(P, orb, best, budget_end, log, "group.orbits", clock)
            else: cand = min_cover(P, orb, best, budget_end, log, "group.orbits", clock)
            if better(P, cand, best) and P.valid(cand): best = cand
        trace.append(dict(stage="group.orbits", seconds=round(clock.now(), 3), languages=n_lang,
                          closed_by_size_witness=n_witness, value=len(best)))
        if use_stab and best and clock.left() > 0.5:
            S = set(best); n_stab = 0
            if P.kind == "cover":
                cands = [random_cover_element(P, rng) for _ in range(3000)]
            else:
                cands = close_group(point_maps(P, f["problem_symmetries"]), P.N)
            stab = [g for g in cands if {g[i] for i in S} == S and list(g) != list(range(P.N))]
            t_end = time.perf_counter() + clock.left()
            for gens in [[g] for g in stab] + [[g, h] for g, h in itertools.combinations(stab, 2)]:
                if time.perf_counter() > t_end: break
                orb = orbits_of(gens, P.N); n_stab += 1
                budget_end = min(t_end, time.perf_counter() + max(1.0, clock.left() / 4))
                if P.objective == "max": cand = max_search(P, orb, best, budget_end, log, "restrict.stabilizer", clock)
                else: cand = min_cover(P, orb, best, budget_end, log, "restrict.stabilizer", clock)
                if better(P, cand, best) and P.valid(cand): best = cand
            trace.append(dict(stage="restrict.stabilizer", seconds=round(clock.now(), 3), stabilizer_order=len(stab) + 1,
                              languages=n_stab, value=len(best)))
    return best, log, trace
