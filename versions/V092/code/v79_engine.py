"""
Shape of a Problem - V79a engine: the V78 engine plus the grid quotient, the multiplicative change of
variables and a generic local repair (13 December 2026).

Problems supply, in addition to the V78 interface:
  * `spec` built from LinearPattern / PolynomialRule / MonomialRule so the registry can read their type;
  * for the quotient: `dim` (1 or 2), `side` (interval length or grid side), `lo` (offset), `rule` (a
    PolynomialRule or LinearPattern whose `test(points, M)` decides a forbidden configuration mod M);
  * for the change of variables: `Nmax` and a MonomialRule `mrule`.
Modular checks only GENERATE candidates. Every answer is validated in the original problem (P.valid), so a
weak modular filter can cost quality but never correctness.

Policy (fixed before evaluation): direct search T/2 (all of T if nothing else is executable); the escalated
moves that are executable share the rest equally, in the order quotient, change.multiplicative,
group.orbits (with stabilizer descent); repair.local gets the last 15% of T when an incumbent exists.
"""
import sys, os, time, math, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invariance_gap as ig
import moves_v79 as mv
import v78_engine as V8
from v78_engine import Clock, max_search, min_cover, direct, specialist, orbits_of, close_group, point_maps, random_cover_element, better

# ------------------------------------------------------------------ quotient (interval or grid)
def rand_affine(d, M, rng):
    while True:
        A = [[rng.randrange(M) for _ in range(d)] for _ in range(d)]
        det = A[0][0] if d == 1 else (A[0][0] * A[1][1] - A[0][1] * A[1][0])
        if math.gcd(det % M, M) == 1: break
    b = [rng.randrange(M) for _ in range(d)]
    return A, b

def apply_affine(A, b, x, M):
    d = len(b)
    return tuple((sum(A[i][j] * x[j] for j in range(d)) + b[i]) % M for i in range(d))

def mod_conflict(rules, S, new, M):
    """Does S + new (residue points) contain a forbidden configuration mod M using at least one new point?
    Configurations are tested on DISTINCT residues; the final check in the original problem covers the rest."""
    pts = S + new; nS = len(S)
    for rule in rules:
        for comb in itertools.combinations(range(len(pts)), rule.arity):
            if comb[-1] < nS: continue
            sel = [pts[i] for i in comb]
            for perm in itertools.permutations(sel):
                if rule.test(list(perm), M): return True
    return False

def pmaps(P, names):
    if hasattr(P, "grid_maps"):
        return P.grid_maps() if names else []
    return point_maps(P, names)

def quotient_move(P, t_end, best, log, clock, rng):
    d, n, rule = P.dim, P.side, P.rule
    M = n; tried = 0
    while time.perf_counter() < t_end and M <= 2 * n + 1:
        space = list(itertools.product(range(M), repeat=d))
        for _ in range(12):
            if time.perf_counter() > t_end: break
            A, b = rand_affine(d, M, rng); tried += 1
            seen = set(); orbs = []
            for x in space:
                if x in seen: continue
                o = []; y = x
                while y not in seen: seen.add(y); o.append(y); y = apply_affine(A, b, y, M)
                if len(o) <= P.ceiling and not mod_conflict(rule, [], o, M): orbs.append(o)
            orbs.sort(key=len, reverse=True)
            T = []; nodes = [0]; bestT = [[]]
            def rec(i, cur):
                nodes[0] += 1
                if len(cur) > len(bestT[0]): bestT[0] = list(cur)
                if nodes[0] > 1500 or time.perf_counter() > t_end: return
                for j in range(i, len(orbs)):
                    if len(cur) + sum(len(o) for o in orbs[j:]) <= len(bestT[0]): return
                    if not mod_conflict(rule, cur, orbs[j], M):
                        rec(j + 1, cur + orbs[j])
                    if nodes[0] > 1500: return
            rec(0, [])
            T = bestT[0]
            if len(T) <= len(best): continue
            for _ in range(60):                         # cut back: windows of affine images
                A2, b2 = rand_affine(d, M, rng); img = {apply_affine(A2, b2, x, M) for x in T}
                if d == 1:
                    for a in range(M):
                        W = [((y[0] - a) % M) for y in img if (y[0] - a) % M < n]
                        if len(W) > len(best):
                            S = [P.index((w + P.lo,)) for w in W]
                            if P.valid(S): best = S; log.append((round(clock.now(), 3), len(S), "quotient"))
                else:
                    for a0 in range(M):
                        for a1 in range(M):
                            W = [((y[0] - a0) % M, (y[1] - a1) % M) for y in img]
                            W = [w for w in W if w[0] < n and w[1] < n]
                            if len(W) > len(best):
                                S = [P.index(w) for w in W]
                                if P.valid(S): best = S; log.append((round(clock.now(), 3), len(S), "quotient"))
                if time.perf_counter() > t_end: break
        M += 1
    return best, tried

