"""
V92 · One engine, everything in it (frozen 13 December 2026 before any evaluation run).

ONE loop for every problem. A problem type supplies typed primitive verbs (V26 grammar); the engine GENERATES the
operations as every well-typed composition  START -> RESTRICT -> SOLVE -> POST  and chooses among them by
  1. certificates   : a completed exact solve of a restricted family at or below the incumbent certifies that family and
                      every coarser family (V81-V83 containment) -> those are skipped;
  2. failure witness: specific witnesses name the next operation (saddle -> break); a witness whose operation keeps failing
                      escalates (larger neighbourhood) and then hands back to (3)            (V26, V76, V77, V91);
  3. payoff         : untried operation families first (cheapest first), then gain per second with an exploration bonus.
Every operation has its own random stream (V81). Every candidate is verified on the original problem before it is kept.

Subset problems (elements + forbidden configurations, optional integer labels):
  partitions : symmetry orbits (all small subgroups; semiregular AND random-element subgroups in huge groups) and residue
               classes of linear forms of the labels mod M (this is the quotient move: group by residue, restrict to unions)
  START  {empty, best, best+second}  RESTRICT {all, union-of-classes(pi), free-classes(pi) around best, free-random around best,
  disagreement of best and second}  SOLVE {CP-SAT exact, depth-first search, none}  POST {none, repair}
Continuous problems (points, energy, domain map):
  START {random, best, smaller-N best, best+other}  RESTRICT {none, k-fold rotation family}
  TRANSFORM {none, perturb strained points, break along unstable direction, cut-and-splice, grow}  SOLVE {relax}
The verbs are still ours (stated plainly); which compositions exist is generated.
"""
import sys, os, json, time, math, random, itertools, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generic as G, run_v87 as R, engine_v89 as E89, v78_engine as V8, v79_engine as E9
import continuous_v91 as CV

def rng_for(seed, name): return random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))

# ====================================================================== subset problems
def cpsat(P, tl, classes=None, fixed=None, hint=None, seed=0):
    """Exact solve. classes: restrict to unions of these classes (one variable per class). fixed: {element: 0/1}."""
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    if classes is not None:
        col = [0] * P.N
        for j, c in enumerate(classes):
            for e in c: col[e] = j
        y = [m.NewBoolVar("") for _ in classes]; val = lambda e: y[col[e]]
        for c in P.configs:
            coef = {}
            for e in c: coef[col[e]] = coef.get(col[e], 0) + 1
            m.Add(sum(v * y[j] for j, v in coef.items()) <= len(c) - 1)
        m.Maximize(sum(len(c) * y[j] for j, c in enumerate(classes)))
    else:
        x = [m.NewBoolVar("") for _ in range(P.N)]
        for c in P.configs:
            if len(c) == 2: m.AddBoolOr([x[c[0]].Not(), x[c[1]].Not()])
            else: m.Add(sum(x[i] for i in c) <= len(c) - 1)
        if fixed:
            for e, v in fixed.items(): m.Add(x[e] == v)
        if hint is not None:
            hs = set(hint)
            for i in range(P.N): m.AddHint(x[i], 1 if i in hs else 0)
        m.Maximize(sum(x))
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = max(0.05, tl); s.parameters.num_workers = 2
    s.parameters.random_seed = seed % 1000; st = s.Solve(m)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return None, False
    if classes is not None: S = [e for j, c in enumerate(classes) if s.Value(y[j]) for e in c]
    else: S = [i for i in range(P.N) if s.Value(x[i])]
    return S, st == cp_model.OPTIMAL

def residue_partitions(labels, rng, cap=80):
    if not labels: return []
    d = len(labels[0]); out = []
    for M in range(2, 14):
        forms = ([a for a in itertools.product(range(M), repeat=d) if any(a)] if d <= 2 else
                 [tuple(int(i == j) for i in range(d)) for j in range(d)] + [tuple(rng.randrange(M) for _ in range(d)) for _ in range(10)])
        for a in forms:
            out.append(lambda v, a=a, M=M: sum(x * y for x, y in zip(a, v)) % M)
        if d > 2 and M in (2, 3):
            for _ in range(15):
                a = tuple(rng.randrange(M) for _ in range(d)); b = tuple(rng.randrange(M) for _ in range(d))
                out.append(lambda v, a=a, b=b, M=M: (sum(x * y for x, y in zip(a, v)) % M, sum(x * y for x, y in zip(b, v)) % M))
    parts, seen = [], set()
    for f in out:
        cls = {}
        for i, v in enumerate(labels): cls.setdefault(f(v), []).append(i)
        p = sorted(cls.values())
        key = tuple(map(tuple, p))
        if 1 < len(p) < len(labels) and key not in seen: seen.add(key); parts.append(p)
    parts.sort(key=len)
    return parts[:cap]

