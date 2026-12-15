# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"size": 2026}
size = param("size")
c, q, R = var("c"), var("q"), var("R")
side = integers(1, size)
reds_in = count(q, cells(size), (c[q] == "red") & (R[0] <= q[0]) & (q[0] <= R[1]) & (R[2] <= q[1]) & (q[1] <= R[3]))
area = (R[1] - R[0] + 1) * (R[3] - R[2] + 1)
largest_odd = maximum(R, tuples(side, side, side, side), area, (R[0] <= R[1]) & (R[2] <= R[3]) & (reds_in % 2 == 1))
PROBLEM = minimum(c, colourings(cells(size), ["red", "white"]), largest_odd, exists(q, cells(size), c[q] == "red"))
