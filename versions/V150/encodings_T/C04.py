# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"dim": 4, "mod": 3}
dim, mod = param("dim"), param("mod"); S, x, y, z, t = var("S"), var("x"), var("y"), var("z"), var("t")
line = lambda x, y, z: forall(t, integers(0, dim - 1), (x[t] + y[t] + z[t]) % mod == 0)
PROBLEM = maximum(S, subsets(sequences(integers(0, mod - 1), dim)), card(S),
                  forall(x, S, forall(y, S, forall(z, S, (x == y) | (y == z) | (x == z) | ~line(x, y, z)))))
