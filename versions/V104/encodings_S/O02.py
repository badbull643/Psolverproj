# Board size x size, cells red or white, at least one red. Largest M such that every such colouring has a rectangle
# of at least M cells containing an odd number of red cells = the least, over colourings, of the largest such rectangle.
PARAMS = {"size": 2026}
KIND = "min"
def OBJECTS(size): return colourings(cells(size), ["red", "white"])
def ok(x, size): return any(x[c] == "red" for c in x)
def score(x, size):
    best = 0
    for r1 in range(1, size + 1):
        for r2 in range(r1, size + 1):
            for c1 in range(1, size + 1):
                for c2 in range(c1, size + 1):
                    reds = sum(1 for r in range(r1, r2 + 1) for c in range(c1, c2 + 1) if x[(r, c)] == "red")
                    if reds % 2 == 1: best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
    return best
