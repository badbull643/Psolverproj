"""
Shape of a Problem - the invariance-gap routine (13 December 2026)

Input: a problem as a DOMAIN plus CONSTRAINTS. Output: the symmetry of each part, the gap between them,
the move a stated rule picks, and (for the quotient move) a generic execution of that move.

Constraint types
  LinearPattern(c, mod=None): forbid any NONTRIVIAL solution of sum_i c_i x_i = 0 with all x_i in the set
      (in Z, or mod `mod`). A solution is trivial when, grouping the variables by value, every group's
      coefficients sum to zero (Ruzsa's notion). This one definition covers Sidon sets / Golomb rulers
      (1,1,-1,-1), sets without 3-term progressions (1,1,-2), sum-free sets (1,1,-1) and caps (1,1,1) mod 3.
  CayleyRelation(name, bad_difference): forbid pairs whose difference is "bad" (codes, odd-cycle powers).
Domains
  Interval(lo, hi) in Z;  Group(q, d) = Z_q^d (all translations act).

Symmetry candidates (affine maps x -> u*x + t, plus coordinate permutations on Z_q^d) are tested
EMPIRICALLY on sampled solutions and sampled domain points, so new constraint types need no new symmetry code.

Rules (each move is chosen from the computed gap, not from the problem's name):
  R1  No gap: the domain already carries the constraint group. Use orbit languages directly.
  R2  Gap, domain is a bounded interval of Z, constraints are integer linear patterns: QUOTIENT Z -> Z_M.
      Language in Z_M: unions of orbits of one affine map that the constraints preserve mod M.
      Cut-back: if every solution mod M is nontrivial (sum of coefficients not 0 mod M for every pattern),
      the PREIMAGE of a valid residue set is valid (no injectivity needed). Otherwise use a WINDOW of
      N <= M consecutive residues (injective, so nontrivial solutions stay nontrivial).
  R3  Gap of another kind: report it; no move implemented.
Lifting lemma used by R2: an integer solution of an integer linear equation is a solution mod M.

Usage: python invariance_gap.py [output_folder] [seconds_per_instance]
"""
import sys, os, csv, math, random, itertools, time, json   # numpy is imported only by the execution part

# ------------------------------------------------------------------ problem specification
class LinearPattern:
    def __init__(self, c, mod=None): self.c, self.mod = list(c), mod
    def __repr__(self): return f"sum {self.c} . x = 0" + (f" (mod {self.mod})" if self.mod else "")

class CayleyRelation:
    def __init__(self, name, bad): self.name, self.bad = name, bad
    def __repr__(self): return f"forbidden differences: {self.name}"

class SampledConstraint:
    """Any other constraint, given by a sampler of forbidden configurations and a test (e.g. polynomial rules)."""
    def __init__(self, name, sample, holds): self.name, self.sample, self.holds = name, sample, holds
    def __repr__(self): return f"forbidden: {self.name}"

class PolynomialRule:
    """Forbid any k DISTINCT points satisfying an integer polynomial system. `test(points, M)` decides it
    over Z (M=None) or mod M; `sample(rng)` draws a forbidden configuration (for the symmetry tests).
    Declaring a rule polynomial with integer coefficients is what licenses the lifting lemma."""
    def __init__(self, name, arity, test, sample): self.name, self.arity, self.test, self.sample = name, arity, test, sample
    def holds(self, ys): return len(set(ys)) == len(ys) and self.test(ys, None)
    def __repr__(self): return f"polynomial rule: {self.name}"

