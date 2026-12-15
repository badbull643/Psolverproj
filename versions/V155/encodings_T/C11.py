# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"length": 6, "differ": 1}
L, r = param("length"), param("differ"); S, w, c, i = var("S"), var("w"), var("c"), var("i")
words = sequences("01", L)
PROBLEM = minimum(S, subsets(words), card(S), forall(w, words, exists(c, S, count(i, integers(0, L - 1), w[i] != c[i]) <= r)))
