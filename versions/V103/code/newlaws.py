"""
V103 test set, fixed 13 December 2026 BEFORE any V103 code was run on it. Twelve laws from outside the Feynman set (all 119
PMLB Feynman laws were used by V96b-V102), chosen from chemistry, thermodynamics, relativity, optics and population biology to
span power laws, saturating rational forms, special-function-like shapes (coth, Einstein function), logs and differences.
Format as laws_v96: units over (M, L, T, Q, K, N); variables (units, train range, extrapolation range) or (units, fixed value).
"""
import numpy as np
import laws_v96 as L
U = L.U
G_, C_, R_, KB = 1.3, 3.0, 0.8, 1.3
NEWLAWS = [
 dict(name="Michaelis-Menten", y=U(N=1, L=-3, T=-1),
      vars=dict(S=(U(N=1, L=-3), (0.5, 3), (3, 6)), Km=(U(N=1, L=-3), (0.5, 3), (3, 6)), Vmax=(U(N=1, L=-3, T=-1), (1, 3), (3, 5))),
      f=lambda v: v["Vmax"] * v["S"] / (v["Km"] + v["S"])),
 dict(name="Hill equation (n=2.5)", y=U(),
      vars=dict(S=(U(N=1, L=-3), (0.5, 2), (2, 4)), K=(U(N=1, L=-3), (0.5, 2), (2, 4))),
      f=lambda v: v["S"] ** 2.5 / (v["K"] ** 2.5 + v["S"] ** 2.5)),
 dict(name="Langevin paramagnet", y=U(Q=1, L=-1, T=-1),
      vars=dict(n=(U(L=-3), (1, 2), (2, 3)), mu=(U(Q=1, L=2, T=-1), (1, 2), (2, 3)), B=(U(M=1, T=-1, Q=-1), (1, 2), (2, 3)),
                Tk=(U(K=1), (1, 2), (2, 3)), k=(U(M=1, L=2, T=-2, K=-1), KB)),
      f=lambda v: v["n"] * v["mu"] * (1 / np.tanh(v["mu"] * v["B"] / (v["k"] * v["Tk"])) - v["k"] * v["Tk"] / (v["mu"] * v["B"]))),
 dict(name="Einstein heat capacity", y=U(M=1, L=2, T=-2, K=-1, N=-1),
      vars=dict(thE=(U(K=1), (1, 3), (3, 5)), Tk=(U(K=1), (1, 3), (3, 5)), R=(U(M=1, L=2, T=-2, K=-1, N=-1), R_)),
      f=lambda v: 3 * v["R"] * (v["thE"] / v["Tk"]) ** 2 * np.exp(v["thE"] / v["Tk"]) / (np.exp(v["thE"] / v["Tk"]) - 1) ** 2),
 dict(name="logistic growth", y=U(L=-3),
      vars=dict(K=(U(L=-3), (5, 10), (10, 15)), N0=(U(L=-3), (1, 3), (3, 4.5)), r=(U(T=-1), (0.5, 1.5), (1.5, 2.5)), t=(U(T=1), (0.5, 2), (2, 3))),
      f=lambda v: v["K"] / (1 + (v["K"] / v["N0"] - 1) * np.exp(-v["r"] * v["t"]))),
 dict(name="Tsiolkovsky rocket", y=U(L=1, T=-1),
      vars=dict(ve=(U(L=1, T=-1), (1, 3), (3, 5)), m0=(U(M=1), (2, 4), (4, 6)), mf=(U(M=1), (0.5, 1.5), (1.5, 1.9))),
      f=lambda v: v["ve"] * np.log(v["m0"] / v["mf"])),
 dict(name="gravitational time dilation", y=U(T=1),
      vars=dict(tf=(U(T=1), (1, 3), (3, 5)), Mm=(U(M=1), (1, 2), (2, 3)), r=(U(L=1), (2, 4), (4, 6)),
                G=(U(L=3, M=-1, T=-2), G_), c=(U(L=1, T=-1), C_)),
      f=lambda v: v["tf"] * np.sqrt(1 - 2 * v["G"] * v["Mm"] / (v["r"] * v["c"] ** 2))),
 dict(name="Malus law", y=U(M=1, T=-3),
      vars=dict(I0=(U(M=1, T=-3), (1, 3), (3, 5)), th=(U(), (0.1, 0.8), (0.8, 1.4))),
      f=lambda v: v["I0"] * np.cos(v["th"]) ** 2),
 dict(name="Rydberg wavelength", y=U(L=1),
      vars=dict(n1=(U(), (1, 1.8), (1.8, 2.2)), n2=(U(), (2.5, 4), (4, 6)), Rinf=(U(L=-1), 1.1)),
      f=lambda v: 1 / (v["Rinf"] * (1 / v["n1"] ** 2 - 1 / v["n2"] ** 2))),
 dict(name="projectile maximum height", y=U(L=1),
      vars=dict(v0=(U(L=1, T=-1), (1, 3), (3, 5)), th=(U(), (0.2, 0.9), (0.9, 1.4)), g=(U(L=1, T=-2), 2.1)),
      f=lambda v: v["v0"] ** 2 * np.sin(v["th"]) ** 2 / (2 * v["g"])),
 dict(name="modified Arrhenius", y=U(T=-1),
      vars=dict(A=(U(T=-1, K=-0.5), (1, 3), (3, 5)), Ea=(U(M=1, L=2, T=-2, N=-1), (1, 3), (3, 5)), Tk=(U(K=1), (1, 3), (3, 5)),
                R=(U(M=1, L=2, T=-2, K=-1, N=-1), R_)),
      f=lambda v: v["A"] * np.sqrt(v["Tk"]) * np.exp(-v["Ea"] / (v["R"] * v["Tk"]))),
 dict(name="Fermi-Dirac occupation", y=U(),
      vars=dict(E=(U(M=1, L=2, T=-2), (1, 2), (2, 3)), muc=(U(M=1, L=2, T=-2), (0.5, 1), (1, 1.5)), Tk=(U(K=1), (1, 2), (2, 3)),
                k=(U(M=1, L=2, T=-2, K=-1), KB)),
      f=lambda v: 1 / (np.exp((v["E"] - v["muc"]) / (v["k"] * v["Tk"])) + 1)),
]
