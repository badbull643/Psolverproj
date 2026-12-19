# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"cycle": 5}
n = param("cycle"); k, c, e = var("k"), var("c"), var("e")
# vertices: v_i = i, u_i = n + i (i = 1..n), w = 2n + 1
Vs = integers(1, 2 * n + 1)
nb = lambda i, j: (j == i % n + 1) | (i == j % n + 1)            # neighbours on the cycle
joined = lambda a, b: ((a <= n) & (b <= n) & nb(a, b)) | ((a > n) & (a <= 2 * n) & (b <= n) & nb(a - n, b)) \
                      | ((a == 2 * n + 1) & (b > n) & (b <= 2 * n))
edges = setof(e, tuples(Vs, Vs), joined(e[0], e[1]))
PROBLEM = minimum(k, integers(1, None), k, exists(c, colourings(Vs, k), forall(e, edges, c[e[0]] != c[e[1]])))
