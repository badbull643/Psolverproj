"""V87 replay: python replay.py — standard library only. Rebuilds the nine problems and checks every saved answer and the table."""
import os, sys, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code"))
import run_v87 as R
res = os.path.join(here, "results")
rows = {json.loads(l)["problem"]: json.loads(l) for l in open(os.path.join(res, "v87.jsonl"))}
fix = {json.loads(l)["problem"]: json.loads(l) for l in open(os.path.join(res, "v87_local_fix.jsonl"))}
TABLE = {"square-free grid 12x12": (80, 84, 78), "cap set F_3^5": (42, 45, 38), "binary code n=10 d=3": (64, 71, 58),
         "pack 2x3 tiles on 10x10": (16, 16, 14), "3-AP-free in 1..120": (30, 30, 25), "Sidon set in 1..100": (11, 12, 11),
         "independent set G(200,0.1)": (33, 43, 37), "random 3-hypergraph n=120 m=1200": (43, 47, 39),
         "exam timetable 40 courses 8 slots": (40, 40, 40)}
for group, make in R.PROBLEMS:
    P = make(); r = rows[P.name]
    for name, key, val in (("engine", "engine", r["engine"]), ("cpsat", "cpsat", r["cpsat"]), ("localfix", None, fix[P.name]["local_fixed"])):
        S = json.load(open(os.path.join(res, f"{name}_{make.__name__}.json")))
        assert P.valid(S) and len(S) == val, (P.name, name)
    assert (r["engine"], r["cpsat"], fix[P.name]["local_fixed"]) == TABLE[P.name], P.name
assert sum(TABLE[p][0] > TABLE[p][1] for p in TABLE) == 0 and sum(TABLE[p][0] < TABLE[p][1] for p in TABLE) == 6
print("REPLAY PASSED: 27 answers valid; engine never beats CP-SAT (6 losses, 3 ties); table matches")
