# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"vertices": 20, "colours": 3}
V, K = param("vertices"), param("colours"); c, i = var("c"), var("i")
PROBLEM = count(c, colourings(integers(1, V), K), forall(i, integers(1, V), c[i] != c[i % V + 1]))
