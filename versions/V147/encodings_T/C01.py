# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"size": 8}
size = param("size"); S, a, b, c = var("S"), var("a"), var("b"), var("c")
collinear = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) == (c[0] - a[0]) * (b[1] - a[1])
PROBLEM = maximum(S, subsets(points(size)), card(S),
                  forall(a, S, forall(b, S, forall(c, S, (a == b) | (b == c) | (a == c) | ~collinear(a, b, c)))))
