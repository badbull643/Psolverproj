# Held-out S2, track S (literal translation by Claude, before the run; engine V110 frozen). HMMT Nov 2026 General 7.
PARAMS = {"size": 11}
size = param("size"); c, t, R, q = var("c"), var("t"), var("R"), var("q")
shape = setof(c, cells(size, size), ~((c[0] % 2 == 0) & (c[1] % 2 == 0)))
def inside(t, q): return (t[0] <= q[0]) & (q[0] <= t[2]) & (t[1] <= q[1]) & (q[1] <= t[3])
rectangles = setof(t, tuples(integers(1, size), integers(1, size), integers(1, size), integers(1, size)),
                   (t[0] <= t[2]) & (t[1] <= t[3]) & forall(q, cells(size, size), ~inside(t, q) | member(q, shape)))
PROBLEM = count(R, subsets(rectangles), forall(q, shape, count(t, R, inside(t, q)) == 1))
