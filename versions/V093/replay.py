"""V93 replay: python replay.py — standard library only. Checks every combinatorial answer, recomputes every continuous
energy, and checks the counts in the report."""
import os, sys, json, math, itertools, glob
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code")); res = os.path.join(here, "results")
import generic as G, run_v87 as R
MK = {"square_free": lambda: R.square_free(12), "cap_set": lambda: R.cap_set(5), "code": lambda: R.code(10, 3), "tiles": R.tiles,
      "ap_free": lambda: R.ap_free(120), "sidon": lambda: R.sidon(100), "random_graph": R.random_graph, "random_hyper": R.random_hyper,
      "timetable": R.timetable, "rect10": lambda: G.rect(10), "rect13": lambda: G.rect(13), "x3z": lambda: G.x3z(150)}
EXP = {"square_free": 83, "cap_set": 45, "code": 70, "tiles": 16, "ap_free": 30, "sidon": 12, "random_graph": 43, "random_hyper": 47,
       "timetable": 40, "rect10": 34, "rect13": 52, "x3z": 75}
for r in map(json.loads, open(os.path.join(res, "v93_subset.jsonl"))):
    P = MK[r["key"]](); S = json.load(open(os.path.join(res, f"v93_{r['key']}.json")))
    assert P.valid(S) and len(S) == r["v93"] == EXP[r["key"]], r["key"]
lj = lambda X: sum(4 * (math.dist(a, b) ** -12 - math.dist(a, b) ** -6) for a, b in itertools.combinations(X, 2))
cnt = {}
for f in sorted(glob.glob(os.path.join(res, "v93_cont_*.jsonl"))):
    tag = os.path.basename(f)[9:-6]; c = 0
    for r in map(json.loads, open(f)):
        E = lj(json.load(open(os.path.join(res, f"X_{tag}_lj_{r['n']}.json")))); assert abs(E - r["best"]) <= 1e-6 * max(1, abs(E)), (tag, r["n"])
        assert (E <= r["ref"] + 1e-6 * max(1, abs(r["ref"]))) == r["success"]; c += r["success"] and r["n"] != 38
    cnt[tag] = c
assert cnt == {"b2": 18, "v93": 12, "v93fix": 11, "v93nosplice": 16, "b2_seed4000": 17, "v93fix_seed4000": 15, "v93nosplice_seed4000": 16}, cnt
print("REPLAY PASSED: 12 combinatorial answers valid; continuous energies recomputed; LJ 8-26 solved:", cnt)
