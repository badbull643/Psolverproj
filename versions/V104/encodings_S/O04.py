# Subsets of {1..40} (empty set included) with no two consecutive integers.
PARAMS = {"n": 40}
KIND = "count"
def OBJECTS(n): return subsets(range(1, n + 1))
def ok(x, n): return all(a + 1 not in x for a in x)
