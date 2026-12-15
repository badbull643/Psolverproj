# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"N": 30}
N = param("N"); S, pr = var("S"), var("pr")
ordered_pairs = setof(pr, tuples(S, S), pr[0] <= pr[1])
PROBLEM = maximum(S, subsets(integers(1, N)), card(S), card(image(pr, ordered_pairs, pr[0] + pr[1])) == card(ordered_pairs))
