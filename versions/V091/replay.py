"""V91 replay: python replay.py — standard library only. Recomputes the energy of every saved configuration and checks it
against the recorded value, the success flags against the published references, and the counts in the report."""
import os, json, math, glob
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
def energy(X, kind):
    E = 0.0
    for i in range(len(X)):
        for j in range(i + 1, len(X)):
            r = math.dist(X[i], X[j])
            E += 1 / r if kind == "thomson" else 4 * (r ** -12 - r ** -6)
    return E
counts = {}
for f in sorted(glob.glob(os.path.join(res, "v91_*.jsonl"))):
    tag = os.path.basename(f)[4:-6]; c = {}
    for r in map(json.loads, open(f)):
        X = json.load(open(os.path.join(res, f"X_{tag}_{r['kind']}_{r['n']}.json")))
        if r["kind"] == "thomson": assert all(abs(math.hypot(*p) - 1) < 1e-9 for p in X)
        E = energy(X, r["kind"]); assert abs(E - r["best"]) <= 1e-6 * max(1, abs(E)), (tag, r["n"], E, r["best"])
        ok = E <= r["ref"] + 1e-6 * max(1, abs(r["ref"])); assert ok == r["success"], (tag, r["n"])
        c[r["kind"]] = c.get(r["kind"], 0) + ok
    counts[tag] = c
assert counts == {"A": {"thomson": 16, "lj": 10}, "B": {"thomson": 16, "lj": 14}, "C": {"thomson": 16, "lj": 14}, "B2": {"lj": 19},
                  "A_seed1000": {"lj": 9}, "C_seed1000": {"lj": 11}, "B2_seed1000": {"lj": 14}}, counts
print("REPLAY PASSED: every saved configuration's energy recomputed; success counts", counts)
