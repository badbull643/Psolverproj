# Largest number of cells of a 7 x 7 grid with no four chosen cells at the corners of an axis-parallel rectangle.
PARAMS = {"size": 7}
KIND = "max"
def OBJECTS(size): return subsets(cells(size))
def ok(s, size):
    for (r1, c1) in s:
        for (r2, c2) in s:
            if r2 > r1 and c2 > c1 and (r1, c2) in s and (r2, c1) in s: return False
    return True
def score(s, size): return len(s)
