"""N180 interface consequences: two theories sharing only an interface vocabulary.

Semantics (finite, extensional): models are triples (x, z, y) with x private to T, y private to U,
z shared. T is a relation RT on X x Z, U a relation RU on Z x Y; an optional background relation
B on X x Y couples the private parts outside the interface (B = None means product semantics).
An interface alphabet is given by its hull operator on subsets of Z.
"""
from itertools import product
import sympy as sp

# ------------------------------------------------------------------ set-based interfaces
def proj_Z_T(RT): return frozenset(z for (_, z) in RT)
def proj_Z_U(RU): return frozenset(z for (z, _) in RU)

def joint_x(RT, RU, B=None):
    """x-values consistent with T u U (u background B)"""
    return frozenset(x for (x, z) in RT for (z2, y) in RU if z2 == z and (B is None or (x, y) in B))

def image(RT, S):
    """R_T[S]: private values of T compatible with some interface value in S"""
    return frozenset(x for (x, z) in RT if z in S)

def exchange_x(RT, KU):
    """x-consequences of T plus the interface statement 'z in KU'"""
    return image(RT, KU)

def closure_T(RT, Z, S):
    """cl_T(S) = {z : R_T[z] subset of R_T[S]}: the largest interface set with the same effect on T"""
    P = image(RT, S)
    return frozenset(z for z in Z if image(RT, {z}) <= P)

def incompatibility_alphabet(RT, X, Z):
    """N_x = {z : (x,z) not in R_T}: 'this interface value rules out private value x'"""
    return {x: frozenset(z for z in Z if (x, z) not in RT) for x in X}

def hull_from_alphabet(A, Z):
    """hull operator of an explicit alphabet (list of subsets of Z)"""
    def H(S):
        out = frozenset(Z)
        for a in A:
            if S <= a: out &= a
        return out
    return H

def exchange(KT, KU, H, Z, max_rounds=1000):
    """iterated exchange of A-consequences: H_{k+1} = H(KT n H_k) n H(KU n H_k) from H_0 = Z.
    Returns the fixpoint, the number of productive rounds, and the history."""
    Hk = frozenset(Z); hist = [Hk]
    for r in range(1, max_rounds + 1):
        nxt = H(KT & Hk) & H(KU & Hk)
        if nxt == Hk: return Hk, r - 1, hist
        Hk = nxt; hist.append(Hk)
    raise RuntimeError('no fixpoint')

# hull operators on grid interfaces
def box_hull(S, dims):
    if not S: return frozenset()
    lo = [min(p[i] for p in S) for i in range(dims)]; hi = [max(p[i] for p in S) for i in range(dims)]
    return lambda Z: frozenset(p for p in Z if all(lo[i] <= p[i] <= hi[i] for i in range(dims)))

def make_box_H(Z, dims):
    return lambda S: (box_hull(S, dims)(Z) if S else frozenset())

def make_affine_H(Z):
    """hull for the alphabet of affine equalities sum a_i z_i = b over Q: grid points in the affine span"""
    def H(S):
        S = sorted(S)
        if not S: return frozenset()
        p0 = sp.Matrix(S[0]); D = [sp.Matrix(p) - p0 for p in S[1:]]
        if not D or all(d.is_zero_matrix for d in D): return frozenset([S[0]])
        Mt = sp.Matrix.hstack(*D)
        r = Mt.rank()
        return frozenset(p for p in Z if sp.Matrix.hstack(Mt, sp.Matrix(p) - p0).rank() == r)
    return H

def make_complete_H():
    return lambda S: frozenset(S)

# ------------------------------------------------------------------ linear interfaces (Goursat)
def colspace(Mx):
    if Mx.cols == 0: return Mx
    cs = Mx.columnspace()
    return sp.Matrix.hstack(*cs) if cs else sp.zeros(Mx.rows, 0)

def rank(Mx): return Mx.rank() if Mx.cols else 0

def intersect(A, B):
    if A.cols == 0 or B.cols == 0: return sp.zeros(A.rows, 0)
    N = sp.Matrix.hstack(A, -B).nullspace()
    return colspace(sp.Matrix.hstack(*[A * v[:A.cols, :] for v in N])) if N else sp.zeros(A.rows, 0)

def coupling(V, nx, nz):
    """V: basis (columns) of a subspace of Q^nx (+) Q^nz.  Returns dims and the Goursat coupling
    c = dim pi_Z V - dim(V n Z) = dim pi_X V - dim(V n X)."""
    n = nx + nz
    EX = sp.Matrix.hstack(*[sp.eye(n)[:, i] for i in range(nx)]); EZ = sp.Matrix.hstack(*[sp.eye(n)[:, nx + i] for i in range(nz)])
    piX, piZ = colspace(V[:nx, :]), colspace(V[nx:, :])
    VX, VZ = intersect(V, EX), intersect(V, EZ)
    return dict(dimV=rank(V), piX=rank(piX), piZ=rank(piZ), VX=rank(VX), VZ=rank(VZ),
                cZ=rank(piZ) - rank(VZ), cX=rank(piX) - rank(VX), piZ_basis=piZ, VZ_basis=VZ[nx:, :] if VZ.cols else sp.zeros(nz, 0))

def effect(V, nx, P):
    """x-projection of V n (X (+) P): the T-side models compatible with U's interface projection P"""
    nz = V.rows - nx
    Pfull = sp.Matrix.vstack(sp.zeros(nx, P.cols), P) if P.cols else sp.zeros(nx + nz, 0)
    EX = sp.Matrix.hstack(*[sp.eye(nx + nz)[:, i] for i in range(nx)])
    sub = intersect(V, sp.Matrix.hstack(EX, Pfull) if P.cols else EX)
    return colspace(sub[:nx, :]) if sub.cols else sp.zeros(nx, 0)

def same_space(A, B):
    ra, rb = rank(A), rank(B)
    if ra != rb: return False
    if ra == 0: return True
    return rank(sp.Matrix.hstack(A, B)) == ra

def reduced_message(V, nx, P):
    """at most c(T) interface equalities that have the same effect on T as 'z in P'"""
    nz = V.rows - nx
    info = coupling(V, nx, nz)
    piZ, K0 = info['piZ_basis'], info['VZ_basis']
    Peff = colspace(sp.Matrix.hstack(*(c for c in [intersect(P, piZ) if P.cols else sp.zeros(nz, 0), K0] if c.cols))) \
        if (P.cols or K0.cols) else sp.zeros(nz, 0)
    annP = (Peff.T.nullspace() if Peff.cols else [sp.eye(nz)[:, i] for i in range(nz)])
    annPi = piZ.T.nullspace() if piZ.cols else [sp.eye(nz)[:, i] for i in range(nz)]
    chosen = []
    base = list(annPi)
    for f in annP:
        trial = sp.Matrix.hstack(*(base + chosen + [f]))
        if trial.rank() > (sp.Matrix.hstack(*(base + chosen)).rank() if base + chosen else 0): chosen.append(f)
    Mmsg = sp.Matrix.hstack(*chosen).T if chosen else sp.zeros(0, nz)
    kerM = colspace(sp.Matrix.hstack(*Mmsg.nullspace())) if Mmsg.rows else sp.eye(nz)
    return Mmsg, kerM, info
