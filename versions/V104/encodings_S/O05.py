# Tilings of a 2 x 30 rectangle by 1 x 2 dominoes (either orientation).
PARAMS = {"rows": 2, "cols": 30}
KIND = "count"
def OBJECTS(rows, cols):
    cs = cells(rows, cols)
    dominoes = [(a, b) for a in cs for b in cs if a < b and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
    return subsets(dominoes)
def ok(x, rows, cols):
    covered = [c for d in x for c in d]
    return sorted(covered) == sorted(cells(rows, cols))
