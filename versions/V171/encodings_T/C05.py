# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"size": 7}
size = param("size"); S, p, d = var("S"), var("p"), var("d")
PROBLEM = maximum(S, subsets(cells(size)), card(S),
                  forall(p, S, forall(d, integers(1, size), ~(member((p[0] + d, p[1]), S) & member((p[0], p[1] + d), S)))))
