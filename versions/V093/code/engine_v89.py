"""
V89 engine (frozen 13 December 2026 before any run). Changes from the V87 engine, nothing else:
 (a) orbit stage = EXACT solve of each symmetry-reduced problem (HiGHS, one variable per orbit), coarsest family first,
     time per family = remaining stage time / families left;
 (b) languages in huge groups (closure >= 5000): instead of random elements, keep SEMIREGULAR elements only
     (every element moved, all cycles the same length) found among 3000 product-replacement random group elements;
     distinct orbit partitions, at most 24, coarsest first. Small groups: all 1- and 2-generated subgroups (unchanged).
Stages and time: direct T/3, orbits T/3, repair T/3 (direct T/2, repair T/2 if no family). T = 25 s.
Run on the nine V87 problems plus rectangle-free 10 and 13. Compared with the V87 engine and CP-SAT values recorded in V87,
and with V86/V87 engine values for rectangle-free (27 and 36).
Usage: python -B engine_v89.py OUT
"""
import sys, os, json, time, random, itertools, zlib
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generic as G, run_v87 as R, v78_engine as V8, v79_engine as E9

def reduced_solve(P, orb, tl):
    col = [0] * P.N
    for j, o in enumerate(orb):
        for e in o: col[e] = j
    rows, cols, vals, ub = [], [], [], []
    for k, c in enumerate(P.configs):
        coef = {}
        for e in c: coef[col[e]] = coef.get(col[e], 0) + 1
        for j, v in coef.items(): rows.append(k); cols.append(j); vals.append(v)
        ub.append(len(c) - 1)
    A = csr_matrix((vals, (rows, cols)), shape=(len(P.configs), len(orb)))
    r = milp(-np.array([len(o) for o in orb], float), constraints=[LinearConstraint(A, -np.inf, np.array(ub, float))],
             integrality=np.ones(len(orb)), bounds=Bounds(0, 1), options=dict(time_limit=max(0.2, tl), mip_rel_gap=0))
    if r.x is None: return [], False
    x = np.round(r.x).astype(int)
    return [e for j, o in enumerate(orb) if x[j] for e in o], r.status == 0

def cycles(p):
    seen, out = [False] * len(p), []
    for i in range(len(p)):
        if not seen[i]:
            c, j = [], i
            while not seen[j]: seen[j] = True; c.append(j); j = p[j]
            out.append(c)
    return out

def semiregular_languages(P, gens, rng, samples=3000, cap=24):
    N = P.N; L = list(gens) * max(1, 10 // max(1, len(gens)) + 1); L = L[:max(10, len(gens))]
    comp = lambda a, b: tuple(a[b[i]] for i in range(N))
    seen, langs = set(), []
    for t in range(samples + 100):
        i, j = rng.sample(range(len(L)), 2)
        L[i] = comp(L[i], L[j]) if rng.random() < 0.5 else comp(L[j], L[i])
        if t < 100: continue
        cyc = cycles(L[i]); lens = {len(c) for c in cyc}
        if len(lens) == 1 and 1 not in lens:
            key = tuple(sorted(tuple(sorted(c)) for c in cyc))
            if key not in seen: seen.add(key); langs.append([sorted(c) for c in cyc])
    langs.sort(key=len)
    return langs[:cap]

def languages(P, gens, rng):
    if not gens: return [], "none"
    Gs = V8.close_group(gens, P.N, cap=5000)
    if len(Gs) < 5000: return sorted(R.languages_v87(P, gens, rng), key=len), "all small subgroups"
    return semiregular_languages(P, gens, rng), "semiregular"

def engine(P, T=25.0, seed=0):
    clock = V8.Clock(T); log = []; trace = []
    rng_for = lambda name: random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))
    t0 = time.perf_counter(); gens, order = G.symmetry(P); langs, rule = languages(P, gens, rng_for("languages"))
    setup = time.perf_counter() - t0; slot = (T - setup) / (3 if langs else 2)
    best, _ = V8.direct(P, slot, (), log, clock); trace.append(dict(stage="direct", value=len(best)))
    solved = proved = 0
    if langs:
        b0 = len(best); end = time.perf_counter() + slot
        for k, orb in enumerate(langs):
            left = end - time.perf_counter()
            if left <= 0.2: break
            S, pr = reduced_solve(P, orb, left / (len(langs) - k)); solved += 1; proved += pr
            if len(S) > len(best) and P.valid(S): best = S
        trace.append(dict(stage="orbits.exact", value=len(best), gain=len(best) - b0))
    b0 = len(best); best = E9.repair(P, best, time.perf_counter() + slot, log, clock, rng_for("repair.local"))
    trace.append(dict(stage="repair", value=len(best), gain=len(best) - b0))
    return best, dict(group_order=order, rule=rule, languages=len(langs), solved=solved, proved=proved,
                      setup_s=round(setup, 1), trace=trace)

CASES = [(mk.__name__, mk) for _, mk in R.PROBLEMS] + [("rect10", lambda: G.rect(10)), ("rect13", lambda: G.rect(13))]
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    v87 = {json.loads(l)["problem"]: json.loads(l) for l in open("/home/claude/v87save/V87/results/v87.jsonl")}
    old = {"rectangle-free n=10": (27, None), "rectangle-free n=13": (36, None)}
    for name, mk in CASES:
        P = mk(); S, info = engine(P)
        prev = v87.get(P.name); row = dict(problem=P.name, v89=len(S), valid=P.valid(S),
            v87_engine=prev["engine"] if prev else {"rect10": 27, "rect13": 36}[name], cpsat_v87=prev["cpsat"] if prev else None, **info)
        json.dump(sorted(S), open(os.path.join(out, f"v89_{name}.json"), "w"))
        open(os.path.join(out, "v89.jsonl"), "a").write(json.dumps(row) + "\n")
        print({k: row[k] for k in ("problem", "v89", "v87_engine", "cpsat_v87", "valid", "rule", "languages", "solved", "proved", "setup_s")},
              [(t["stage"], t["value"]) for t in info["trace"]], flush=True)