class SubsetAdapter:
    def __init__(self, P, labels=None): self.P, self.labels = P, labels
    def setup(self, seed):
        P = self.P; gens, order = G.symmetry(P); r = rng_for(seed, "partitions")
        parts = []
        if gens:
            parts += E89.languages(P, gens, r)[0]
            Gs = V8.close_group(gens, P.N, cap=5000)
            if len(Gs) >= 5000: parts += R.V86_LANG(P, gens, r)                  # both selection rules in huge groups
        parts += residue_partitions(self.labels, r)
        seen, uniq = set(), []
        for p in parts:
            key = tuple(sorted(tuple(sorted(c)) for c in p))
            if key not in seen: seen.add(key); uniq.append([sorted(c) for c in p])
        uniq.sort(key=len); self.parts = uniq; self.group_order = order
        self.cls_of = [None] * len(uniq)
        return dict(group_order=order, partitions=len(uniq))
    def coarser(self, i, j):
        """Is partition j coarser than (or equal to) partition i? Then a certificate on i also closes j."""
        if self.cls_of[j] is None:
            m = {}
            for k, c in enumerate(self.parts[j]):
                for e in c: m[e] = k
            self.cls_of[j] = m
        m = self.cls_of[j]
        return all(len({m[e] for e in c}) == 1 for c in self.parts[i])
    def generate(self):
        """Every well-typed composition START -> RESTRICT -> SOLVE -> POST (partition chosen inside the family)."""
        fams = []
        for start, restrict, solve, post in itertools.product(["empty", "best", "pair"], ["all", "union", "free-classes", "free-random", "disagree"],
                                                              ["cpsat", "dfs", "none"], ["none", "repair"]):
            ok = ((start == "empty" and restrict in ("all", "union") and solve != "none") or
                  (start == "best" and restrict in ("free-classes", "free-random") and solve == "cpsat") or
                  (start == "best" and restrict == "all" and solve == "none" and post == "repair") or
                  (start == "pair" and restrict == "disagree" and solve == "cpsat"))
            if ok and not (restrict == "union" and not self.parts) and not (restrict == "free-classes" and not self.parts):
                fams.append((start, restrict, solve, post))
        return fams

    def run(self, fam, ctx, tl, rng):
        P = self.P; start, restrict, solve, post = fam; best = ctx["best"]; info = {}
        clock = V8.Clock(tl); t_end = time.perf_counter() + tl
        if restrict == "union":
            idx = next((i for i in range(len(self.parts)) if i not in ctx["closed"] and i not in ctx["tried_union"].get(solve, set())), None)
            if idx is None: return None, dict(witness="exhausted")
            ctx["tried_union"].setdefault(solve, set()).add(idx); orb = self.parts[idx]; info["partition"] = idx
            if solve == "cpsat":
                S, proved = cpsat(P, tl, classes=orb, seed=rng.randrange(10**6)); info["proved"] = proved
                if proved and S is not None and len(S) <= len(best):
                    closed = [j for j in range(len(self.parts)) if j not in ctx["closed"] and self.coarser(idx, j)]
                    ctx["closed"].update(closed); info["certified"] = len(closed)
            else:
                P.reset(); S = V8.max_search(P, orb, list(best), t_end, [], "dfs", clock)
        elif restrict == "all" and start == "empty":
            if solve == "cpsat": S, proved = cpsat(P, tl, hint=best or None, seed=rng.randrange(10**6)); info["proved"] = proved
            else: P.reset(); S, _ = V8.direct(P, tl, (), [], clock)
        elif restrict == "all":                                 # best -> repair
            S = list(best)
        elif restrict in ("free-classes", "free-random", "disagree"):
            if not best: return None, dict(witness="needs-incumbent")
            frac = ctx["frac"].get(fam, 0.2); B = set(best)
            if restrict == "free-random": free = set(rng.sample(range(P.N), max(1, int(frac * P.N))))
            elif restrict == "free-classes":
                orb = self.parts[rng.randrange(len(self.parts))]; free = set()
                order = list(range(len(orb))); rng.shuffle(order)
                for k in order:
                    if len(free) >= frac * P.N: break
                    free.update(orb[k])
            else:
                if ctx["second"] is None: return None, dict(witness="needs-pair")
                Sec = set(ctx["second"]); free = (B ^ Sec) | set(rng.sample(range(P.N), max(1, int(0.05 * P.N))))
            fixed = {e: int(e in B) for e in range(P.N) if e not in free}
            S, proved = cpsat(P, tl, fixed=fixed, hint=best, seed=rng.randrange(10**6)); info.update(proved=proved, free=len(free))
        else: return None, dict(witness="untyped")
        if S is None: return None, dict(info, witness="no-solution")
        if post == "repair" and S: P.reset(); S = E9.repair(P, list(S), t_end + 0.5, [], V8.Clock(tl + 0.5), rng)
        return S, info

    def value(self, S): return len(S)
    def valid(self, S): return self.P.valid(S)

