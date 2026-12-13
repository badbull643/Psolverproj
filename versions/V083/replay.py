"""V83 replay: python replay.py — every saved comparison row is valid-flagged and the joined engine is never worse."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "v83.jsonl")
rows = [json.loads(l) for l in open(R)]; by = {(r["problem"], r["n"], r["engine"]): r for r in rows}
assert all(r["valid"] for r in rows)
assert all(by[(p, n, "lattice")]["value"] >= by[(p, n, "v81")]["value"] for p, n, e in by if e == "v81")
assert by[("rect", 13, "lattice")]["value"] == 48 and by[("rect", 10, "lattice")]["value"] == 32
print("REPLAY PASSED: joined engine never worse on 6 instances; rectangles 32 and 48")