class MonomialRule:
    """Forbid nontrivial solutions of prod_i x_i^{c_i} = 1 among positive integers (Ruzsa-trivial = by value classes)."""
    def __init__(self, c): self.c = list(c)
    def sample(self, rng):
        for _ in range(1000):
            k = len(self.c); j = next(i for i in range(k) if abs(self.c[i]) == 1)
            # choose x_i as products of small primes so a solution exists in exponents
            ex = [[rng.randint(0, 3) for _ in range(3)] for _ in range(k)]
            s = [sum(self.c[i] * ex[i][t] for i in range(k) if i != j) for t in range(3)]
            ex[j] = [-v * self.c[j] for v in s]
            if min(min(e) for e in ex) < 0:
                shift = [-min(ex[i][t] for i in range(k)) for t in range(3)]
                if sum(self.c) != 0: continue
                ex = [[ex[i][t] + shift[t] for t in range(3)] for i in range(k)]
            xs = [2 ** e[0] * 3 ** e[1] * 5 ** e[2] for e in ex]
            if not trivial(xs, self.c): return xs
        return None
    def holds(self, ys):
        if any(y <= 0 for y in ys): return False
        from fractions import Fraction
        v = Fraction(1)
        for y, ci in zip(ys, self.c): v *= Fraction(y) ** ci
        return v == 1 and not trivial(ys, self.c)
    def __repr__(self): return f"monomial rule prod x^{self.c} = 1"

class Interval:
    def __init__(self, lo, hi): self.lo, self.hi = lo, hi
    kind = "interval"
    def sample(self, rng): return rng.randint(self.lo, self.hi)
    def contains(self, x): return self.lo <= x <= self.hi
    def __repr__(self): return f"[{self.lo}, {self.hi}] in Z"

class Box:
    """The n x n grid of integer points {0..n-1}^2 inside Z^2."""
    kind = "box"
    def __init__(self, n): self.n = n
    def sample(self, rng): return (rng.randrange(self.n), rng.randrange(self.n))
    def contains(self, x): return 0 <= x[0] < self.n and 0 <= x[1] < self.n
    def __repr__(self): return f"{self.n} x {self.n} grid in Z^2"

class Group:
    kind = "group"
    def __init__(self, q, d): self.q, self.d = q, d
    def sample(self, rng): return tuple(rng.randrange(self.q) for _ in range(self.d))
    def contains(self, x): return True
    def __repr__(self): return f"Z_{self.q}^{self.d}"

def trivial(xs, c, mod=None):
    groups = {}
    for x, ci in zip(xs, c): groups[x] = groups.get(x, 0) + ci
    return all(v == 0 for v in groups.values())

# ------------------------------------------------------------------ symmetry candidates
def candidates(dom):
    """Named affine maps on the ambient ring of the domain."""
    if dom.kind == "interval":
        mid = dom.lo + dom.hi
        return {"translation x+1": lambda x: x + 1, "scaling 2x": lambda x: 2 * x,
                "negation -x": lambda x: -x, "reflection lo+hi-x": lambda x: mid - x}
    if dom.kind == "box":
        m = dom.n - 1
        return {"translation x+1": lambda p: (p[0] + 1, p[1]), "scaling 2x": lambda p: (2 * p[0], 2 * p[1]),
                "negation -x": lambda p: (-p[0], -p[1]), "reflection m-x": lambda p: (m - p[0], p[1]),
                "transpose": lambda p: (p[1], p[0]), "quarter turn": lambda p: (m - p[1], p[0])}
    q, d = dom.q, dom.d
    add = lambda x, t: tuple((a + b) % q for a, b in zip(x, t))
    out = {"translation +e1": lambda x: add(x, (1,) + (0,) * (d - 1)),
           "negation -x": lambda x: tuple((-a) % q for a in x)}
    if d > 1: out["coordinate swap"] = lambda x: (x[1], x[0]) + tuple(x[2:])
    if q > 2: out["scaling 2x"] = lambda x: tuple((2 * a) % q for a in x)
    return out

def sample_solution(pat, rng, dom):
    """A random solution of the pattern in the ambient ring (not necessarily in the domain)."""
    c = pat.c; k = len(c)
    j = next(i for i in range(k) if abs(c[i]) == 1)
    for _ in range(1000):
        if dom.kind == "interval":
            xs = [rng.randint(-60, 60) for _ in range(k)]
            s = sum(ci * x for i, (ci, x) in enumerate(zip(c, xs)) if i != j); xs[j] = -s * c[j]
            if not trivial(xs, c): return xs
        elif dom.kind == "box":
            xs = [(rng.randint(-60, 60), rng.randint(-60, 60)) for _ in range(k)]
            s = [sum(c[i] * xs[i][t] for i in range(k) if i != j) for t in range(2)]
            xs[j] = tuple(-v * c[j] for v in s)
            if not trivial(xs, c): return xs
        else:
            q = dom.q
            xs = [dom.sample(rng) for _ in range(k)]
            s = tuple(sum(c[i] * xs[i][t] for i in range(k) if i != j) % q for t in range(dom.d))
            xs[j] = tuple((-v * c[j]) % q for v in s)
            if not trivial(xs, c): return xs
    return None

