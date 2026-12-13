"""V82 replay (standard library): python replay.py — frozen code unchanged; summary recomputed; key claims checked."""
import os, json, hashlib, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
for line in open(os.path.join(HERE, "PROTOCOL.sha256")):
    h, f = line.split(); assert hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == h, f
rows = [json.loads(l) for l in open(os.path.join(HERE, "results", "selection.jsonl"))]
rs = [r for r in rows if r["unforced"] > 0]
assert all(r["halving_worst"] == r["optimal_worst"] for r in rs), "halving equals optimal"
for fam in ("line", "box", "convex"):
    x = [r for r in rs if r["family"] == fam]
    assert st.mean(r["degree_actual"] for r in x) > st.mean(r["random_actual_mean"] for r in x) > st.mean(r["halving_actual"] for r in x)
assert all(r["halving_actual"] == r["degree_actual"] == 8 for r in rs if r["family"] == "null")
J = json.load(open(os.path.join(HERE, "explore", "join_demo.json")))
assert any(j["problem"] == "sidon2d" and j["n"] == 7 and j["searches_with_implications"] == 5 and j["searches_fixed_order"] == 9 for j in J)
print(f"REPLAY PASSED: halving = optimal on all {len(rs)} instances; degree worse than random on all three families; join demo as reported")
