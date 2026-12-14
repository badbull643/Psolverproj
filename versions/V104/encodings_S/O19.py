# All positive integers n less than 1000 such that n divides 2^n + 1.
PARAMS = {"limit": 1000}
KIND = "all"
def OBJECTS(limit): return integers(1, limit - 1)
def ok(n, limit): return (2 ** n + 1) % n == 0