def preserves_constraint(f, cons, dom, rng, trials=300):
    for con in cons:
        for _ in range(trials):
            if isinstance(con, LinearPattern):
                xs = sample_solution(con, rng, dom)
                ys = [f(x) for x in xs]
                if dom.kind == "interval":
                    if sum(ci * y for ci, y in zip(con.c, ys)) != 0 or trivial(ys, con.c): return False
                elif dom.kind == "box":
                    if any(sum(ci * y[t] for ci, y in zip(con.c, ys)) != 0 for t in range(2)) or trivial(ys, con.c): return False
                else:
                    q = dom.q
                    if any(sum(ci * y[t] for ci, y in zip(con.c, ys)) % q for t in range(dom.d)) or trivial(ys, con.c):
                        return False
            elif isinstance(con, (PolynomialRule, MonomialRule)):
                xs = con.sample(rng)
                if xs is None: continue
                ys = [f(x) for x in xs]
                if not con.holds(ys): return False
            elif isinstance(con, SampledConstraint):
                xs = con.sample(rng); ys = [f(x) for x in xs]
                if not con.holds(ys): return False
            else:
                a, b = dom.sample(rng), dom.sample(rng)
                if a == b: continue
                if con.bad(a, b) != con.bad(f(a), f(b)): return False
    return True

def preserves_domain(f, dom, rng, trials=300):
    if dom.kind == "group": return True
    if dom.kind == "box":
        return all(dom.contains(f((x, y))) for x in range(dom.n) for y in range(dom.n))
    return all(dom.contains(f(x)) for x in (dom.lo, dom.hi)) and \
        all(dom.contains(f(dom.sample(rng))) for _ in range(trials))

def analyse(name, dom, cons, seed=0):
    rng = random.Random(seed); rows = []
    for nm, f in candidates(dom).items():
        pc = preserves_constraint(f, cons, dom, rng); pd = preserves_domain(f, dom, rng)
        rows.append(dict(map=nm, constraint=pc, domain=pd))
    gap = [r["map"] for r in rows if r["constraint"] and not r["domain"]]
    problem_syms = [r["map"] for r in rows if r["constraint"] and r["domain"]]
    linear = all(isinstance(c, LinearPattern) and c.mod is None for c in cons)
    if not gap:
        rule, move = "R1", "no gap: use orbit languages of the problem's own symmetries"
        cut = ""
    elif dom.kind == "interval" and linear:
        rule, move = "R2", "quotient Z -> Z_M (lifting lemma: integer solutions stay solutions mod M)"
        sums = sorted({sum(c.c) for c in cons})
        cut = "preimage (every modular solution is nontrivial when M does not divide " + str(sums) + ")" \
            if all(s != 0 for s in sums) else "window of N <= M consecutive residues (coefficient sum 0, injectivity needed)"
    else:
        rule, move, cut = "R3", "gap found, no move implemented for this domain or constraint type", ""
    return dict(problem=name, domain=repr(dom), constraints="; ".join(map(repr, cons)),
                problem_symmetries=", ".join(problem_syms) or "none", constraint_only_symmetries=", ".join(gap) or "none",
                rule=rule, move=move, cut_back=cut), rows

