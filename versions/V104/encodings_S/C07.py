# Largest subset of {1..30} with all sums a + b (a <= b, both in the subset) different.
PARAMS = {"N": 30}
KIND = "max"
def OBJECTS(N): return subsets(range(1, N + 1))
def ok(s, N):
    sums = [a + b for a in s for b in s if a <= b]
    return len(sums) == len(set(sums))
def score(s, N): return len(s)
