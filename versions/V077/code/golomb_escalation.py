"""
Shape of a Problem - the real test: Golomb rulers, a problem with almost no symmetry (13 December 2026)

Problem: an m-mark Golomb ruler is a set of m integers with all pairwise differences distinct (a Sidon set);
find the shortest. Known optimal lengths are used only to score results, never by the engine.

The loop, with each decision made by a stated rule from a computed witness:
 1. Symmetry witness. Affine maps of Z that preserve the domain [0, L] and the constraint
    (a + b = c + d forbidden): only the identity and the reflection, order 2. Orbit languages are
    therefore useless here (Finding 2 of GENERALITY_NOTE.md).
 2. Invariance gap witness. The constraint alone is preserved by every map x -> u*x + t (its coefficients
    (1, 1, -1, -1) sum to zero, so translations preserve it, and it is homogeneous, so scalings do). The domain
    breaks the translations: it is the boundary, not the constraint, that destroys the symmetry.
    Rule: when the constraint group is larger than the problem group and the gap is caused by the domain,
    replace the domain by a quotient on which the constraint group acts: Z -> Z_M.
    Lifting lemma (why this is safe): the constraint is an integer linear equation, so every violation in Z
    is a violation mod M. A set that is valid in Z_M is therefore valid in Z, for any representatives in [0, M).
 3. Size witness in the quotient: a valid set in Z_M has k(k-1) <= M - 1 (distinct non-zero differences),
    so M starts at m(m-1) + 1.
 4. Languages in Z_M: unions of orbits of a cyclic group <x -> u*x> of multipliers (the affine group of Z_M
    acts on the quotient problem). Branch-and-bound for the largest valid union.
 5. Cut back to the original problem: every multiplier image v*S of a valid set is valid; take the m
    cyclically consecutive points with the smallest span. That span is a ruler length.
Usage: python golomb_escalation.py [output_folder] [seconds_per_m]
"""
import sys, os, csv, math, time, json, itertools

KNOWN = {6: 17, 7: 25, 8: 34, 9: 44, 10: 55, 11: 72, 12: 85, 13: 106, 14: 127, 15: 151, 16: 177, 17: 199, 18: 216}

def is_golomb(marks):
    d = [b - a for a, b in itertools.combinations(sorted(marks), 2)]
    return len(d) == len(set(d))

def symmetry_witness(m, L):
    """Affine maps x -> u x + t (u = +-1, integer t) preserving [0, L]."""
    maps = [(u, t) for u in (1, -1) for t in range(-L, 2 * L + 1)
            if sorted(u * x + t for x in (0, L)) == [0, L]]
    return len(maps)

def constraint_invariance(trials=200):
    """Check on random instances that a+b=c+d is preserved by translations and by scalings."""
    import random
    rng = random.Random(0); ok_t = ok_s = True
    for _ in range(trials):
        a, b, c = (rng.randrange(-50, 50) for _ in range(3)); d = a + b - c
        t, u = rng.randrange(-30, 30), rng.choice([2, 3, -1, 5])
        ok_t &= (a + t) + (b + t) == (c + t) + (d + t)
        ok_s &= u * a + u * b == u * c + u * d
    return ok_t, ok_s

def units(M): return [u for u in range(2, M) if math.gcd(u, M) == 1]

def orbits_mult(M, u):
    seen = [False] * M; out = []
    for s in range(M):
        if seen[s]: continue
        o = []; x = s
        while not seen[x]: seen[x] = True; o.append(x); x = (x * u) % M
        out.append(o)
    return out

def diffmask(points, M):
    m = 0; cnt = 0
    for a in points:
        for b in points:
            if a != b: m |= 1 << ((a - b) % M); cnt += 1
    return m, cnt