# ------------------------------------------------------------------ generic execution of R2
def modular_violation(T, M, cons):
    """True if the residue set T (sorted list) contains a nontrivial solution of some pattern mod M."""
    import numpy as np
    if not T: return False
    arr = np.array(T); member = np.zeros(M, bool); member[arr] = True
    for con in cons:
        c = con.c; k = len(c); j = next(i for i in range(k) if math.gcd(abs(c[i]), M) == 1)
        inv = pow(c[j] % M, -1, M)
        others = [i for i in range(k) if i != j]
        grids = np.meshgrid(*([arr] * (k - 1)), indexing="ij")
        X = [g.ravel() for g in grids]
        s = np.zeros_like(X[0])
        for gi, i in enumerate(others): s = (s + c[i] * X[gi]) % M
        xj = (-s * inv) % M
        ok = member[xj]
        if not ok.any(): continue
        cols = [None] * k
        for gi, i in enumerate(others): cols[i] = X[gi][ok]
        cols[j] = xj[ok]
        V = np.stack(cols, 1)
        for row in V:
            if not trivial(list(row), c): return True
    return False

def orbits_affine(M, u, t):
    seen = [False] * M; out = []
    for s in range(M):
        if seen[s]: continue
        o = []; x = s
        while not seen[x]: seen[x] = True; o.append(x); x = (u * x + t) % M
        out.append(o)
    return out

def union_search(M, orbits, cons, weight, budget, t_end):
    """Largest weight union of orbits with no nontrivial solution mod M (branch and bound)."""
    good = [o for o in orbits if not modular_violation(sorted(o), M, cons)]
    W = [sum(weight[x] for x in o) for o in good]
    order = sorted(range(len(good)), key=lambda i: -W[i]); good = [good[i] for i in order]; W = [W[i] for i in order]
    suffix = [0] * (len(good) + 1)
    for i in range(len(good) - 1, -1, -1): suffix[i] = suffix[i + 1] + W[i]
    best = [0, []]; nodes = 0
    def rec(i, chosen, pts, wt):
        nonlocal nodes; nodes += 1
        if wt > best[0]: best[0], best[1] = wt, list(pts)
        if nodes > budget or time.perf_counter() > t_end: return
        for j in range(i, len(good)):
            if wt + suffix[j] <= best[0]: return
            new = sorted(pts + good[j])
            if modular_violation(new, M, cons): continue
            rec(j + 1, chosen + [j], new, wt + W[j])
            if nodes > budget: return
    rec(0, [], [], 0)
    return best[1]

def valid_in_Z(S, cons):
    S = sorted(S); member = set(S)
    for con in cons:
        c = con.c; k = len(c); j = next(i for i in range(k) if abs(c[i]) == 1)
        for xs in itertools.product(S, repeat=k - 1):
            full = list(xs); s = sum(c[i] * x for i, x in zip([i for i in range(k) if i != j], full))
            xj = -s * c[j]
            if xj in member:
                tup = full[:j] + [xj] + full[j:]
                if not trivial(tup, c): return False
    return True

def execute_R2(dom, cons, t_cap, budget=3000):
    """Maximise |S| in the interval using the quotient move. Returns the best set found and its source."""
    import numpy as np
    N = dom.hi - dom.lo + 1; t0 = time.perf_counter(); best = ([], None)
    sums = [sum(c.c) for c in cons]
    preimage = all(s != 0 for s in sums)
    Ms = range(2, N + 1) if preimage else range(N, 2 * N + 2)
    for M in Ms:
        if time.perf_counter() - t0 > t_cap: break
        trans_ok = all(s % M == 0 for s in sums)
        if preimage and any(s % M == 0 for s in sums): continue
        counts = np.zeros(M, int)
        for x in range(dom.lo, dom.hi + 1): counts[x % M] += 1
        weight = counts if preimage else np.ones(M, int)
        maps = [(u, 0) for u in range(1, M) if math.gcd(u, M) == 1]
        if trans_ok: maps += [(u, 1) for u in range(1, M) if math.gcd(u, M) == 1 and math.gcd(u - 1, M) != 1]
        seen = set()
        for u, t in maps:
            if time.perf_counter() - t0 > t_cap: break
            orb = orbits_affine(M, u, t); key = frozenset(frozenset(o) for o in orb)
            if key in seen or len(orb) > 200: continue
            seen.add(key)
            T = union_search(M, orb, cons, weight, budget, t0 + t_cap)
            if not T: continue
            if preimage:
                for v in [w for w in range(1, M) if math.gcd(w, M) == 1]:
                    R = {(v * r) % M for r in T}
                    S = [x for x in range(dom.lo, dom.hi + 1) if x % M in R]
                    if len(S) > len(best[0]) and valid_in_Z(S, cons):
                        best = (S, dict(M=M, map=[u, t], residues=sorted(R), cut="preimage"))
            else:
                for v in [w for w in range(1, M) if math.gcd(w, M) == 1]:
                    R = sorted((v * r) % M for r in T); member = np.zeros(2 * M, int)
                    for r in R: member[r] = member[r + M] = 1
                    pre = np.concatenate([[0], np.cumsum(member)])
                    cnt = pre[N:N + M] - pre[:M]
                    for a in np.flatnonzero(cnt > len(best[0])):
                        a = int(a); S = [dom.lo + (r - a) for r in range(a, a + N) if member[r]]
                        if valid_in_Z(S, cons):
                            best = (S, dict(M=M, map=[u, t], cut="window", shift=a, multiplier=v)); break
    return best

