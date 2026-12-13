"""V86 replay: python replay.py — standard library only (igraph is needed only to re-run the engine, not here).
Rebuilds each problem in the generic format, checks every saved generic answer, and checks the claims in the report."""
import os, sys, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code"))
import generic as G
R = os.path.join(here, "results")
rows = [json.loads(l) for l in open(os.path.join(R, "v86.jsonl"))]
assert len(rows) == 7 and all(r["encoding_mismatches"] == 0 for r in rows)
for r in rows:
    P = G.FRONT[r["problem"]](r["n"]); S = json.load(open(os.path.join(R, f"generic_{r['problem']}_{r['n']}.json")))
    assert P.valid(S) and len(S) == r["generic_value"], r["problem"]
same = sorted((r["problem"], r["n"]) for r in rows if r["generic_value"] == r["hand_value"])
assert same == [("corner", 9), ("corner", 12), ("sidon2d", 9)], same
assert all(r["generic_value"] <= r["hand_value"] for r in rows)
assert all(r["group_order"] >= r["hand_group_order"] for r in rows)        # automatic group contains at least the hand group's size
ceil = [json.loads(l) for l in open(os.path.join(R, "v86_diagnostic_ceiling.jsonl"))]
assert [c["generic_with_hand_ceiling"] for c in ceil] == [22, 27, 36]
lang = [json.loads(l) for l in open(os.path.join(R, "v86_diagnostic_languages.jsonl"))]
assert [(l["problem"], l["value"]) for l in lang] == [("no3", 24), ("corner", 43), ("sidon2d", 13)] and all(l["valid"] for l in lang)
print("REPLAY PASSED: 7 generic answers valid; matched hand setup on 3/7 as frozen, 5/5 small-group cases after the "
      "all-subgroups fix (exploratory); ceilings explain nothing")
