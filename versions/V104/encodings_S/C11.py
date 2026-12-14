# Smallest number of binary strings of length 6 such that every binary string of length 6 differs from some chosen
# string in at most one position.
PARAMS = {"length": 6, "differ": 1}
KIND = "min"
def OBJECTS(length, differ): return subsets(sequences("01", length))
def dist(a, b): return sum(1 for i, j in zip(a, b) if i != j)
def ok(s, length, differ): return all(any(dist(w, c) <= differ for c in s) for w in sequences("01", length))
def score(s, length, differ): return len(s)
