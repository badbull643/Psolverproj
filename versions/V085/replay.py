"""V85 replay: python replay.py — standard library only. Checks the CP-SAT sets and statuses in results/cpsat.txt."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "code"))
from check_corner_sets import corner_free

rows = {}
for line in open(os.path.join(here, "results", "cpsat.txt")):
    p = line.split()
    n, mode, size, status = int(p[0]), int(p[1]), int(p[2]), p[3]
    idx = [int(t) for t in p[-1][4:].split(",")]
    assert len(set(idx)) == size and all(0 <= i < n * n for i in idx)
    assert corner_free(n, mode, [(i // n, i % n) for i in idx])[0], (n, mode)
    rows[(n, mode)] = (size, status)
assert rows[(8, 0)] == (37, "OPTIMAL") and rows[(8, 1)] == (32, "OPTIMAL") and rows[(9, 0)] == (45, "OPTIMAL")
assert rows[(10, 0)][1] == "FEASIBLE" and rows[(9, 1)][1] == "FEASIBLE"
print("REPLAY PASSED: CP-SAT sets corner-free; second-method optimality for n=8 (both) and n=9 (d>0)")
