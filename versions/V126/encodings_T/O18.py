# V105 term encoding (track S, literal; written by Claude)
PARAMS = {"perimeter": 100}
P_ = param("perimeter"); t = var("t")
pos = integers(1, None)
PROBLEM = count(t, tuples(pos, pos, pos), (t[0] <= t[1]) & (t[1] <= t[2]) & (t[0] + t[1] + t[2] == P_) & (t[0] + t[1] > t[2]))
