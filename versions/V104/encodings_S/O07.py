# Sum of all positive integers n for which n^2 - 19n + 99 is a perfect square.
PARAMS = {"b": 19, "c": 99}
KIND = "sum"
def OBJECTS(b, c): return integers(1, None)
def ok(n, b, c):
    v = n * n - b * n + c
    return v >= 0 and math.isqrt(v) ** 2 == v
