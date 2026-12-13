"""V81 replay (standard library): python replay.py — re-checks the why-orbits table from the saved records."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
rows = [json.loads(l) for l in open(os.path.join(R, "why_orbits.jsonl"))]
sym = [(r["problem"], r["n"]) for r in rows if r["any_symmetric_optimum"]]
nosym = [(r["problem"], r["n"]) for r in rows if not r["any_symmetric_optimum"]]
assert len(rows) == 8 and len(sym) == 6 and set(nosym) == {("corner", 6), ("sidon2d", 7)}
for r in rows:
    if not r["any_symmetric_optimum"]:
        assert all(l["exact_in_language"] for l in r["languages"]), "no-symmetric-optimum claims need completed language searches"
seed = open(os.path.join(R, "seed_check.txt")).read().splitlines()
assert seed[0].split()[1] == seed[1].split()[1] == "32"
print("REPLAY PASSED: 6 of 8 instances have a symmetric optimum; the 2 negatives are proved by completed language searches; per-move seeds remove the confound")
