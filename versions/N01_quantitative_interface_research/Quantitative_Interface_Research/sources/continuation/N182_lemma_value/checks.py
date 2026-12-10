"""N182 checks: (V1) closure/min-support costs give no positive lemma value; (V2-V4) search-cost lemma values,
redundancy, interactions, amortisation and greedy lemma selection on Cauchy queries f(q) = q f(1)."""
import json, time, random, itertools
from fractions import Fraction as Fr
from lemma import *

out = {}; t0 = time.time(); rng = random.Random(182)

# ---- V1: min-support cost in a finite closure system: value(lemma) <= 0 for every query family
def mod(S, M):
    K = set(M)
    for s in S: K &= s
    return K
def min_support(T, Q, M):
    for r in range(len(T) + 1):
        for S in itertools.combinations(range(len(T)), r):
            K = mod([T[i] for i in S], M)
            if all(K <= q for q in Q): return r, S
    return None, None
v1 = dict(cases=0, value_le_0=0, max_value=None)
for _ in range(400):
    M = frozenset(range(rng.randint(4, 8))); T = [frozenset(m for m in M if rng.random() < 0.7) for _ in range(rng.randint(2, 6))]
    KT = mod(T, M)
    ell = frozenset(KT | {m for m in M if rng.random() < 0.3})             # a consequence of T (lemma)
    Q = [frozenset(KT | {m for m in M if rng.random() < 0.3}) for _ in range(rng.randint(1, 3))]
    c0, _ = min_support(T, Q, M); cl, _ = min_support(T, [ell], M)
    c1, S1 = min_support(T + [ell], Q, M)
    used = len(T) in S1
    val = c0 - (cl + c1 - (1 if used else 0)) if used else c0 - c1
    v1['cases'] += 1; v1['value_le_0'] += val <= 0; v1['max_value'] = val if v1['max_value'] is None else max(v1['max_value'], val)
out['V1_closure_cost_no_lemma_gain'] = v1

# ---- search-cost lemma values on a fixed query family
Q = [2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 16, 20, Fr(1, 2), Fr(5, 2), Fr(3, 4), -1, -3, -5]
cands = [-1, 2, 3, 4, 5, Fr(1, 2), 6, 10]
base = {str(q): search_cost([CAUCHY], query(q), [1, q]) for q in Q}
out['baseline_costs'] = {k: v[0] for k, v in base.items()}; out['baseline_total'] = sum(v[0] for v in base.values())
single = {}
for k in cands:
    v, bc, lc, wc = value([k], Q)
    single[str(k)] = dict(value=v, proof_cost=lc[0][0], with_lemma_total=sum(c[0] for c in wc),
                          queries_improved=sum(1 for b, w in zip(bc, wc) if w[0] < b[0]), queries_worse=sum(1 for b, w in zip(bc, wc) if w[0] > b[0]))
out['V2_single_lemma_values'] = single
# L2 redundancy: every instance of L2 is a Cauchy instance (x,x) at the same level -> never lowers a level
out['V2_L2_levels_never_lower'] = all(search_cost([CAUCHY, L_mul(2)], query(q), [1, q])[1] >= base[str(q)][1] for q in Q)

# ---- V3: pair interactions  I(a,b) = value({a,b}) - value(a) - value(b)
pairs = {}
for a, b in itertools.combinations(cands, 2):
    v = value([a, b], Q)[0]
    if v is None or single[str(a)]['value'] is None or single[str(b)]['value'] is None: continue
    pairs['%s,%s' % (a, b)] = dict(value=v, interaction=v - single[str(a)]['value'] - single[str(b)]['value'])
out['V3_pair_values'] = pairs
ints = [p['interaction'] for p in pairs.values()]
out['V3_interaction_summary'] = dict(pairs=len(ints), positive=sum(i > 0 for i in ints), negative=sum(i < 0 for i in ints), zero=sum(i == 0 for i in ints))

# ---- V4: amortisation -- schematic L5 vs the ground lemma f(5)=5f(1), on growing query families 5*a
fam = [Fr(1), Fr(2), Fr(1, 2), Fr(3), Fr(4), Fr(2, 5), Fr(6, 5), Fr(3, 2)]
amort = []
for n in range(1, len(fam) + 1):
    qs = [5 * a for a in fam[:n]]
    rows = []
    for q in qs:
        b = search_cost([CAUCHY], query(q), [1, q])[0]
        s = search_cost([CAUCHY, L_mul(5)], query(q), [1, q])[0]
        g = search_cost([CAUCHY], query(q), [1, q], ground=[query(5)])[0]
        rows.append((b, s, g))
    lc = lemma_cost(5)[0]
    if any(v is None for r in rows for v in r):
        amort.append(dict(n=n, unresolved_within_cap=[str(q) for q, r in zip(qs, rows) if None in r])); break
    amort.append(dict(n=n, baseline=sum(r[0] for r in rows), schematic_total=lc + sum(r[1] for r in rows),
                      ground_total=lc + sum(r[2] for r in rows)))
out['V4_amortisation_L5'] = amort

# ---- V5: greedy lemma selection (mechanical) by marginal search-cost value
chosen = []; log = []
remaining = list(cands)
while remaining:
    best = None
    for k in remaining:
        v = value(chosen + [k], Q)[0]
        if v is not None and (best is None or v > best[1]): best = (k, v)
    prev = value(chosen, Q)[0] if chosen else 0
    if best is None or best[1] <= prev: break
    chosen.append(best[0]); remaining.remove(best[0]); log.append(dict(add=str(best[0]), total_value=best[1]))
out['V5_greedy_selection'] = log
out['seconds'] = round(time.time() - t0, 1)
json.dump(out, open('results.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
