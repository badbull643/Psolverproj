# the engine's own time-allocation problem (written by the scheduler; solved by the engine's evaluator)
PARAMS = {"K": 11}
_G = [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.6667, 1.6667, 1.6667, 1.6667], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.5], [0.0, 0.2857, 0.5714, 0.8571, 1.1429, 1.1429, 1.1429, 1.1429, 1.1429, 1.1429, 1.1429, 1.1429], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]]
def _gain(v):
    return sum(_G[i][min(k, len(_G[i]) - 1)] for i, k in enumerate(v))
K = param("K"); v = var("v")
PROBLEM = maximum(v, tuples(integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K), integers(0, K)), opaque(_gain, v), v[0] + v[1] + v[2] + v[3] + v[4] + v[5] + v[6] <= K)
