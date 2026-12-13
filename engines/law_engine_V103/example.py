"""Minimal example: run the V102 engine on one law you define yourself.

A law is a dict: the output's units, each variable as (units, train range, extrapolation range) or (units, fixed value), and a
function f that the engine may call (the measurement oracle) only inside the training ranges. Units are vectors over
mass, length, time, charge, temperature, amount (laws_v96.U(M=..., L=..., T=..., Q=..., K=..., N=...))."""
import os, sys, numpy as np, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine"))
import laws_v102 as Z
Z.apply_v102()                       # switch on the V102 grammar (sign-preserving factor, generated names, return obligation)
L, U = Z.L, Z.L.U

C = 3.0                              # relativistic velocity addition, with c as a fixed constant
law = dict(name="velocity addition", y=U(L=1, T=-1),
           vars=dict(u=(U(L=1, T=-1), (0.3, 1.5), (1.5, 2.7)), w=(U(L=1, T=-1), (0.3, 1.5), (1.5, 2.7)), c=(U(L=1, T=-1), C)),
           f=lambda v: (v["u"] + v["w"]) / (1 + v["u"] * v["w"] / v["c"] ** 2))

rng = np.random.default_rng(0)
v, y = L.sample(law, rng, 50, "train")        # 50 training rows
vq, yq = L.sample(law, rng, 200, "test")      # query inputs outside the training box (yq used only to score here)
res = Z.discover_v102(law, v, y, library=[], seed=1, law_index=0, vq=vq)
print("status:", res["status"])
if "model" in res:
    print("model :", Z.Y.model_str(res["model"]))
    print("max relative error on the query points:", float(np.max(np.abs(res["predict"] / yq - 1))))
