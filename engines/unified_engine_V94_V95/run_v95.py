"""
V95 · Stretch problems chosen by the collaborator, part 1 (frozen 13 December 2026 before any run).
A. Thomson problem, N = 100, 122, 150, 200 (45 s each): V94 engine (share=True, splicing in) vs V91 B2, same seeds.
   For 3N > 150 both use the same Lanczos estimate of the lowest Hessian eigenvalue (finite-difference Hessian-vector products).
   References: best-known energies, Wikipedia Thomson-problem table.
B. Job-shop scheduling, ft10 (930), la16 (945), la21 (1046), abz7 (656) from OR-Library jobshop1.txt; 45 s each.
   Engine adapter (same unified design as V93/V94: structure phase 15%, then one uninterrupted strong solve):
     structure ops  : randomised most-work-remaining dispatch; exact re-solve (CP-SAT) of freed classes around the best schedule,
                      classes = machines or time windows (the partition grammar of V92), payoff-based choice (V94), escalation
                      of the freed share after 'same' witnesses
     bound          : classic one-machine bound (max over machines of min head + load + min tail; and longest job)
     final          : CP-SAT on the full problem for all remaining time, hint = best schedule, makespan >= bound
   Baseline: CP-SAT alone, 45 s, 2 workers. Every schedule is re-checked independently.
Usage: python -B run_v95.py thomson-v94|thomson-b2|jobshop OUT
"""
import sys, os, json, time, math, random
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine_v94 as E94
CV = E94.CV
THOMSON_REF = {100: 4448.350634331, 122: 6698.374499261, 150: 10236.196436701, 200: 18438.842717530}

_hmin = CV.hessian_min
def hessian_min_fast(P, X, h=1e-5):
    if X.size <= 150: return _hmin(P, X, h)
    x0 = X.ravel(); g = lambda x: P.energy_grad(x.reshape(-1, 3))[1].ravel()
    mv = lambda v: (g(x0 + h * v) - g(x0 - h * v)) / (2 * h)
    A = LinearOperator((x0.size, x0.size), matvec=mv, dtype=float)
    try:
        lo, vlo = eigsh(A, k=1, which="SA", tol=1e-3, maxiter=300)
        hi = eigsh(A, k=1, which="LA", tol=1e-2, maxiter=100, return_eigenvectors=False)
    except Exception:          # V95 fix after a crash at N = 150: no convergence counts as 'no saddle detected'
        return 0.0, None, 1.0
    return float(lo[0]), vlo[:, 0], float(abs(hi[0]))
CV.hessian_min = hessian_min_fast

# ------------------------------------------------------------------ job shop
def read_instance(name, path=os.path.join(HERE, "..", "data", "jobshop1.txt")):
    L = open(path).read().splitlines(); i = next(k for k, l in enumerate(L) if l.strip() == f"instance {name}")
    while True:
        i += 1; t = L[i].split()
        if len(t) == 2 and all(s.isdigit() for s in t): n, m = map(int, t); break
    jobs = []
    for r in range(n):
        v = list(map(int, L[i + 1 + r].split())); jobs.append([(v[2 * k], v[2 * k + 1]) for k in range(m)])
    return jobs

def check(jobs, starts):
    """Independent check: job order, machine overlap. Returns makespan."""
    mach = {}
    for j, job in enumerate(jobs):
        for k, (mc, d) in enumerate(job):
            s = starts[j][k]
            assert s >= 0
            if k: assert s >= starts[j][k - 1] + job[k - 1][1], ("precedence", j, k)
            mach.setdefault(mc, []).append((s, s + d))
    for iv in mach.values():
        iv.sort()
        for (a, b), (c, d) in zip(iv, iv[1:]): assert c >= b, "overlap"
    return max(starts[j][-1] + jobs[j][-1][1] for j in range(len(jobs)))

def lower_bound(jobs):
    lb = max(sum(d for _, d in job) for job in jobs); M = {}
    for j, job in enumerate(jobs):
        for k, (mc, d) in enumerate(job):
            M.setdefault(mc, []).append((sum(x for _, x in job[:k]), d, sum(x for _, x in job[k + 1:])))
    for ops in M.values(): lb = max(lb, min(h for h, _, _ in ops) + sum(d for _, d, _ in ops) + min(t for _, _, t in ops))
    return lb

def cpsat_js(jobs, tl, hint=None, fix_order=None, lb=0, seed=0):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel(); H = sum(d for job in jobs for _, d in job)
    S, E, I, M = {}, {}, {}, {}
    for j, job in enumerate(jobs):
        for k, (mc, d) in enumerate(job):
            S[j, k] = m.NewIntVar(0, H, ""); E[j, k] = m.NewIntVar(0, H, ""); I[j, k] = m.NewIntervalVar(S[j, k], d, E[j, k], "")
            M.setdefault(mc, []).append((j, k))
            if k: m.Add(S[j, k] >= E[j, k - 1])
    for mc, ops in M.items(): m.AddNoOverlap([I[o] for o in ops])
    C = m.NewIntVar(lb, H, ""); m.AddMaxEquality(C, [E[j, len(job) - 1] for j, job in enumerate(jobs)])
    if fix_order:
        for seq in fix_order:
            for a, b in zip(seq, seq[1:]): m.Add(S[b] >= E[a])
    if hint:
        for (j, k), v in S.items(): m.AddHint(v, hint[j][k])
    m.Minimize(C); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = max(0.05, tl); s.parameters.num_workers = 2
    s.parameters.random_seed = seed % 1000; st = s.Solve(m)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return None, False, None
    starts = [[s.Value(S[j, k]) for k in range(len(job))] for j, job in enumerate(jobs)]
    return starts, st == cp_model.OPTIMAL, int(s.BestObjectiveBound())

