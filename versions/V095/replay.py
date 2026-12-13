"""V95 replay: python replay.py — standard library only. Recomputes every Thomson energy and re-checks every job-shop schedule
(job order, no machine overlap, makespan) against the OR-Library data."""
import os, json, math, itertools
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
th = {}
for arm in ("b2", "v94"):
    for r in map(json.loads, open(os.path.join(res, f"v95_thomson_{arm}.jsonl"))):
        X = json.load(open(os.path.join(res, f"X_thomson_{arm}_{r['n']}.json")))
        assert all(abs(math.hypot(*p) - 1) < 1e-9 for p in X)
        E = sum(1 / math.dist(a, b) for a, b in itertools.combinations(X, 2)); assert abs(E - r["best"]) <= 1e-7 * E
        th[(arm, r["n"])] = round(E - r["ref"], 3)
assert th == {("b2", 100): 0.0, ("b2", 122): 0.13, ("b2", 150): -0.0, ("b2", 200): 0.026,
              ("v94", 100): 0.0, ("v94", 122): -0.0, ("v94", 150): -0.0, ("v94", 200): 0.071}, th
L = open(os.path.join(here, "data", "jobshop1.txt")).read().splitlines()
def read(name):
    i = next(k for k, l in enumerate(L) if l.strip() == f"instance {name}")
    while True:
        i += 1; t = L[i].split()
        if len(t) == 2 and all(s.isdigit() for s in t): n, m = map(int, t); break
    return [[(v[2 * k], v[2 * k + 1]) for k in range(m)] for v in (list(map(int, L[i + 1 + r].split())) for r in range(n))]
def makespan(jobs, st):
    mach = {}
    for j, job in enumerate(jobs):
        for k, (mc, d) in enumerate(job):
            if k: assert st[j][k] >= st[j][k - 1] + job[k - 1][1]
            mach.setdefault(mc, []).append((st[j][k], st[j][k] + d))
    for iv in mach.values():
        iv.sort(); assert all(c >= b for (a, b), (c, d) in zip(iv, iv[1:]))
    return max(st[j][-1] + jobs[j][-1][1] for j in range(len(jobs)))
js = {}
for r in map(json.loads, open(os.path.join(res, "v95_jobshop.jsonl"))):
    jobs = read(r["instance"]); s = json.load(open(os.path.join(res, f"schedules_{r['instance']}.json")))
    js[r["instance"]] = (makespan(jobs, s["engine"]), makespan(jobs, s["cpsat_alone"]))
    assert js[r["instance"]] == (r["engine"], r["cpsat_alone"])
assert js == {"ft10": (930, 930), "la16": (945, 945), "la21": (1046, 1046), "abz7": (665, 672)}, js
print("REPLAY PASSED: Thomson gaps", th, "| job-shop (engine, CP-SAT alone)", js)
