"""N179 generic finite consequence systems (any statements, any semantics, finite model set).

A consequence system is (Sigma, M, |=). Here M is a finite list of models and each statement is
represented extensionally by the frozenset of models where it is true, so any language whatsoever
(Boolean, arithmetic, geometric, mixed) can be encoded once its finite models are listed.
An alphabet A is a list of statements; a linear alphabet is a list of feature functions over Q,
whose statements are all equalities  sum c_i phi_i = 0.
"""
from fractions import Fraction as F
from itertools import combinations
import sympy as sp

# ------------------------------------------------------------------ general (set-based) operators
def Mod(T, M):
    """models satisfying every statement of T (statements are frozensets of models)"""
    out = set(M)
    for s in T: out &= s
    return frozenset(out)

def Th(K, A):
    """statements of alphabet A true throughout model class K"""
    return [s for s in A if K <= s]

def F(T, M, A):
    """F_A(T): all alphabet statements entailed by T"""
    return Th(Mod(T, M), A)

def hull(K, M, A):
    """H_A(K) = Mod(Th_A(K)): models indistinguishable from K by A-consequences"""
    return Mod(Th(K, A), M)

def overlap(T, U, M, A):
    """hidden overlap O_A(T,U) = F_A(T u U) minus Cl_A(F_A(T) u F_A(U)), where Cl_A is semantic A-closure"""
    joint = F(list(T) + list(U), M, A)
    sep = Th(Mod(F(T, M, A) + F(U, M, A), M), A)
    return [s for s in joint if s not in sep]

# ------------------------------------------------------------------ linear alphabets (feature equalities over Q)
def evals(K, phi):
    """evaluation matrix rows phi(m) for m in K (phi: list of callables)"""
    return sp.Matrix([[f(m) for f in phi] for m in sorted(K)]) if K else sp.zeros(0, len(phi))

def W(K, phi):
    """all linear equality consequences c.phi = 0 holding on K: the kernel of the evaluation matrix"""
    E = evals(K, phi)
    if E.rows == 0: return sp.eye(len(phi))
    ns = E.nullspace()
    return sp.Matrix.hstack(*ns) if ns else sp.zeros(len(phi), 0)

def dim(Wm):
    return Wm.rank() if Wm.cols else 0

def span_sum(*Ws):
    cols = [w for w in Ws if w.cols]
    return sp.Matrix.hstack(*cols) if cols else sp.zeros(Ws[0].rows, 0)

def intersect(W1, W2):
    """basis of the intersection of two column spaces"""
    if W1.cols == 0 or W2.cols == 0: return sp.zeros(W1.rows, 0)
    N = sp.Matrix.hstack(W1, -W2).nullspace()
    vecs = [W1 * v[:W1.cols, :] for v in N]
    return sp.Matrix.hstack(*vecs) if vecs else sp.zeros(W1.rows, 0)

def linear_closure(Wsub, M, phi):
    """semantic closure within the linear alphabet: consequences of the models satisfying all equalities in Wsub"""
    K = [m for m in M if all(sum(Wsub[i, j] * phi[i](m) for i in range(len(phi))) == 0 for j in range(Wsub.cols))]
    return W(frozenset(K), phi)

def linear_overlap_filtration(T, U, M, phi):
    """W(T)+W(U)  <=  Cl_A(W(T) u W(U))  <=  W(T u U).  Returns the three dimensions:
    rule gap = dim Cl - dim(sum)   (linear combination is incomplete for A-reasoning on these models)
    alphabet gap = dim W(TU) - dim Cl  (A-hull does not commute with intersection)"""
    KT, KU = Mod(T, M), Mod(U, M)
    WT, WU, WTU = W(KT, phi), W(KU, phi), W(KT & KU, phi)
    S = span_sum(WT, WU); dS = dim(S)
    Cl = linear_closure(S, M, phi) if dS else W(frozenset(M), phi)
    return dict(sum=dS, closure=dim(Cl), joint=dim(WTU))

def mixed_decomposition(T, U, V, M, phi):
    """delta = dim W(TUV) - dim W(TU) - dim W(TV) + dim W(T);  synergy S = dim W(TUV) - dim(W(TU)+W(TV));
    redundancy R = dim(W(TU) n W(TV)) - dim W(T).  Theorem: delta = S - R (modular law)."""
    K = lambda *X: Mod([s for x in X for s in x], M)
    WT, WTU, WTV, WTUV = W(K(T), phi), W(K(T, U), phi), W(K(T, V), phi), W(K(T, U, V), phi)
    delta = dim(WTUV) - dim(WTU) - dim(WTV) + dim(WT)
    S = dim(WTUV) - dim(span_sum(WTU, WTV))
    R = dim(intersect(WTU, WTV)) - dim(WT)
    return dict(delta=delta, synergy=S, redundancy=R)

# ------------------------------------------------------------------ load-bearing and relevance
def minimal_sufficient(T, phi_stmt, M):
    """all inclusion-minimal subsets S of T with S |= phi_stmt (exhaustive; small T only)"""
    mins = []
    for r in range(len(T) + 1):
        for S in combinations(range(len(T)), r):
            if any(set(m) <= set(S) for m in mins): continue
            if Mod([T[i] for i in S], M) <= phi_stmt: mins.append(S)
    return mins

def load_bearing(T, phi_stmt, M):
    return [i for i in range(len(T)) if not Mod([T[j] for j in range(len(T)) if j != i], M) <= phi_stmt]