def subset_solve(adapter, T, seed=0):
    t0 = time.perf_counter(); t_end = t0 + T; setup = adapter.setup(seed); fams = adapter.generate()
    ctx = dict(best=[], second=None, closed=set(), tried_union={}, frac={}); stats = {f: [0, 0.0, 0.0] for f in fams}
    rngs = {f: rng_for(seed, "/".join(f)) for f in fams}; log = []; same_run = {}
    # cheapest-first order for untried families
    prio = {("empty", "all", "dfs", "none"): 0, ("empty", "all", "dfs", "repair"): 1, ("best", "all", "none", "repair"): 2,
            ("empty", "union", "cpsat", "none"): 3, ("empty", "union", "cpsat", "repair"): 4}
    while time.perf_counter() < t_end - 0.05:
        left = t_end - time.perf_counter()
        live = [f for f in fams if not (f[1] == "union" and len(ctx["closed"]) + len(ctx["tried_union"].get(f[2], set())) >= len(adapter.parts))
                and not (f[0] in ("best", "pair") and not ctx["best"]) and not (f[0] == "pair" and ctx["second"] is None)
                and same_run.get(f, 0) < 4]
        if not live: same_run = {}; continue
        fresh = sorted([f for f in live if stats[f][0] == 0], key=lambda f: prio.get(f, 10))
        if fresh: fam = fresh[0]
        else:
            tot = sum(stats[f][0] for f in live)
            fam = max(live, key=lambda f: stats[f][1] / max(stats[f][2], 1e-2) + 0.3 * math.sqrt(math.log(tot + 1) / stats[f][0]))
        cap = {"union": 0.1, "all": 0.25}.get(fam[1], 0.1) if fam[2] == "cpsat" else 0.1
        tl = min(left, max(0.3, cap * T))
        ts = time.perf_counter(); S, info = adapter.run(fam, ctx, tl, rngs[fam]); dt = time.perf_counter() - ts
        gain = 0
        if S is not None and adapter.valid(S):
            v = adapter.value(S); b = adapter.value(ctx["best"]) if ctx["best"] else -1
            if v > b: gain = v - max(b, 0); ctx["second"] = ctx["best"] or None; ctx["best"] = list(S); same_run[fam] = 0; witness = "improved"
            else:
                if v == b and set(S) != set(ctx["best"]): ctx["second"] = list(S)
                witness = "certified" if info.get("certified") else ("same" if v == b else "worse")
                same_run[fam] = same_run.get(fam, 0) + 1
                if fam[1].startswith("free") and witness == "same": ctx["frac"][fam] = min(0.8, ctx["frac"].get(fam, 0.2) * 1.5)  # escalate
        else: witness = info.get("witness", "invalid"); same_run[fam] = same_run.get(fam, 0) + 1
        stats[fam][0] += 1; stats[fam][1] += gain; stats[fam][2] += dt
        log.append(dict(op="/".join(fam), value=adapter.value(S) if S else None, witness=witness, dt=round(dt, 3),
                        **{k: v for k, v in info.items() if k in ("partition", "proved", "certified", "free")}))
    return ctx["best"], dict(setup, families=len(fams), closed=len(ctx["closed"]), log=log,
                             stats={"/".join(f): v for f, v in stats.items() if v[0]})

# ====================================================================== continuous problems
def cut_and_splice(P, A, B, rng):
    n = P.n
    def randrot():
        q = rng.normal(size=4); q /= np.linalg.norm(q); a, b, c, d = q
        return np.array([[a*a+b*b-c*c-d*d, 2*(b*c-a*d), 2*(b*d+a*c)], [2*(b*c+a*d), a*a-b*b+c*c-d*d, 2*(c*d-a*b)], [2*(b*d-a*c), 2*(c*d+a*b), a*a-b*b-c*c+d*d]])
    ca = A.mean(0) if P.kind != "thomson" else 0; cb = B.mean(0) if P.kind != "thomson" else 0
    A2 = (A - ca) @ randrot().T; B2 = (B - cb) @ randrot().T; k = int(rng.integers(1, n))
    top = A2[np.argsort(-A2[:, 2])[:k]]; bot = B2[np.argsort(B2[:, 2])[:n - k]]
    return P.project(np.vstack([top, bot]))

