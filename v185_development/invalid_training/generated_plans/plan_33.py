# the engine's own time-allocation problem (written by the scheduler; solved by the engine's evaluator)
PARAMS = {"K": 1}
_G = [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.3], [0.0, 0.0]]
def _gain(v):
    return sum(_G[i][min(k, len(_G[i]) - 1)] for i, k in enumerate(v))
K = param("K"); v = var("v")
PROBLEM = maximum(v, tuples(integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K)), opaque(_gain, v), v[0] + v[1] + v[2] + v[3] + v[4] + v[5] + v[6] + v[7] + v[8] + v[9] + v[10] + v[11] + v[12] + v[13] + v[14] <= K)
