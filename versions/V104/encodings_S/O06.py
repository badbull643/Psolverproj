# Ordered pairs (a, b) of positive integers with a + b = 1000 and neither a nor b has a digit 0.
PARAMS = {"total": 1000}
KIND = "count"
def OBJECTS(total): return tuples(integers(1, None), integers(1, None))
def ok(x, total):
    a, b = x
    return a + b == total and "0" not in str(a) and "0" not in str(b)
