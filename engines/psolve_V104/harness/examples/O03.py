# Permutations of 1..10 leaving no number in its original position.
PARAMS = {"n": 10}
KIND = "count"
def OBJECTS(n): return permutations(range(1, n + 1))
def ok(x, n): return all(x[i] != i + 1 for i in range(n))
