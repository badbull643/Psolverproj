"""
Shape of a Problem - V79b: discovering and certifying implications between questions (13 December 2026)

A hidden rule h from a known family labels grid points 0/1. The engine sees m labelled data points and Q
unanswered question points. Without being told any order or structure, it must find
  * FORCED answers: q is forced to v when no rule in the family fits the data with q = 1 - v;
  * IMPLICATIONS between two questions: "q_i = a forces q_j = b" when no rule fits data + {q_i:a, q_j:1-b};
  * HIGHER-ORDER constraints among 3 or 4 questions that the pairwise ones miss;
and return each as a CERTIFICATE: the smallest subset of the data that, with the question labels, no rule fits.
A certificate is checked by one call to the family's exact realizability test on at most a handful of points.

Families (chosen by the user): straight-line cuts (strict linear separation), axis-aligned boxes (1 inside a
closed rectangle), convex regions (1 inside a convex set), and a null control (every labelling allowed).
Helly-type bounds (largest minimal non-realizable labelled set): lines 4 (Kirchberger), boxes 5, convex 4
(Caratheodory), null: none exist. So a pairwise implication needs at most bound - 2 data points.
Usage: python -B implications.py OUT
"""
import sys, os, json, random, itertools, time

# ------------------------------------------------------------------ exact geometry on integer points
def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
def hull(P):
    P = sorted(set(P))
    if len(P) <= 2: return P
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def on_segment(p, a, b):
    return cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
def in_hull(p, H):
    if not H: return False
    if len(H) == 1: return p == H[0]
    if len(H) == 2: return on_segment(p, H[0], H[1])
    return all(cross(H[i], H[(i + 1) % len(H)], p) >= 0 for i in range(len(H)))
def seg_intersect(a, b, c, d):
    d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)): return True
    return on_segment(a, c, d) or on_segment(b, c, d) or on_segment(c, a, b) or on_segment(d, a, b)
def edges(H): return [] if len(H) < 2 else ([(H[0], H[1])] if len(H) == 2 else [(H[i], H[(i + 1) % len(H)]) for i in range(len(H))])
def hulls_meet(A, B):
    HA, HB = hull(A), hull(B)
    if any(in_hull(p, HB) for p in HA) or any(in_hull(p, HA) for p in HB): return True
    return any(seg_intersect(a, b, c, d) for a, b in edges(HA) for c, d in edges(HB))

# ------------------------------------------------------------------ families: exact realizability
def realizable(family, labelled):
    pos = [p for p, v in labelled if v == 1]; neg = [p for p, v in labelled if v == 0]
    if set(pos) & set(neg): return False
    if family == "null": return True
    if not pos or not neg: return True
    if family == "line": return not hulls_meet(pos, neg)
    if family == "box":
        x0, x1 = min(p[0] for p in pos), max(p[0] for p in pos); y0, y1 = min(p[1] for p in pos), max(p[1] for p in pos)
        return not any(x0 <= q[0] <= x1 and y0 <= q[1] <= y1 for q in neg)
    if family == "convex":
        H = hull(pos); return not any(in_hull(q, H) for q in neg)
    raise ValueError(family)
BOUND = {"line": 4, "box": 5, "convex": 4, "null": None}

# ------------------------------------------------------------------ hidden rules and instances
G = 12
def hidden(family, rng):
    pts = [(x, y) for x in range(G) for y in range(G)]
    if family == "line":
        while True:
            a, b = rng.randint(-5, 5), rng.randint(-5, 5)
            if a or b: break
        c = rng.randint(-40, 40) + 0.5
        lab = {p: int(a * p[0] + b * p[1] > c) for p in pts}
    elif family == "box":
        x0, x1 = sorted(rng.sample(range(G), 2)); y0, y1 = sorted(rng.sample(range(G), 2))
        lab = {p: int(x0 <= p[0] <= x1 and y0 <= p[1] <= y1) for p in pts}
    elif family == "convex":
        H = hull([(rng.randint(0, G - 1), rng.randint(0, G - 1)) for _ in range(rng.randint(4, 7))])
        lab = {p: int(in_hull(p, H)) for p in pts}
    else:
        lab = {p: rng.randint(0, 1) for p in pts}
    return lab
def instance(family, seed, m=8, Q=8):
    rng = random.Random(seed)
    for _ in range(200):
        lab = hidden(family, rng)
        if 0.15 < sum(lab.values()) / len(lab) < 0.85: break
    pts = rng.sample(sorted(lab), m + Q)
    data = [(p, lab[p]) for p in pts[:m]]; qs = pts[m:]
    return data, qs, {q: lab[q] for q in qs}

