# V106 term encoding (track S, literal; written by Claude)
PARAMS = {"total": 3}
total_ = param("total"); v = var("v")
PROBLEM = maximum(v, tuples(reals(0, None), reals(0, None), reals(0, None)), v[0] * v[1] + v[1] * v[2] + v[2] * v[0],
                  v[0] + v[1] + v[2] == total_)