# ------------------------------------------------------------------ change of variables (multiplicative)
def factor(x):
    out = {}; p = 2
    while p * p <= x:
        while x % p == 0: out[p] = out.get(p, 0) + 1; x //= p
        p += 1
    if x > 1: out[x] = out.get(x, 0) + 1
    return out

def change_multiplicative(P, t_end, best, log, clock):
    N, c = P.Nmax, P.mrule.c; k = len(c)
    primes = sorted({p for x in range(2, N + 1) for p in factor(x)})
    vec = {x: tuple(factor(x).get(p, 0) for p in primes) for x in range(1, N + 1)}
    for m in (2, 3, 4):
        if time.perf_counter() > t_end: break
        classes = {}
        for x in range(1, N + 1): classes.setdefault(tuple(e % m for e in vec[x]), []).append(x)
        reps = sorted(min(v) for v in classes.values())          # injective section: smallest representative
        rvec = {x: tuple(e % m for e in vec[x]) for x in reps}
        inv_pos = [j for j in range(k) if math.gcd(c[j] % m, m) == 1]
        if not inv_pos: continue
        lookup = {}
        def conflict(cur, new):
            """Distinct classes x_1..x_k from cur+new, new among them, with sum c_i r(x_i) = 0 mod m."""
            pts = cur + [new]; index = {rvec[x]: x for x in pts}
            for pn in range(k):                           # position of the new element
                for j in inv_pos:                          # position solved for
                    if j == pn: continue
                    free = [i for i in range(k) if i not in (pn, j)]
                    invc = pow(c[j] % m, -1, m)
                    for choice in itertools.product(pts, repeat=len(free)):
                        assign = {pn: new}; assign.update(zip(free, choice))
                        if len(set(assign.values())) < len(assign): continue
                        r = tuple((-invc * sum(c[i] * rvec[assign[i]][t] for i in assign)) % m for t in range(len(primes)))
                        y = index.get(r)
                        if y is not None and y not in assign.values(): return True
            return False
        bestT = [[]]; nodes = [0]
        def rec(i, cur):
            nodes[0] += 1
            if len(cur) > len(bestT[0]): bestT[0] = list(cur)
            if nodes[0] > 4000 or time.perf_counter() > t_end: return
            if len(cur) + len(reps) - i <= len(bestT[0]): return
            for j in range(i, len(reps)):
                if len(cur) + len(reps) - j <= len(bestT[0]): return
                if not conflict(cur, reps[j]): rec(j + 1, cur + [reps[j]])
                if nodes[0] > 4000: return
        rec(0, [])
        S = [P.index((x,)) for x in bestT[0]]
        if better(P, S, best) and P.valid(S): best = S; log.append((round(clock.now(), 3), len(S), f"change.multiplicative m={m}"))
    return best

# ------------------------------------------------------------------ generic repair
def repair(P, best, t_end, log, clock, rng):
    if P.objective != "max" or not best: return best
    def load(S):
        P.reset()
        for i in S: P.add(i)
    cur = list(best); load(cur)
    order = list(range(P.N)); rng.shuffle(order)
    for i in order:
        if P.can_add(i): P.add(i)
    cur = list(P.chosen)
    if len(cur) > len(best) and P.valid(cur): best = list(cur); log.append((round(clock.now(), 3), len(cur), "repair.local"))
    improved = True
    while improved and time.perf_counter() < t_end:
        improved = False
        rng.shuffle(cur)
        for x in list(cur):
            if time.perf_counter() > t_end: break
            rest = [y for y in cur if y != x]; load(rest)
            cand = [i for i in range(P.N) if i != x and P.can_add(i)]
            rng.shuffle(cand)
            done = False
            for a in cand[:60]:
                P.add(a)
                for b in cand:
                    if b != a and P.can_add(b):
                        P.add(b); cur = list(P.chosen); done = True; break
                if done: break
                P.undo()
            if done:
                for i in order:
                    if P.can_add(i): P.add(i)
                cur = list(P.chosen)
                if len(cur) > len(best) and P.valid(cur): best = list(cur); log.append((round(clock.now(), 3), len(cur), "repair.local"))
                improved = True; break
            load(cur)
    P.reset()
    return best

