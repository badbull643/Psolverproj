# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"pairs": 15}
pairs = param("pairs"); x, i, j = var("x"), var("i"), var("j")
L = 2 * pairs
opens_to = lambda j: count(i, integers(0, j), x[i] == "(")
closes_to = lambda j: count(i, integers(0, j), x[i] == ")")
PROBLEM = count(x, sequences("()", L),
                (count(i, integers(0, L - 1), x[i] == "(") == pairs) & forall(j, integers(0, L - 1), opens_to(j) >= closes_to(j)))
