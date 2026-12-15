# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"order": 12}
order = param("order"); p, pr = var("p"), var("pr")
idx = integers(1, order)
pairs = setof(pr, tuples(idx, idx), pr[0] != pr[1])
PROBLEM = exists(p, permutations(idx), card(image(pr, pairs, (pr[1] - pr[0], p[pr[1] - 1] - p[pr[0] - 1]))) == card(pairs))
