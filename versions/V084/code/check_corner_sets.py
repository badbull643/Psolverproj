"""Stdlib-only checker for corner-free witness sets.

Reads lines "n mode size status set=i,j,..." (cell index i = x*n + y) and confirms
that each set has the stated size, lies in [n]x[n], and contains no corner
(x,y),(x+d,y),(x,y+d) with d>0 (mode 0) or d!=0 (mode 1).
Usage: python check_corner_sets.py witnesses.txt
"""
import sys


def corner_free(n, mode, cells):
    S = set(cells)
    for (x, y) in S:
        for d in range(-(n - 1), n):
            if d == 0 or (mode == 0 and d < 0):
                continue
            if (x + d, y) in S and (x, y + d) in S:
                return False, (x, y, d)
    return True, None


def main(path):
    ok_all = True
    for line in open(path):
        parts = line.split()
        if len(parts) < 5 or not parts[-1].startswith("set="):
            continue
        n, mode, size = int(parts[0]), int(parts[1]), int(parts[2])
        idx = [int(t) for t in parts[-1][4:].split(",") if t]
        cells = [(i // n, i % n) for i in idx]
        good = len(set(idx)) == size and all(0 <= i < n * n for i in idx)
        free, bad = corner_free(n, mode, cells)
        ok = good and free
        ok_all &= ok
        print(n, mode, size, "OK" if ok else f"FAIL {bad}")
    print("ALL OK" if ok_all else "SOME FAILED")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
