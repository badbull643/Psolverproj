"""V94 replay: python replay.py — standard library only. Recomputes every Lennard-Jones energy and checks the counts."""
import os, json, math, itertools, glob
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
lj = lambda X: sum(4 * (math.dist(a, b) ** -12 - math.dist(a, b) ** -6) for a, b in itertools.combinations(X, 2))
cnt = {}
for f in sorted(glob.glob(os.path.join(res, "v94_cont_*.jsonl"))):
    tag = os.path.basename(f)[9:-6]; c = 0
    for r in map(json.loads, open(f)):
        E = lj(json.load(open(os.path.join(res, f"X_{tag}_lj_{r['n']}.json")))); assert abs(E - r["best"]) <= 1e-6 * max(1, abs(E))
        assert (E <= r["ref"] + 1e-6 * max(1, abs(r["ref"]))) == r["success"]; c += r["success"] and r["n"] != 38
    cnt[tag] = c
assert cnt == {"v94": 16, "v94_seed4000": 16}, cnt
print("REPLAY PASSED: 40 energies recomputed; LJ 8-26 solved with splicing included:", cnt)
