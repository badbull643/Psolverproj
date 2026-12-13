"""
V86 · Step 2 of the generality plan: one problem format, automatic setup.

A problem is ONLY a number of elements N and a list of forbidden configurations (sets of element indices).
Goal: the largest subset of the elements that contains no forbidden configuration in full.
Nothing else is supplied: no symmetries, no ceiling, no problem-specific search code, no hints.

The engine computes, by itself:
  * features (arity profile, number of configurations, density);
  * the symmetry group: automorphisms of the element-configuration incidence structure (bliss, via igraph);
  * orbit languages from that group (cyclic subgroups of generators and random group elements, and pairs);
and then runs the V83 pipeline with the same search and repair code: direct search, lattice orbit stage, repair.
The quotient move needs arithmetic structure the format does not carry, so it is NOT available here (a known gap).
"""
import sys, os, time, random, zlib, itertools, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "v83", "code"))
import v78_engine as V8
import v79_engine as E9
from v78_engine import Clock

# ------------------------------------------------------------------ the format
class Problem:
    kind, objective = "generic", "max"
    def __init__(self, name, N, configs):
        self.name, self.N = name, N
        cs = {tuple(sorted(set(c))) for c in configs}
        self.configs = sorted(cs, key=lambda c: (len(c), c))
        self.inc = [[] for _ in range(N)]
        for k, c in enumerate(self.configs):
            for x in c: self.inc[x].append(k)
        self.base = [0] * N
        for c in self.configs:
            if len(c) == 1: self.base[c[0]] += 1
        self.ceiling = N
        self.reset()
    def reset(self):
        self.cnt = [0] * len(self.configs); self.blocked = list(self.base)
        self.inS = [False] * self.N; self.chosen = []; self.log = []
    def can_add(self, i): return not self.inS[i] and self.blocked[i] == 0
    def add(self, i):
        self.inS[i] = True; touched = []
        for k in self.inc[i]:
            self.cnt[k] += 1; c = self.configs[k]
            if self.cnt[k] == len(c) - 1:
                for x in c:
                    if not self.inS[x]: self.blocked[x] += 1; touched.append(x); break
        self.chosen.append(i); self.log.append(touched)
    def undo(self):
        i = self.chosen.pop()
        for x in self.log.pop(): self.blocked[x] -= 1
        for k in self.inc[i]: self.cnt[k] -= 1
        self.inS[i] = False
    def valid(self, S):
        T = set(S)
        if len(T) != len(S) or any(not 0 <= x < self.N for x in T): return False
        return not any(all(y in T for y in self.configs[k]) for x in T for k in self.inc[x])

# ------------------------------------------------------------------ automatic setup
def features(P):
    ar = {}
    for c in P.configs: ar[len(c)] = ar.get(len(c), 0) + 1
    return dict(elements=P.N, configurations=len(P.configs), arity=ar)

def symmetry(P):
    """Generators (as permutations of the elements) and order of the automorphism group of the problem."""
    import igraph
    K = len(P.configs)
    edges = [(x, P.N + k) for k, c in enumerate(P.configs) for x in c]
    g = igraph.Graph(n=P.N + K, edges=edges)
    color = [0] * P.N + [len(c) for c in P.configs]
    gens = g.automorphism_group(color=color)
    order = g.count_automorphisms(color=color)
    gens = [tuple(p[:P.N]) for p in gens]
    I = tuple(range(P.N))
    return [p for p in dict.fromkeys(gens) if p != I], order

def compose(a, b): return tuple(a[b[i]] for i in range(len(b)))

def languages(P, gens, rng, cap=12, n_random=20):
    """Orbit partitions of small subgroups, in a fixed order: each generator, random elements, pairs of generators."""
    cands = [[g] for g in gens]
    if gens:
        for _ in range(n_random):
            h = tuple(range(P.N))
            for _ in range(25): h = compose(rng.choice(gens), h)
            cands.append([h])
        cands += [[a, b] for a, b in itertools.combinations(gens[:8], 2)]
    seen, langs = set(), []
    for c in cands:
        orb = V8.orbits_of(c, P.N); key = tuple(map(tuple, orb))
        if len(orb) in (P.N, 1) or key in seen: continue
        seen.add(key); langs.append(orb)
        if len(langs) >= cap: break
    return langs