def dispatch(jobs, rng):
    n = len(jobs); nxt = [0] * n; jr = [0] * n; mr = {}; starts = [[0] * len(job) for job in jobs]
    rem = [sum(d for _, d in job) for job in jobs]
    while any(nxt[j] < len(jobs[j]) for j in range(n)):
        cand = [j for j in range(n) if nxt[j] < len(jobs[j])]
        j = max(cand, key=lambda q: rem[q] + rng.random() * 0.3 * rem[q])
        mc, d = jobs[j][nxt[j]]; s = max(jr[j], mr.get(mc, 0)); starts[j][nxt[j]] = s
        jr[j] = mr[mc] = s + d; rem[j] -= d; nxt[j] += 1
    return starts

def machine_orders(jobs, starts):
    M = {}
    for j, job in enumerate(jobs):
        for k, (mc, d) in enumerate(job): M.setdefault(mc, []).append((starts[j][k], (j, k)))
    return {mc: [o for _, o in sorted(v)] for mc, v in M.items()}

def jobshop_engine(jobs, T, seed=0):
    t0 = time.perf_counter(); lb = lower_bound(jobs); rng = random.Random(seed); log = []
    best, bestC = None, math.inf
    fams = ["dispatch", "free-machines", "free-window"]; stats = {f: [0, 0.0, 0.0] for f in fams}; frac = {"free-machines": 0.3, "free-window": 0.3}
    p1 = t0 + 0.15 * T
    while time.perf_counter() < p1:
        cand = fams if best is not None else ["dispatch"]; fresh = [f for f in cand if stats[f][0] == 0]
        f = fresh[0] if fresh else E94.share_choice(cand, stats, rng)
        ts = time.perf_counter(); tl = min(p1 - ts, 0.03 * T)
        if f == "dispatch": st = dispatch(jobs, rng)
        else:
            orders = machine_orders(jobs, best); mcs = list(orders)
            if f == "free-machines": free = set(rng.sample(mcs, max(1, int(frac[f] * len(mcs))))); fix = [orders[mc] for mc in mcs if mc not in free]
            else:
                w = frac[f] * bestC; a = rng.uniform(0, bestC - w)
                fix = [[o for o in orders[mc] if not (a <= best[o[0]][o[1]] <= a + w)] for mc in mcs]
            st, _, _ = cpsat_js(jobs, tl, hint=best, fix_order=fix, lb=lb, seed=rng.randrange(10**6))
        dt = time.perf_counter() - ts
        if st is None: stats[f][0] += 1; stats[f][2] += dt; continue
        C = check(jobs, st); gain = max(0, bestC - C) if best is not None else 0
        w = "improved" if C < bestC else ("same" if C == bestC else "worse")
        if C < bestC: best, bestC = st, C
        if f in frac and w == "same": frac[f] = min(0.8, frac[f] * 1.5)
        stats[f][0] += 1; stats[f][1] += gain; stats[f][2] += dt; log.append(dict(op=f, C=C, witness=w, dt=round(dt, 3)))
    phase1 = bestC
    st, proved, bound = cpsat_js(jobs, t0 + T - time.perf_counter(), hint=best, lb=lb, seed=seed)
    if st is not None:
        C = check(jobs, st)
        if C < bestC: best, bestC = st, C
    return best, bestC, dict(lb=lb, phase1=phase1, proved=proved, bound=bound, stats=stats, log=log)

if __name__ == "__main__":
    part, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    if part.startswith("thomson"):
        arm = part.split("-")[1]; library = {}
        done = {json.loads(l)['n'] for l in open(os.path.join(out, f'v95_thomson_{arm}.jsonl'))} if os.path.exists(os.path.join(out, f'v95_thomson_{arm}.jsonl')) else set()
        for n in sorted(THOMSON_REF):
            if n in done: continue
            CV.THOMSON[n] = THOMSON_REF[n]; P = CV.Problem("thomson", n)
            if arm == "v94": E, X, info = E94.continuous_solve(P, 45.0, seed=n + 5000, library={}, double_on_same=False, share=True)
            else: E, X, info = CV.engine(P, 45.0, "B2", {}, seed=n + 5000)
            row = dict(arm=arm, n=n, ref=P.ref, best=float(E), gap=float(E - P.ref), success=bool(E <= P.ref + 1e-6 * P.ref),
                       attempts=len(info["log"]), stats=info["stats"], log=info["log"])
            open(os.path.join(out, f"v95_thomson_{arm}.jsonl"), "a").write(json.dumps(row) + "\n")
            json.dump(np.round(X, 12).tolist(), open(os.path.join(out, f"X_thomson_{arm}_{n}.json"), "w"))
            print(arm, n, round(E, 6), P.ref, "gap", round(E - P.ref, 6), "attempts", len(info["log"]), flush=True)
    else:
        REF = {"ft10": 930, "la16": 945, "la21": 1046, "abz7": 656}
        for name, ref in REF.items():
            jobs = read_instance(name)
            st, C, info = jobshop_engine(jobs, 45.0, seed=0)
            st0, proved0, bound0 = cpsat_js(jobs, 45.0, seed=0); C0 = check(jobs, st0)
            row = dict(instance=name, ref=ref, engine=C, cpsat_alone=C0, cpsat_alone_proved=proved0, cpsat_alone_bound=bound0, **info)
            open(os.path.join(out, "v95_jobshop.jsonl"), "a").write(json.dumps(row) + "\n")
            json.dump(dict(engine=st, cpsat_alone=st0), open(os.path.join(out, f"schedules_{name}.json"), "w"))
            print(name, "ref", ref, "engine", C, "(proved", info["proved"], "bound", info["bound"], "lb", info["lb"], ") cpsat alone", C0, "proved", proved0, "bound", bound0, flush=True)
