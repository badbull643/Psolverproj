# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"size": 7}
size = param("size"); S, p, q = var("S"), var("p"), var("q")
PROBLEM = maximum(S, subsets(cells(size)), card(S),
                  forall(p, S, forall(q, S, ~((q[0] > p[0]) & (q[1] > p[1]) & member((p[0], q[1]), S) & member((q[0], p[1]), S)))))
