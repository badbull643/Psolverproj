"""
V94 (adds share_choice; otherwise V93) · V93 · Time flows to what works; structure feeds the strongest operation (frozen 13 December 2026 before evaluation).
Fixes from the V92 diagnosis:
 Subset problems
  1. Structure phase (15% of T): the V92 loop restricted to the cheap families (everything except full CP-SAT):
     search, repair, exact solves over symmetric / residue-class families (certificates), neighbourhood solves.
  2. Window bounds (at most 10% of T): if elements carry integer labels of dimension 1 or 2, every interval / k x k box W
     gives the valid cut |S cap W| <= f(W), f(W) = exact maximum on the configurations inside W (V85 generalised).
     Windows with the same configuration pattern (translated) are solved once. Sizes grow k = 2, 3, ... while time allows.
  3. One uninterrupted CP-SAT run on the full problem for all remaining time, with the best answer as hint and all cuts.
 Continuous problems
  The V91 B2 loop is the core (relax, symmetric, break, perturb, grow; witnesses with escalation). Cut-and-splice opens only
  after 10 attempts without improvement. One random stream per operation.
"""
import sys, os, time, math, random, itertools, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import engine_v92 as V
G, R, CV, V8, E9 = V.G, V.R, V.CV, V.V8, V.E9

def cpsat_full(P, tl, hint=None, cuts=(), seed=0):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel(); x = [m.NewBoolVar("") for _ in range(P.N)]
    for c in P.configs:
        if len(c) == 2: m.AddBoolOr([x[c[0]].Not(), x[c[1]].Not()])
        else: m.Add(sum(x[i] for i in c) <= len(c) - 1)
    for W, b in cuts: m.Add(sum(x[i] for i in W) <= b)
    if hint:
        hs = set(hint)
        for i in range(P.N): m.AddHint(x[i], 1 if i in hs else 0)
    m.Maximize(sum(x)); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = max(0.05, tl)
    s.parameters.num_workers = 2; s.parameters.random_seed = seed % 1000; st = s.Solve(m)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return None, False, None
    return [i for i in range(P.N) if s.Value(x[i])], st == cp_model.OPTIMAL, int(s.BestObjectiveBound())

def window_cuts(P, labels, t_budget):
    """Valid cuts |S cap W| <= f(W) from intervals (d=1) or k x k boxes (d=2) of the labels."""
    if not labels or len(labels[0]) > 2: return [], {}
    t_end = time.perf_counter() + t_budget; d = len(labels[0]); pos = {tuple(v): i for i, v in enumerate(labels)}
    lo = [min(v[j] for v in labels) for j in range(d)]; hi = [max(v[j] for v in labels) for j in range(d)]
    cuts, solved, k = [], {}, 2
    while time.perf_counter() < t_end and k <= max(h - l + 1 for l, h in zip(lo, hi)) - 1:
        corners = itertools.product(*[range(l, h - k + 2) for l, h in zip(lo, hi)])
        for c in corners:
            if time.perf_counter() > t_end: break
            W = [pos[t] for t in itertools.product(*[range(a, a + k) for a in c]) if t in pos]
            if len(W) < 2: continue
            Ws = set(W)
            inside = [cf for e in W for cf in (P.configs[q] for q in P.inc[e]) if all(y in Ws for y in cf)]
            if not inside: continue
            rel = lambda e: tuple(labels[e][j] - c[j] for j in range(d))
            sig = (k, tuple(sorted(set(tuple(sorted(rel(e) for e in cf)) for cf in inside))))
            if sig not in solved:
                sub = G.Problem("window", len(W), [tuple(W.index(e) for e in cf) for cf in set(inside)])
                S, proved = V.cpsat(sub, max(0.05, min(2.0, t_end - time.perf_counter())))
                solved[sig] = len(S) if (S is not None and proved) else None
            if solved[sig] is not None and solved[sig] < len(W): cuts.append((W, solved[sig]))
        k += 1
    return cuts, dict(window_sizes=k - 1, distinct_windows=len(solved), cuts=len(cuts))