def orbit_stage(P, langs, best, t_end, log, clock, stats):
    """The V83 lattice stage, fed with automatically found languages."""
    n = len(langs); block = []
    for orb in langs:
        m = {}
        for i, o in enumerate(orb):
            for x in o: m[x] = i
        block.append(m)
    inside = [[all(len({block[h][y] for y in ko}) == 1 for ko in langs[k]) for k in range(n)] for h in range(n)]
    status = {}
    while time.perf_counter() < t_end:
        open_ = [i for i in range(n) if i not in status]
        if not open_: break
        i = max(open_, key=lambda j: (len(langs[j]), -j))
        budget = max(0.5, (t_end - time.perf_counter()) / len(open_))
        be = min(t_end, time.perf_counter() + budget)
        cand = V8.max_search(P, langs[i], best, be, log, "group.orbits", clock)
        completed = time.perf_counter() < be - 0.01
        stats["searched"] += 1
        if len(cand) > len(best) and P.valid(cand): best = cand; status[i] = "improved"
        elif completed:
            status[i] = "certified"; stats["certified"] += 1
            for h in range(n):
                if h != i and inside[h][i] and h not in status: status[h] = "implied"; stats["implied"] += 1
        else: status[i] = "timeout"
    stats["languages"] = n
    return best

def engine(P, T, seed=0):
    """Same slots as V83 (T/5 each): direct search, orbit stage (if a non-trivial group was found), repair."""
    clock = Clock(T); log = []; trace = []; slot = T / 5
    rng_for = lambda name: random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))
    t0 = time.perf_counter(); f = features(P); gens, order = symmetry(P); setup = time.perf_counter() - t0
    langs = languages(P, gens, rng_for("languages"))
    best, _ = V8.direct(P, slot, (), log, clock); trace.append(dict(stage="search.direct", value=len(best)))
    stats = dict(searched=0, certified=0, implied=0, languages=0)
    if langs:
        before = len(best); best = orbit_stage(P, langs, best, time.perf_counter() + slot, log, clock, stats)
        trace.append(dict(stage="group.orbits", value=len(best), gain=len(best) - before))
    before = len(best); best = E9.repair(P, best, time.perf_counter() + slot, log, clock, rng_for("repair.local"))
    trace.append(dict(stage="repair.local", value=len(best), gain=len(best) - before))
    info = dict(features=f, group_order=order, generators=len(gens), setup_seconds=round(setup, 2))
    return best, log, trace, stats, info

# ------------------------------------------------------------------ front-ends: each only lists forbidden configurations
def grid(n): return [(x, y) for x in range(n) for y in range(n)], (lambda p: p[0] * n + p[1])

def corner(n, mode=0):
    pts, ix = grid(n); C = []
    for x, y in pts:
        for d in range(-(n - 1), n):
            if d == 0 or (mode == 0 and d < 0): continue
            if 0 <= x + d < n and 0 <= y + d < n: C.append((ix((x, y)), ix((x + d, y)), ix((x, y + d))))
    return Problem(f"corner-free n={n} {'d>0' if mode == 0 else 'd!=0'}", n * n, C)

def rect(n):
    C = [(a * n + c, a * n + d, b * n + c, b * n + d) for a, b in itertools.combinations(range(n), 2)
         for c, d in itertools.combinations(range(n), 2)]
    return Problem(f"rectangle-free n={n}", n * n, C)

def no3(n):
    pts, ix = grid(n); C = []
    for a, b, c in itertools.combinations(pts, 3):
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) == 0: C.append((ix(a), ix(b), ix(c)))
    return Problem(f"no-three-in-line n={n}", n * n, C)

def sidon2d(n):
    """All ordered differences distinct: no a+b=c+d on two different pairs, no 2a=b+c."""
    pts, ix = grid(n); by = {}
    for a, b in itertools.combinations_with_replacement(range(n * n), 2):
        s = (pts[a][0] + pts[b][0], pts[a][1] + pts[b][1]); by.setdefault(s, []).append((a, b))
    C = []
    for prs in by.values():
        for (a, b), (c, d) in itertools.combinations(prs, 2):
            C.append((a, b, c, d))        # sets of size 3 (2a=c+d) or 4
    return Problem(f"Sidon set in grid n={n}", n * n, C)

def x3z(N):
    """No x + y = 3z in 1..N (x = y and z equal to x or y allowed); element i is the number i+1."""
    C = []
    for x in range(1, N + 1):
        for y in range(x, N + 1):
            if (x + y) % 3 == 0 and 1 <= (x + y) // 3 <= N: C.append((x - 1, y - 1, (x + y) // 3 - 1))
    return Problem(f"no x+y=3z in 1..{N}", N, C)

FRONT = {"corner": corner, "rect": rect, "no3": no3, "sidon2d": sidon2d, "x3z": x3z}