def continuous_solve(P, T, seed=0, library=None):
    library = library or {}; t_end = time.perf_counter() + T
    fams = detect = CV.detect_families(P, np.random.default_rng(seed)); untried = list(fams)
    OPS = ["relax", "symmetric", "break", "perturb", "splice", "grow"]
    rngs = {o: np.random.default_rng(seed * 7919 + zlib.crc32(o.encode())) for o in OPS}; prng = rng_for(seed, "families"); prng.shuffle(untried)
    best_E, best_X, archive, saddle, m_rep, pending, stuck = math.inf, None, [], None, 2, None, 0
    stats = {o: [0, 0.0, 0.0] for o in OPS}; log = []
    def applicable(o):
        return {"relax": True, "symmetric": bool(fams), "break": saddle is not None, "perturb": best_X is not None,
                "splice": len(archive) >= 2, "grow": any(m < P.n for m in library)}[o]
    while time.perf_counter() < t_end:
        if pending and applicable(pending): op = pending
        else:
            cand = [o for o in OPS if applicable(o)]; fresh = [o for o in cand if stats[o][0] == 0]
            if fresh: op = fresh[0]
            else:
                tot = sum(stats[o][0] for o in cand)
                op = max(cand, key=lambda o: stats[o][1] / max(stats[o][2], 1e-3) + 0.5 * math.sqrt(math.log(tot + 1) / stats[o][0]))
        pending = None; r = rngs[op]; t0 = time.perf_counter()
        if op == "relax": res = CV.relax(P, P.project(P.random_start(r)))
        elif op == "symmetric":
            if not untried: untried = list(fams); prng.shuffle(untried)
            res = CV.symmetric_attempt(P, untried.pop(), r)
        elif op == "break":
            X, v = saddle; saddle = None; res = CV.relax(P, P.project(X + 0.2 * (1 if r.random() < 0.5 else -1) * v.reshape(-1, 3)))
        elif op == "perturb":
            X = best_X.copy(); idx = np.argsort(-P.point_energies(X))[:min(m_rep, P.n)]
            X[idx] = P.random_start(r, len(idx)) if P.kind == "thomson" else X.mean(0) + P.random_start(r, len(idx))
            res = CV.relax(P, P.project(X))
        elif op == "splice":
            i, j = r.choice(len(archive), 2, replace=False); res = CV.relax(P, cut_and_splice(P, archive[i][1], archive[j][1], r))
        else:
            m = max(k for k in library if k < P.n); X = library[m].copy()
            for _ in range(P.n - m):
                C = P.project(P.random_start(r, 64) if P.kind == "thomson" else X.mean(0) + 0.6 * P.random_start(r, 64))
                Es = [P.energy_grad(np.vstack([X, c[None]]))[0] for c in C]; X = np.vstack([X, C[int(np.argmin(Es))][None]])
            res = CV.relax(P, X)
        dt = time.perf_counter() - t0
        if res is None: stats[op][0] += 1; stats[op][2] += dt; log.append(dict(op=op, witness="invalid")); continue
        X, E = res; tol = 1e-7 * max(1, abs(E)); gain = max(0.0, best_E - E) if best_E < math.inf else 0.0
        lam, vec, scale = CV.hessian_min(P, X)
        if lam < -1e-3 * scale: witness = "saddle"; saddle = (X, vec)
        elif best_E < math.inf and abs(E - best_E) <= tol: witness = "same_basin"
        elif E < best_E - tol: witness = "improved"
        else: witness = "stuck_minimum"
        if witness != "saddle" and not any(abs(E - e) <= tol for e, _ in archive):
            archive.append((E, X)); archive.sort(key=lambda t: t[0]); archive = archive[:6]
        if E < best_E: best_E, best_X = E, X
        if witness == "saddle": pending = "break"; stuck = 0
        elif witness == "stuck_minimum":
            stuck += 1; pending = "perturb" if stuck <= 3 else None
        elif witness == "improved": stuck = 0; m_rep = 2
        else: pending = None; m_rep = min(2 * m_rep, P.n)
        stats[op][0] += 1; stats[op][1] += gain; stats[op][2] += dt
        log.append(dict(op=op, E=round(float(E), 9), witness=witness, dt=round(dt, 3)))
    return best_E, best_X, dict(families=len(fams), stats=stats, log=log)