# ------------------------------------------------------------------ the engine
def min_certificate(family, data, extra, cap):
    """Smallest data subset S (size <= cap) with S + extra not realizable; None if none within cap."""
    for k in range(0, cap + 1):
        for S in itertools.combinations(data, k):
            if not realizable(family, list(S) + extra): return list(S)
    return None

def analyse(family, data, qs, cap=6):
    t0 = time.perf_counter(); out = dict(forced={}, implications=[], higher=[])
    calls = [0]
    for q in qs:
        for v in (0, 1):
            if not realizable(family, data + [(q, v)]):
                cert = min_certificate(family, data, [(q, v)], cap)
                out["forced"][str(q)] = dict(value=1 - v, certificate=cert)
    free = [q for q in qs if str(q) not in out["forced"]]
    for qi, qj in itertools.permutations(free, 2):
        for a, b in itertools.product((0, 1), repeat=2):
            if not realizable(family, data + [(qi, a), (qj, 1 - b)]):
                cert = min_certificate(family, data, [(qi, a), (qj, 1 - b)], cap)
                out["implications"].append(dict(if_q=str(qi), equals=a, then_q=str(qj), must_be=b, certificate=cert))
    pairwise = set()
    for r in out["implications"]: pairwise.add((r["if_q"], r["equals"], r["then_q"], 1 - r["must_be"]))
    def allowed_pairwise(pattern):
        P = dict(zip(map(str, free), pattern))
        return not any((P[a], P[b]) == (x, y) for a, x, b, y in pairwise)
    true_feasible = [pat for pat in itertools.product((0, 1), repeat=len(free))
                     if realizable(family, data + list(zip(free, pat)))]
    pair_allowed = [pat for pat in itertools.product((0, 1), repeat=len(free)) if allowed_pairwise(pat)]
    # higher-order constraints: minimal infeasible sub-patterns on 3 and 4 questions not implied by pairwise ones
    for k in (3, 4):
        for sub in itertools.combinations(range(len(free)), k):
            for pat in itertools.product((0, 1), repeat=k):
                lab = [(free[i], v) for i, v in zip(sub, pat)]
                if realizable(family, data + lab): continue
                if any(not realizable(family, data + [lab[i] for i in s]) for r in range(2, k) for s in itertools.combinations(range(k), r)):
                    continue                       # already explained by a smaller constraint
                cert = min_certificate(family, data, lab, cap)
                out["higher"].append(dict(questions=[str(free[i]) for i in sub], pattern=list(pat), certificate=cert))
    out.update(free=[str(q) for q in free], true_patterns=len(true_feasible), pairwise_patterns=len(pair_allowed),
               seconds=round(time.perf_counter() - t0, 3))
    return out

def single_fit(family, data, qs):
    """Baseline: commit to one simple consistent rule and predict every question."""
    pos = [p for p, v in data if v == 1]; neg = [p for p, v in data if v == 0]
    if family == "box" and pos:
        x0, x1 = min(p[0] for p in pos), max(p[0] for p in pos); y0, y1 = min(p[1] for p in pos), max(p[1] for p in pos)
        return {q: int(x0 <= q[0] <= x1 and y0 <= q[1] <= y1) for q in qs}
    if family == "convex" and pos:
        H = hull(pos); return {q: int(in_hull(q, H)) for q in qs}
    if family == "line" and pos and neg:                  # nearest-centroid line (a common simple fit)
        cx = (sum(p[0] for p in pos) / len(pos), sum(p[1] for p in pos) / len(pos))
        nx = (sum(p[0] for p in neg) / len(neg), sum(p[1] for p in neg) / len(neg))
        return {q: int((q[0] - cx[0]) ** 2 + (q[1] - cx[1]) ** 2 < (q[0] - nx[0]) ** 2 + (q[1] - nx[1]) ** 2) for q in qs}
    return {q: 0 for q in qs}

if __name__ == "__main__":
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); N_INST = 25
    for family in ("line", "box", "convex", "null"):
        for seed in range(N_INST):
            data, qs, truth = instance(family, {"line": 1, "box": 2, "convex": 3, "null": 4}[family] * 1000 + seed)
            res = analyse(family, data, qs)
            fit = single_fit(family, data, qs)
            res.update(family=family, seed=seed, truth={str(q): v for q, v in truth.items()},
                       fit_errors_on_unforced=sum(fit[q] != truth[q] for q in qs if str(q) not in res["forced"]),
                       fit_errors_on_forced=sum(fit[q] != truth[q] for q in qs if str(q) in res["forced"]),
                       data=[[list(p), v] for p, v in data], questions=[list(q) for q in qs])
            open(os.path.join(OUT, "implications.jsonl"), "a").write(json.dumps(res) + "\n")
        print("done", family, flush=True)
