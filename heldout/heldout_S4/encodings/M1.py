# Held-out S4, track S (literal translation by Claude, before the run; engine V114 frozen). HMMT Nov 2026 Guts 23.
# Divisorful: for every ordered triple (a, b, c) of elements of S (repeats allowed), a divides b*c.
PARAMS = {"k": 25}
k = param("k"); n, S, a, b, c = var("n"), var("S"), var("a"), var("b"), var("c")
divisorful = forall(a, S, forall(b, S, forall(c, S, (b * c) % a == 0)))
PROBLEM = minimum(n, integers(1, None), n, exists(S, subsets(integers(1, None), k), member(n, S) & divisorful))
