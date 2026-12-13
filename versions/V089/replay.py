"""V89 replay: python replay.py — standard library only. Re-checks every saved answer and the numbers in the report.
The optimality proof for square-free 9x9 (51) is HiGHS's (code/squarefree9.py, needs scipy) and is not re-run here."""
import os, sys, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code"))
import generic as G, run_v87 as R
res = os.path.join(here, "results")
MK = {mk.__name__: mk for _, mk in R.PROBLEMS}; MK["rect10"] = lambda: G.rect(10); MK["rect13"] = lambda: G.rect(13)
EXPECT = {"square_free": (82, 80), "cap_set": (38, 42), "code": (64, 64), "tiles": (16, 16), "ap_free": (30, 30),
          "sidon": (11, 11), "random_graph": (33, 33), "random_hyper": (43, 43), "timetable": (40, 40),
          "rect10": (33, 27), "rect13": (52, 36)}
rows = {json.loads(l)["problem"]: json.loads(l) for l in open(os.path.join(res, "v89.jsonl"))}
for name, (new, old) in EXPECT.items():
    P = MK[name](); S = json.load(open(os.path.join(res, f"v89_{name}.json"))); r = rows[P.name]
    assert P.valid(S) and len(S) == r["v89"] == new and r["v87_engine"] == old, name
d = json.load(open(os.path.join(res, "squarefree9.json"))); P = R.square_free(9); S = d["optimum"]["set"]
assert P.valid(S) and len(S) == 51 and d["optimum"]["proved"] and d["optimum"]["f"] == {"2": 3, "3": 7, "4": 12, "5": 17, "6": 24, "7": 32, "8": 41}
n = 9; T = set(S)
maps = {"transpose": lambda x, y: (y, x), "flip rows": lambda x, y: (n-1-x, y), "flip columns": lambda x, y: (x, n-1-y),
        "rotate 180": lambda x, y: (n-1-x, n-1-y), "rotate 90": lambda x, y: (y, n-1-x), "rotate 270": lambda x, y: (n-1-y, x),
        "anti-transpose": lambda x, y: (n-1-y, n-1-x)}
asym = {k: len(T ^ {m(i // n, i % n)[0] * n + m(i // n, i % n)[1] for i in T}) for k, m in maps.items()}
assert asym == json.load(open(os.path.join(res, "optimum_asymmetry.json")))
print("REPLAY PASSED: 11 V89 answers valid (rectangle-free 13 = 52); square-free 9x9 optimum set of 51 valid; asymmetry", asym)
