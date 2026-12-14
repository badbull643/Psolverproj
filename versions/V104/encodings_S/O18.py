# Non-congruent triangles with positive integer sides and perimeter 100 (a triangle up to congruence = its sorted sides).
PARAMS = {"perimeter": 100}
KIND = "count"
def OBJECTS(perimeter): return tuples(integers(1, None), integers(1, None), integers(1, None))
def ok(t, perimeter):
    a, b, c = t
    return a <= b <= c and a + b + c == perimeter and a + b > c
