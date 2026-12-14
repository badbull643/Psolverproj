# Largest number of points of the 8 x 8 grid of lattice points with no three chosen points on one straight line.
PARAMS = {"size": 8}
KIND = "max"
def OBJECTS(size): return subsets(points(size))
def ok(x, size):
    pts = sorted(x)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            for k in range(j + 1, len(pts)):
                (a, b), (c, d), (e, f) = pts[i], pts[j], pts[k]
                if (c - a) * (f - b) == (e - a) * (d - b): return False
    return True
def score(x, size): return len(x)