# ------------------------------------------------------------------ main
def specs():
    def hamming(d):
        return CayleyRelation(f"Hamming distance < {d}", lambda a, b: 0 < sum(x != y for x, y in zip(a, b)) < d)
    def oddcycle(q):
        n = (q - 1) // 2
        return CayleyRelation(f"strong-product conflict in C{q}-complement",
                              lambda a, b: a != b and not any(((x - y) % q) in (n, q - n) for x, y in zip(a, b)))
    return [
        ("Golomb ruler / Sidon set, interval [0, 50]", Interval(0, 50), [LinearPattern([1, 1, -1, -1])]),
        ("No 3-term progression, interval [1, 50]", Interval(1, 50), [LinearPattern([1, 1, -2])]),
        ("Sum-free set, interval [1, 50]", Interval(1, 50), [LinearPattern([1, 1, -1])]),
        ("Cap set, AG(4,3)", Group(3, 4), [LinearPattern([1, 1, 1], mod=3)]),
        ("Binary code n=8, d=3", Group(2, 8), [hamming(3)]),
        ("Odd-cycle power C7-complement^4", Group(7, 4), [oddcycle(7)]),
    ]

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    reports, detail = [], []
    for name, dom, cons in specs():
        rep, rows = analyse(name, dom, cons); reports.append(rep)
        for r in rows: detail.append(dict(problem=name, **r))
        print(rep, flush=True)
    for fn, data in (("N_invariance_gap.csv", reports), ("N_symmetry_tests.csv", detail)):
        with open(os.path.join(OUT, fn), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    # execute R2 on the two interval problems not used to design it
    ref = {}
    if os.path.exists(os.path.join(OUT, "N_r3_exact.txt")):
        for line in open(os.path.join(OUT, "N_r3_exact.txt")):
            a, b = line.split(); ref[int(a)] = int(b)
    rows = []
    for label, cons, Ns, reference in (
            ("sum-free", [LinearPattern([1, 1, -1])], (20, 40, 60, 100, 200), lambda N: (N + 1) // 2),
            ("no 3-term progression", [LinearPattern([1, 1, -2])], (20, 30, 40, 50, 60), lambda N: ref.get(N))):
        for N in Ns:
            dom = Interval(1, N); rep, _ = analyse(label, dom, cons)
            t0 = time.perf_counter(); S, src = execute_R2(dom, cons, T)
            row = dict(problem=label, N=N, rule=rep["rule"], cut_back=rep["cut_back"].split(" ")[0],
                       found=len(S), optimum=reference(N), optimal=(len(S) == reference(N)) if reference(N) else None,
                       verified=valid_in_Z(S, cons), seconds=round(time.perf_counter() - t0, 1),
                       source=json.dumps(src), set=json.dumps(S))
            print({k: row[k] for k in ("problem", "N", "found", "optimum", "optimal", "verified", "seconds")}, src, flush=True)
            rows.append(row)
    with open(os.path.join(OUT, "N_quotient_execution.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