def subset_solve(adapter, T, seed=0):
    t0 = time.perf_counter(); P = adapter.P; setup = adapter.setup(seed); fams = [f for f in adapter.generate() if not (f[1] == "all" and f[2] == "cpsat")]
    ctx = dict(best=[], second=None, closed=set(), tried_union={}, frac={}); stats = {f: [0, 0.0, 0.0] for f in fams}
    rngs = {f: V.rng_for(seed, "/".join(f)) for f in fams}; log = []; same_run = {}
    prio = {("empty", "all", "dfs", "none"): 0, ("empty", "all", "dfs", "repair"): 1, ("best", "all", "none", "repair"): 2,
            ("empty", "union", "cpsat", "none"): 3, ("empty", "union", "cpsat", "repair"): 4}
    p1_end = t0 + 0.15 * T
    while time.perf_counter() < p1_end - 0.05:
        left = p1_end - time.perf_counter()
        live = [f for f in fams if not (f[1] == "union" and len(ctx["closed"]) + len(ctx["tried_union"].get(f[2], set())) >= len(adapter.parts))
                and not (f[0] in ("best", "pair") and not ctx["best"]) and not (f[0] == "pair" and ctx["second"] is None) and same_run.get(f, 0) < 4]
        if not live: break
        fresh = sorted([f for f in live if stats[f][0] == 0], key=lambda f: prio.get(f, 10))
        if fresh: fam = fresh[0]
        else:
            tot = sum(stats[f][0] for f in live)
            fam = max(live, key=lambda f: stats[f][1] / max(stats[f][2], 1e-2) + 0.3 * math.sqrt(math.log(tot + 1) / stats[f][0]))
        tl = min(left, max(0.2, 0.04 * T)); ts = time.perf_counter(); S, info = adapter.run(fam, ctx, tl, rngs[fam]); dt = time.perf_counter() - ts
        gain = 0
        if S is not None and P.valid(S):
            v, b = len(S), (len(ctx["best"]) if ctx["best"] else -1)
            if v > b: gain = v - max(b, 0); ctx["second"] = ctx["best"] or None; ctx["best"] = list(S); same_run[fam] = 0; w = "improved"
            else:
                if v == b and set(S) != set(ctx["best"]): ctx["second"] = list(S)
                w = "certified" if info.get("certified") else ("same" if v == b else "worse"); same_run[fam] = same_run.get(fam, 0) + 1
                if fam[1].startswith("free") and w == "same": ctx["frac"][fam] = min(0.8, ctx["frac"].get(fam, 0.2) * 1.5)
        else: w = info.get("witness", "invalid"); same_run[fam] = same_run.get(fam, 0) + 1
        stats[fam][0] += 1; stats[fam][1] += gain; stats[fam][2] += dt
        log.append(dict(op="/".join(fam), value=len(S) if S else None, witness=w, dt=round(dt, 3)))
    phase1 = len(ctx["best"])
    cuts, cinfo = window_cuts(P, adapter.labels, min(0.10 * T, max(0.0, t0 + 0.25 * T - time.perf_counter())))
    left = t0 + T - time.perf_counter()
    S, proved, bound = cpsat_full(P, left, hint=ctx["best"], cuts=cuts, seed=seed)
    final = ctx["best"]
    if S is not None and P.valid(S) and len(S) > len(final): final = S
    log.append(dict(op="final/cpsat+hint+cuts", value=len(S) if S else None, proved=proved, bound=bound))
    return final, dict(setup, phase1_value=phase1, closed=len(ctx["closed"]), proved=proved, bound=bound, **cinfo, log=log)

def continuous_solve(P, T, seed=0, library=None, double_on_same=True, allow_splice=True, share=False):
    # double_on_same=False: exploratory fix after V93 (faithful to V91 B2: no doubling of re-placed points after 'same basin')
    library = library or {}; t_end = time.perf_counter() + T
    fams = CV.detect_families(P, np.random.default_rng(seed)); untried = list(fams)
    OPS = ["relax", "symmetric", "break", "perturb", "grow", "splice"]
    rngs = {o: np.random.default_rng(seed * 7919 + zlib.crc32(o.encode())) for o in OPS}; prng = V.rng_for(seed, "families"); prng.shuffle(untried)
    best_E, best_X, archive, saddle, m_rep, pending, stuck, since = math.inf, None, [], None, 2, None, 0, 0
    stats = {o: [0, 0.0, 0.0] for o in OPS}; log = []
    def applicable(o):
        return {"relax": True, "symmetric": bool(fams), "break": saddle is not None, "perturb": best_X is not None,
                "grow": any(m < P.n for m in library), "splice": allow_splice and len(archive) >= 2 and (since >= 10 or share)}[o]
    while time.perf_counter() < t_end:
        if pending and applicable(pending): op = pending
        else:
            cand = [o for o in OPS if applicable(o)]; fresh = [o for o in cand if stats[o][0] == 0]
            if fresh: op = fresh[0]
            else:
                op = share_choice(cand, stats, prng) if share else max(cand, key=lambda o: stats[o][1] / max(stats[o][2], 1e-3) + 0.5 * math.sqrt(math.log(sum(stats[q][0] for q in cand) + 1) / stats[o][0]))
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
            i, j = r.choice(len(archive), 2, replace=False); res = CV.relax(P, V.cut_and_splice(P, archive[i][1], archive[j][1], r))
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
        if E < best_E - tol: since = 0
        else: since += 1
        if E < best_E: best_E, best_X = E, X
        if witness == "saddle": pending = "break"; stuck = 0
        elif witness == "stuck_minimum": stuck += 1; pending = "perturb" if stuck <= 3 else None
        elif witness == "improved": stuck = 0; m_rep = 2
        else:
            pending = None
            if double_on_same: m_rep = min(2 * m_rep, P.n)
        stats[op][0] += 1; stats[op][1] += gain; stats[op][2] += dt
        log.append(dict(op=op, E=round(float(E), 9), witness=witness, dt=round(dt, 3)))
    return best_E, best_X, dict(families=len(fams), stats=stats, log=log)


def share_choice(cand, stats, rng, c=0.15, eps=0.03):
    """V94 payoff-based time sharing: rates normalised by the best rate; small exploration bonus; an operation tried at
    least 3 times without any gain is chosen only with probability eps (witnesses can still request it)."""
    rate = {o: stats[o][1] / max(stats[o][2], 1e-3) for o in cand}; top = max(rate.values()) or 1.0
    tot = sum(stats[o][0] for o in cand)
    dead = [o for o in cand if stats[o][0] >= 3 and stats[o][1] == 0]; alive = [o for o in cand if o not in dead] or cand
    if dead and rng.random() < eps: return rng.choice(dead)
    return max(alive, key=lambda o: rate[o] / top + c * math.sqrt(math.log(tot + 1) / stats[o][0]))
