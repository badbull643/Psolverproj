"""
Shape of a Problem - V82: which question to ask next? (13 December 2026)

Same families and generator as V79b (lines, boxes, convex regions, null control), fresh seeds. After the engine
has certified the forced answers and the constraints among the other questions, the set F of still-possible
answer patterns is known exactly (V79b H4). A policy picks a question, the hidden rule answers it, F shrinks,
and this repeats until every question is settled. Policies:
  random   uniformly random unsettled question (20 seeds)
  degree   the question in the most certified pairwise implications (the V76-style heuristic)
  halving  the question whose answer splits F most evenly (version-space halving)
  optimal  exact minimax over F: the fewest questions needed in the worst case (dynamic programming)
Measured: questions asked with the true answers, and the worst case over all still-possible patterns.
Usage: python -B selection.py OUT
"""
import sys, os, json, random, itertools
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import implications as I

def feasible(family, data, free):
    return [pat for pat in itertools.product((0, 1), repeat=len(free)) if I.realizable(family, data + list(zip(free, pat)))]

def settled(F, k): return all(len({p[i] for p in F}) == 1 for i in range(k))

def run_policy(choose, F, truth, k):
    asked = 0
    while not settled(F, k):
        q = choose(F); asked += 1
        F = [p for p in F if p[q] == truth[q]]
    return asked

def worst_case(choose, F, k):
    F = tuple(F)
    @lru_cache(None)
    def W(Fs):
        if settled(Fs, k): return 0
        q = choose(list(Fs))
        return 1 + max(W(tuple(p for p in Fs if p[q] == a)) for a in (0, 1) if any(p[q] == a for p in Fs))
    return W(F)

def optimal(F, k):
    @lru_cache(None)
    def W(Fs):
        if settled(Fs, k): return 0
        best = 10 ** 9
        for q in range(k):
            vals = {p[q] for p in Fs}
            if len(vals) < 2: continue
            best = min(best, 1 + max(W(tuple(p for p in Fs if p[q] == a)) for a in vals))
        return best
    return W(tuple(F))

def make_policies(F0, k, implications, idx):
    deg = [0] * k
    for v in implications: deg[idx[v["if_q"]]] += 1; deg[idx[v["then_q"]]] += 1
    def unsettled(F): return [q for q in range(k) if len({p[q] for p in F}) == 2]
    def degree(F): return max(unsettled(F), key=lambda q: (deg[q], -q))
    def halving(F): return min(unsettled(F), key=lambda q: (max(sum(p[q] for p in F), len(F) - sum(p[q] for p in F)), q))
    return dict(degree=degree, halving=halving)

if __name__ == "__main__":
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for family in ("line", "box", "convex", "null"):
        for seed in range(30):
            data, qs, truth = I.instance(family, {"line": 1, "box": 2, "convex": 3, "null": 4}[family] * 1000 + 500 + seed)
            res = I.analyse(family, data, qs)
            free = [q for q in qs if str(q) not in res["forced"]]; k = len(free); idx = {str(q): i for i, q in enumerate(free)}
            F = feasible(family, data, free); t = tuple(truth[q] for q in free)
            row = dict(family=family, seed=seed, unforced=k, patterns=len(F))
            if k:
                pol = make_policies(F, k, res["implications"], idx)
                for name, ch in pol.items():
                    row[f"{name}_actual"] = run_policy(ch, F, t, k); row[f"{name}_worst"] = worst_case(ch, F, k)
                rs = []
                for s in range(20):
                    rng = random.Random(s)
                    rs.append(run_policy(lambda Fs: rng.choice([q for q in range(k) if len({p[q] for p in Fs}) == 2]), F, t, k))
                row["random_actual_mean"] = sum(rs) / len(rs)
                row["optimal_worst"] = optimal(F, k)
            open(os.path.join(OUT, "selection.jsonl"), "a").write(json.dumps(row) + "\n")
        print("done", family, flush=True)
