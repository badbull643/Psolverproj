"""V80 replay (standard library): python replay.py"""
import os, sys, json, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "results"); sys.path.insert(0, os.path.join(HERE, "code"))
n = 0
def ok(c, m):
    global n; assert c, m; n += 1
for line in open(os.path.join(HERE, "PROTOCOL.sha256")):
    h, f = line.split(); ok(hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == h, f)
import v79_problems as PR
rows = [json.loads(l) for f in glob.glob(os.path.join(R, "runs_*.jsonl")) for l in open(f)]
for r in rows:
    P = PR.RETEST[r["problem"]](r["size"]); S = json.load(open(os.path.join(R, "sets", f"{r['problem']}_{r['size']}_{r['policy']}.json")))
    ok(len(S) == r["value"] and P.valid(S), f"{r['problem']} {r['size']} {r['policy']}")
gains = {(r["problem"], r["size"]): {t["stage"]: t.get("gain") for t in r["trace"][2:]} for r in rows if r["policy"] == "engine"}
ok(gains[("x3z", 150)]["quotient"] == 8 and gains[("rect", 13)]["group.orbits"] == 16, "stage gains")
V = sorted(i + 1 for i in json.load(open(os.path.join(R, "sets", "x3z_150_engine.json"))))
ok(V == list(range(1, 151, 2)), "odd numbers")
print("stage gains:", {f"{k[0]} {k[1]}": v for k, v in gains.items()})
print(f"REPLAY PASSED: {n} checks ({len(rows)} saved sets valid; frozen code unchanged)")
