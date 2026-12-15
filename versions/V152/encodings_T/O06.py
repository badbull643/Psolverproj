# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"total": 1000}
total_ = param("total"); pr, k = var("pr"), var("k")
def no_zero_digit(a): return forall(k, integers(0, a), (a // 10 ** k == 0) | ((a // 10 ** k) % 10 != 0))
PROBLEM = count(pr, tuples(integers(1, None), integers(1, None)),
                (pr[0] + pr[1] == total_) & no_zero_digit(pr[0]) & no_zero_digit(pr[1]))
