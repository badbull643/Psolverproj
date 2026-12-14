# Ordered pairs of integers (x, y) with x^2 + y^2 = 2025.
PARAMS = {"N": 2025}
KIND = "count"
def OBJECTS(N): return tuples(integers(), integers())
def ok(p, N): return p[0] ** 2 + p[1] ** 2 == N
