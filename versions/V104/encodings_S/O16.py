# Largest subset of {1..50} in which no two different elements have a sum divisible by 7.
PARAMS = {"N": 50, "m": 7}
KIND = "max"
def OBJECTS(N, m): return subsets(range(1, N + 1))
def ok(x, N, m): return not any((a + b) % m == 0 for a in x for b in x if a != b)
def score(x, N, m): return len(x)
