"""V92 replay: python replay.py — standard library only. Re-checks every saved answer (combinatorial: no forbidden
configuration; continuous: energy recomputed) and the counts in the report."""
import os, sys, json, math, itertools
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code")); res = os.path.join(here, "results")
import generic as G, run_v87 as R
MK = {"square_free": lambda: R.square_free(12), "cap_set": lambda: R.cap_set(5), "code": lambda: R.code(10, 3), "tiles": R.tiles,
      "ap_free": lambda: R.ap_free(120), "sidon": lambda: R.sidon(100), "random_graph": R.random_graph, "random_hyper": R.random_hyper,
      "timetable": R.timetable, "rect10": lambda: G.rect(10), "rect13": lambda: G.rect(13), "x3z": lambda: G.x3z(150)}
EXP = {"square_free": 83, "cap_set": 40, "code": 64, "tiles": 16, "ap_free": 30, "sidon": 12, "random_graph": 43, "random_hyper": 47,
       "timetable": 40, "rect10": 34, "rect13": 52, "x3z": 75}
for r in map(json.loads, open(os.path.join(res, "v92_subset.jsonl"))):
    P = MK[r["key"]](); S = json.load(open(os.path.join(res, f"v92_{r['key']}.json")))
    assert P.valid(S) and len(S) == r["v92"] == EXP[r["key"]], r["key"]
for r in map(json.loads, open(os.path.join(res, "v92_cpsat_extra.jsonl"))):
    P = MK[r["key"]](); S = json.load(open(os.path.join(res, f"cpsat_{r['key']}.json"))); assert P.valid(S) and len(S) == r["cpsat"]
def lj(X):
    return sum(4 * (math.dist(a, b) ** -12 - math.dist(a, b) ** -6) for a, b in itertools.combinations(X, 2))
cnt = {}
for arm in ("b2", "v92"):
    c = 0
    for r in map(json.loads, open(os.path.join(res, f"v92_cont_{arm}.jsonl"))):
        E = lj(json.load(open(os.path.join(res, f"X_{arm}_lj_{r['n']}.json")))); assert abs(E - r["best"]) <= 1e-6 * max(1, abs(E))
        assert (E <= r["ref"] + 1e-6 * max(1, abs(r["ref"]))) == r["success"]; c += r["success"] and r["n"] != 38
    cnt[arm] = c
assert cnt == {"b2": 16, "v92": 13}, cnt
print("REPLAY PASSED: 12 + 3 combinatorial answers valid; 40 continuous energies recomputed; LJ 8-26 solved:", cnt)
