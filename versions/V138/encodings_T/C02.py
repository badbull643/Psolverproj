# V106 term encoding (track S, literal; written by Claude)
PARAMS = {"marks": 8}
marks = param("marks"); R, a, b, c, d = var("R"), var("a"), var("b"), var("c"), var("d")
length = maximum(a, R, a) - minimum(a, R, a)
distinct_differences = forall(a, R, forall(b, R, forall(c, R, forall(d, R,
    ~((a > b) & (c > d) & ((a != c) | (b != d))) | (a - b != c - d)))))
PROBLEM = minimum(R, subsets(integers(None, None), marks), length, distinct_differences)
