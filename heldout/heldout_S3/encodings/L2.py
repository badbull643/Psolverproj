# Held-out S3, track S (literal; engine V114 frozen). HMMT Nov 2026 Guts 26.
# All valid selections are equally likely, so the probability is (valid selections with a rectangle) / (valid selections).
PARAMS = {"size": 5, "per_line": 2}
n, t = param("size"), param("per_line"); S, r, c, a, b, e, f = var("S"), var("r"), var("c"), var("a"), var("b"), var("e"), var("f")
balanced = forall(r, integers(1, n), count(c, integers(1, n), member((r, c), S)) == t) & \
           forall(c, integers(1, n), count(r, integers(1, n), member((r, c), S)) == t)
rectangle = exists(a, integers(1, n), exists(b, integers(1, n), exists(e, integers(1, n), exists(f, integers(1, n),
            (a < b) & (e < f) & member((a, e), S) & member((a, f), S) & member((b, e), S) & member((b, f), S)))))
selections = subsets(cells(n, n), n * t)
PROBLEM = count(S, selections, balanced & rectangle) / count(S, selections, balanced)
