# Largest subset of {1..100} in which no element is twice another element.
PARAMS = {"N": 100, "factor": 2}
KIND = "max"
def OBJECTS(N, factor): return subsets(range(1, N + 1))
def ok(x, N, factor): return not any(factor * a in x for a in x)
def score(x, N, factor): return len(x)