def best_union(M, orbits, ceiling, budget, t_end):
    """Largest union of orbits that is a Sidon set in Z_M (branch and bound)."""
    good = []
    for o in orbits:
        if len(o) > ceiling: continue
        msk, cnt = diffmask(o, M)
        if bin(msk).count("1") == cnt: good.append((o, msk))
    good.sort(key=lambda g: -len(g[0])); K = len(good)
    cross = {}
    def cmask(i, j):
        key = (i, j) if i < j else (j, i)
        if key not in cross:
            m = 0; cnt = 0; ok = True
            for a in good[i][0]:
                for b in good[j][0]:
                    for d in ((a - b) % M, (b - a) % M):
                        bit = 1 << d
                        if m & bit or d == 0: ok = False
                        m |= bit
            cross[key] = m if ok else None
        return cross[key]
    best = [[], 0]; nodes = 0; sizes = [len(g[0]) for g in good]
    suffix = [0] * (K + 1)
    for i in range(K - 1, -1, -1): suffix[i] = suffix[i + 1] + sizes[i]
    def rec(start, chosen, D, size):
        nonlocal nodes; nodes += 1
        if size > best[1]: best[0], best[1] = list(chosen), size
        if best[1] >= ceiling or nodes > budget or (nodes & 255) == 0 and time.perf_counter() > t_end: return
        if size + suffix[start] <= best[1]: return
        for i in range(start, K):
            if size + suffix[i] <= best[1]: return
            if size + sizes[i] > ceiling: continue
            new = good[i][1]
            if D & new: continue
            ok = True
            for j in chosen:
                c = cmask(i, j)
                if c is None or c & (D | new): ok = False; break
                new |= c
            if not ok: continue
            chosen.append(i); rec(i + 1, chosen, D | new, size + sizes[i]); chosen.pop()
            if nodes > budget: return
    rec(0, [], 0, 0)
    S = sorted(x for i in best[0] for x in good[i][0])
    return S, nodes, K

def cut(S, M, m):
    """Best m-mark ruler from multiplier images of the modular Sidon set S."""
    best = (10 ** 9, None)
    for v in [1] + units(M):
        T = sorted((v * x) % M for x in S); k = len(T)
        for i in range(k):
            span = (T[(i + m - 1) % k] - T[i]) % M if m <= k else None
            if span is not None and span < best[0]:
                marks = sorted(((T[(i + j) % k] - T[i]) % M) for j in range(m))
                best = (span, marks)
    return best

def escalate(m, t_cap, budget=20000, M_extra=None):
    t0 = time.perf_counter(); trace = []
    aut = symmetry_witness(m, m * m)       # any interval length gives the same count
    inv_t, inv_s = constraint_invariance()
    trace.append(f"symmetry witness: the interval problem has {aut} affine symmetries (identity, reflection)")
    trace.append(f"invariance gap: constraint preserved by translations={inv_t}, scalings={inv_s}; domain breaks translations")
    trace.append("rule: quotient escalation Z -> Z_M (lifting lemma: valid mod M implies valid in Z)")
    M0 = m * (m - 1) + 1
    trace.append(f"size witness in Z_M: k(k-1) <= M-1, so M >= {M0}")
    best = (10 ** 9, None, None); langs = 0; found_at = None
    M = M0
    while time.perf_counter() - t0 < t_cap:
        ceiling = int((1 + math.isqrt(4 * M - 3)) // 2)
        while ceiling * (ceiling - 1) > M - 1: ceiling -= 1
        seen = set()
        for u in units(M):
            if time.perf_counter() - t0 > t_cap: break
            orb = orbits_mult(M, u); key = frozenset(frozenset(o) for o in orb)
            if key in seen or len(orb) > 400: continue
            seen.add(key); langs += 1
            S, nodes, K = best_union(M, orb, ceiling, budget, t0 + t_cap)
            if len(S) < m: continue
            span, marks = cut(S, M, m)
            if marks and span < best[0] and is_golomb(marks):
                best = (span, marks, dict(M=M, u=u, k=len(S), ceiling=ceiling, orbit_count=K))
                found_at = round(time.perf_counter() - t0, 2)
                print(f"   m={m}: length {span} from Z_{M}, multiplier {u}, Sidon set of size {len(S)} (ceiling {ceiling})", flush=True)
        M += 1
    return dict(m=m, known_optimum=KNOWN.get(m), found_length=best[0] if best[1] else None,
                optimal=bool(best[1]) and best[0] == KNOWN.get(m), ruler=json.dumps(best[1]),
                source=json.dumps(best[2]), seconds_to_best=found_at, languages=langs,
                moduli_scanned=f"{M0}..{M - 1}"), trace

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 120
    rows = []
    for m in range(8, 17):
        row, trace = escalate(m, T)
        if m == 8:
            with open(os.path.join(OUT, "M_golomb_witness_trace.txt"), "w") as fh: fh.write("\n".join(trace) + "\n")
            print("\n".join(trace), flush=True)
        print(row, flush=True); rows.append(row)
    with open(os.path.join(OUT, "M_golomb_escalation.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
