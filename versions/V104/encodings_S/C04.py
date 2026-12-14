# Largest set of points in {0,1,2}^4 with no three different chosen points x, y, z with x + y + z = 0 mod 3 in every coordinate.
PARAMS = {"dim": 4, "mod": 3}
KIND = "max"
def OBJECTS(dim, mod): return subsets(list(tuples(*[range(mod)] * dim)))
def ok(s, dim, mod):
    pts = sorted(s)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            for k in range(j + 1, len(pts)):
                if all((pts[i][t] + pts[j][t] + pts[k][t]) % mod == 0 for t in range(dim)): return False
    return True
def score(s, dim, mod): return len(s)
