# Does a 12 x 12 Costas array exist (one dot per row and column, all displacement vectors between dots different)?
PARAMS = {"order": 12}
KIND = "exists"
def OBJECTS(order): return permutations(range(1, order + 1))
def ok(p, order):
    dots = [(i + 1, p[i]) for i in range(order)]
    vecs = [(b[0] - a[0], b[1] - a[1]) for a in dots for b in dots if a != b]
    return len(vecs) == len(set(vecs))
