"""
Shape of a Problem - V77 design note checks (13 December 2026)

Usage:  python v77_design_checks.py PATH_TO_Tensor_Geometry_FOLDER [output_folder]
Needs numpy and scipy (part C only). Deterministic: fixed seeds, exact rational separation tests.

A. For every pair of ambiguous V76 questions, certify 'p=0 forces q=0' (equivalently 'q=1 forces p=1')
   by infeasibility, and find the smallest set of original data points that already blocks it.
   Kirchberger's theorem predicts at most d+2 = 4 points in the plane, i.e. at most 2 data points.
B. Compare all feasible answer patterns with those allowed by single and pairwise checks only,
   on the V76 cases and on two constructed configurations.
C. Rounding rung: generic {0,1/2}-Chvatal-Gomory cuts from anonymous exact-cover incidences,
   against parity consistency, the LP relaxation and plain exact search.
"""
import sys, os, json, csv, itertools, random, time
from fractions import Fraction
from collections import Counter, defaultdict
from pathlib import Path

TG = Path(sys.argv[1]); OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "outputs"); OUT.mkdir(exist_ok=True)
LOG = open(OUT / "run_log.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n")
def save(name, rows):
    with open(OUT / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def feasible(A, B):
    """Exact strict linear separation, B strictly on the upper side (logic as in the supplement's check.py)."""
    if not A or not B: return True
    for s in (-1, 1):
        l = h = None; ok = True
        for x, y in A:
            for u, v in B:
                if y == v:
                    if (u - x) * s <= 0: ok = False; break
                else:
                    r = Fraction((x - u) * s, v - y)
                    if v > y: l = r if l is None else max(l, r)
                    else: h = r if h is None else min(h, r)
                    if l is not None and h is not None and l >= h: ok = False; break
            if not ok: break
        if ok: return True
    return False

I = json.loads((TG / "data/inputs.json").read_text())
qs = defaultdict(list)
for r in csv.DictReader(open(TG / "questions.csv")): qs[r["case"]].append((int(r["x"]), int(r["y"])))
def case_data(case):
    X, m, Y = I[case]
    return [tuple(x) for x, w in zip(X, Y) if w == 1], [tuple(x) for x, w in zip(X, Y) if w == 2]

# ---------------- A. Smallest certificates for implications ----------------
say("=== A. Implication certificates on the four exposed V76 cases")
rows = []
for case, pts in qs.items():
    A, B = case_data(case)
    assert all(feasible(A + [p], B) and feasible(A, B + [p]) for p in pts)
    data = [(p, 0) for p in A] + [(p, 1) for p in B]
    sizes = Counter()
    for p, q in itertools.permutations(pts, 2):
        if feasible(A + [p], B + [q]): continue
        found = None
        for k in range(0, 4):
            for sub in itertools.combinations(data, k):
                if not feasible([s for s, l in sub if l == 0] + [p], [s for s, l in sub if l == 1] + [q]): found = sub; break
            if found is not None: break
        sizes[len(found)] += 1
        rows.append(dict(case=case, zero_at=str(p), one_at=str(q), witness_data_points=len(found),
                         witness=" ".join(f"{s}:{l}" for s, l in found)))
    say(f"{case}: {len(pts)} ambiguous questions; {sum(sizes.values())} certified implications; data points needed {dict(sorted(sizes.items()))}")
tot = Counter(r["witness_data_points"] for r in rows)
say(f"ALL: {len(rows)} implications; data points needed {dict(sorted(tot.items()))}; maximum {max(tot)} (Kirchberger bound 2)")
save("A_implication_certificates.csv", rows)

# ---------------- B. Are pairwise checks enough? ----------------
say("\n=== B. Feasible answer patterns versus pairwise checks")
def patterns(A, B, pts):
    return {lab for lab in itertools.product((0, 1), repeat=len(pts))
            if feasible(A + [p for p, l in zip(pts, lab) if l == 0], B + [p for p, l in zip(pts, lab) if l == 1])}
def pairwise_allowed(A, B, pts):
    forb = set()
    for i, j in itertools.combinations(range(len(pts)), 2):
        for li, lj in itertools.product((0, 1), repeat=2):
            pair = ((pts[i], li), (pts[j], lj))
            if not feasible(A + [p for p, l in pair if l == 0], B + [p for p, l in pair if l == 1]): forb.add((i, j, li, lj))
    return {lab for lab in itertools.product((0, 1), repeat=len(pts))
            if not any((i, j, lab[i], lab[j]) in forb for i, j in itertools.combinations(range(len(pts)), 2))}
brows = []
for case, pts in qs.items():
    A, B = case_data(case); P, Q = patterns(A, B, pts), pairwise_allowed(A, B, pts)
    brows.append(dict(case=case, true_patterns=len(P), pairwise_allows=len(Q), missed_by_pairwise=""))
for name, pts in [("constructed: three collinear points", [(0, 0), (1, 0), (2, 0)]),
                  ("constructed: four points in convex position", [(1, 0), (0, 1), (-1, 0), (0, -1)])]:
    P, Q = patterns([], [], pts), pairwise_allowed([], [], pts)
    brows.append(dict(case=name, true_patterns=len(P), pairwise_allows=len(Q), missed_by_pairwise=" ".join("".join(map(str, l)) for l in sorted(Q - P))))
for r in brows: say(r)
save("B_pairwise_vs_patterns.csv", brows)

# ---------------- C. Rounding rung on exact cover ----------------
say("\n=== C. Rounding rung: {0,1/2}-cuts from anonymous incidences")
import numpy as np
from scipy.optimize import linprog
def hub_instance(r, k, sizes=(5, 3)):
    V = [("h", i) for i in range(r)]; E = []; comps = []
    for c in range(k):
        s = sizes[c % len(sizes)]; vs = [("c", c, i) for i in range(s)]; V += vs; comps.append(vs)
        E += list(itertools.combinations(vs, 2)) + [(vs[0], ("h", i)) for i in range(r)]
    return V, E, comps
def bridge3():
    V = [("z",)] + [("t", t, i) for t in range(3) for i in range(3)]
    E = [(("t", t, a), ("t", t, b)) for t in range(3) for a, b in ((0, 1), (0, 2), (1, 2))] + [(("z",), ("t", t, 0)) for t in range(3)]
    return V, E, [[("t", t, i) for i in range(3)] for t in range(3)]
def anonymise(V, E, seed):
    rng = random.Random(seed); vi = list(range(len(V))); rng.shuffle(vi); idx = {v: vi[i] for i, v in enumerate(V)}
    sets = [sorted((idx[a], idx[b])) for a, b in E]; rng.shuffle(sets)
    A = np.zeros((len(V), len(sets)), dtype=np.int64)
    for j, (a, b) in enumerate(sets): A[a, j] = A[b, j] = 1
    return A, idx
def plain_search(A):
    n, m = A.shape; cols = [set(np.nonzero(A[:, j])[0]) for j in range(m)]; byrow = [[j for j in range(m) if A[i, j]] for i in range(n)]
    nodes = 0
    def rec(unc):
        nonlocal nodes; nodes += 1
        if not unc: return True
        i = min(unc, key=lambda r: sum(1 for j in byrow[r] if cols[j] <= unc))
        return any(cols[j] <= unc and rec(unc - cols[j]) for j in byrow[i])
    return rec(frozenset(range(n))), nodes
def mod2_consistent(A):
    def rank2(X):
        X = X.copy(); r = 0
        for c in range(X.shape[1]):
            p = next((i for i in range(r, X.shape[0]) if X[i, c]), None)
            if p is None: continue
            X[[r, p]] = X[[p, r]]
            for i in range(X.shape[0]):
                if i != r and X[i, c]: X[i] ^= X[r]
            r += 1
        return r
    M = (A % 2).astype(np.uint8); return rank2(M) == rank2(np.hstack([M, np.ones((A.shape[0], 1), np.uint8)]))
def rounding_rung(A, max_size=5, max_rounds=20, per_round=50):
    n, m = A.shape; cuts, rhs, cut_sets = [], [], []; scanned = solves = 0
    for rnd in range(max_rounds + 1):
        res = linprog(np.zeros(m), A_ub=np.array(cuts) if cuts else None, b_ub=np.array(rhs) if cuts else None,
                      A_eq=A, b_eq=np.ones(n), bounds=[(0, 1)] * m, method="highs"); solves += 1
        if res.status == 2: return dict(verdict="refuted", rounds=rnd, cuts=len(cuts), scanned=scanned, solves=solves, cut_sets=cut_sets)
        z = res.x; viol = []
        for s in range(3, max_size + 1, 2):
            for R in itertools.combinations(range(n), s):
                scanned += 1; c = A[list(R)].sum(0) // 2
                if c @ z > s // 2 + 1e-7: viol.append((c @ z - s // 2, R, c))
        if not viol: return dict(verdict="undecided (no violated cut)", rounds=rnd, cuts=len(cuts), scanned=scanned, solves=solves, cut_sets=cut_sets)
        viol.sort(key=lambda t: (-t[0], t[1]))
        for _, R, c in viol[:per_round]: cuts.append(c); rhs.append(len(R) // 2); cut_sets.append(R)
    return dict(verdict="round limit", rounds=max_rounds, cuts=len(cuts), scanned=scanned, solves=solves, cut_sets=cut_sets)
cases = [("bridge: centre + 3 triangles", *bridge3())]
for r in (2, 3, 4):
    cases += [(f"hubs r={r}, k={r+2} odd cliques (impossible)", *hub_instance(r, r + 2)),
              (f"control: hubs r={r}, k={r} odd cliques (possible)", *hub_instance(r, r))]
crows = []
for name, V, E, comps in cases:
    A, idx = anonymise(V, E, seed=len(name))
    t = time.perf_counter(); has, nodes = plain_search(A); ts = time.perf_counter() - t
    lp = linprog(np.zeros(A.shape[1]), A_eq=A, b_eq=np.ones(A.shape[0]), bounds=[(0, 1)] * A.shape[1], method="highs")
    t = time.perf_counter(); rr = rounding_rung(A); tr = time.perf_counter() - t
    hidden = [frozenset(idx[v] for v in c) for c in comps]
    crows.append(dict(case=name, items=A.shape[0], sets=A.shape[1], exact_cover_exists=has, mod2_consistent=mod2_consistent(A),
                      lp_relaxation_feasible=(lp.status == 0), rounding_verdict=rr["verdict"], rounds=rr["rounds"], cuts_added=rr["cuts"],
                      cuts_matching_hidden_odd_components=sum(1 for R in rr["cut_sets"] if frozenset(R) in hidden),
                      plain_search_nodes=nodes, subsets_scanned=rr["scanned"], lp_solves=rr["solves"]))
    say(crows[-1] | dict(plain_ms=round(ts * 1e3, 1), rounding_ms=round(tr * 1e3, 1)))
save("C_rounding_rung.csv", crows)
say("\nTimings above vary by machine and are not in the CSV files.")
LOG.close()