# ------------------------------------------------------------------ engine
def engine(P, T, disabled=frozenset(), seed=0):
    clock = Clock(T); log = []; trace = []; rng = random.Random(seed)
    dom, cons = P.spec
    f = mv.features(P.name, dom, cons, incumbent=None)
    av, bl = mv.propose(f, disabled)
    trace.append(dict(stage="compare.symmetry_gap", seconds=round(clock.now(), 3), problem_symmetries=f["problem_symmetries"],
                      gap=f["gap"], constraint_kinds=f["constraint_kinds"], available=av, blocked=[b[0] + ": " + b[1] for b in bl]))
    execs = []
    if "quotient" in av and hasattr(P, "rule"): execs.append("quotient")
    if "change.multiplicative" in av and hasattr(P, "mrule"): execs.append("change.multiplicative")
    if "group.orbits" in av and (pmaps(P, f["problem_symmetries"]) or P.kind == "cover"): execs.append("group.orbits")
    f2 = dict(f, has_incumbent=True); av2, _ = mv.propose(f2, disabled)
    use_repair = "repair.local" in av2 and P.objective == "max"
    use_stab = "restrict.stabilizer" in av2 and "group.orbits" in execs
    not_exec = [m for m in av2 if m not in execs and m not in ("compare.symmetry_gap", "search.direct", "repair.local",
                                                                "restrict.stabilizer", "count.size_witness", "cancel.boundary",
                                                                "group.residues", "name.exponents")]
    trace.append(dict(stage="plan", executable=execs + (["repair.local"] if use_repair else []) + (["restrict.stabilizer"] if use_stab else []),
                      proposed_not_executable=not_exec))
    reserve = 0.15 * T if use_repair else 0.0
    best, _ = direct(P, (clock.left() - reserve) / 2 if execs else clock.left() - reserve, (), log, clock)
    trace.append(dict(stage="search.direct", seconds=round(clock.now(), 3), value=len(best)))
    share = (clock.left() - reserve) / max(1, len(execs))
    for mvname in execs:
        t_end = time.perf_counter() + share
        if mvname == "quotient":
            best, tried = quotient_move(P, t_end, best, log, clock, rng)
            trace.append(dict(stage="quotient", seconds=round(clock.now(), 3), languages=tried, value=len(best)))
        elif mvname == "change.multiplicative":
            best = change_multiplicative(P, t_end, best, log, clock)
            trace.append(dict(stage="change.multiplicative", seconds=round(clock.now(), 3), value=len(best)))
        elif mvname == "group.orbits":
            best = orbit_stage(P, f, best, t_end, log, clock, rng, use_stab)
            trace.append(dict(stage="group.orbits", seconds=round(clock.now(), 3), value=len(best)))
    if use_repair:
        best = repair(P, best, time.perf_counter() + max(0.0, clock.left()), log, clock, rng)
        trace.append(dict(stage="repair.local", seconds=round(clock.now(), 3), value=len(best)))
    return best, log, trace

def orbit_stage(P, f, best, t_end, log, clock, rng, use_stab):
    if P.kind == "cover":
        groups = [[random_cover_element(P, rng) for _ in range(rng.choice((1, 2)))] for _ in range(400)]
        G = None
    else:
        G = close_group(pmaps(P, f["problem_symmetries"]), P.N)
        nontriv = [g for g in G if list(g) != list(range(P.N))]
        groups = [[g] for g in nontriv] + [[g, h] for g, h in itertools.combinations(nontriv, 2)]
    t_orb = time.perf_counter() + (t_end - time.perf_counter()) * (0.6 if use_stab else 1.0)
    seen = set()
    for gens in groups:
        if time.perf_counter() > t_orb: break
        orb = orbits_of(gens, P.N); key = tuple(map(tuple, orb))
        if key in seen or len(orb) == P.N: continue
        seen.add(key)
        if P.objective == "max":
            r = 1
            for o in orb: r |= (r << len(o)) & ((1 << (P.ceiling + 1)) - 1)
            if (r >> (len(best) + 1)) == 0: continue
        be = min(t_orb, time.perf_counter() + max(1.0, (t_orb - time.perf_counter()) / 4))
        cand = max_search(P, orb, best, be, log, "group.orbits", clock) if P.objective == "max" else min_cover(P, orb, best, be, log, "group.orbits", clock)
        if better(P, cand, best) and P.valid(cand): best = cand
    if use_stab and best:
        S = set(best)
        cands = [random_cover_element(P, rng) for _ in range(3000)] if P.kind == "cover" else G
        stab = [g for g in cands if {g[i] for i in S} == S and list(g) != list(range(P.N))]
        for gens in [[g] for g in stab] + [[g, h] for g, h in itertools.combinations(stab, 2)]:
            if time.perf_counter() > t_end: break
            orb = orbits_of(gens, P.N)
            be = min(t_end, time.perf_counter() + max(1.0, (t_end - time.perf_counter()) / 4))
            cand = max_search(P, orb, best, be, log, "restrict.stabilizer", clock) if P.objective == "max" else min_cover(P, orb, best, be, log, "restrict.stabilizer", clock)
            if better(P, cand, best) and P.valid(cand): best = cand
    return best
