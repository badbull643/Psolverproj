---
title: "Hard true statements on explicit cubic graphs"
subtitle: "Compact verifiers, Cutting Planes and structural robustness"
---
**Research paper 03 · Internal theorem draft · 4 December 2026**

## Abstract

We construct explicit simple cubic graphs whose natural stable-set integer programs have a growing interval of true independence-number upper bounds requiring stretched-exponential semantic Cutting Planes refutations and arbitrary integer-disjunction branching trees. At a relaxed endpoint, ordinary Cutting Planes has a linear-length proof. The construction encodes private clique and colouring verifiers, preserves labelled conflicts through a cubic degree-reduction gadget, and uses published monotone real interpolation theorems. It also tolerates vertex-supported edge changes. This is an explicit family, not a random-cubic theorem.

## 1. Statement and scope

For sufficiently large $M$, take $k=\lfloor(M/\log_2 M)^{2/3}/8\rfloor$, $c=k-1$, and a positive integer $R$ polynomially bounded in $M$. There is a simple cubic graph $G$ on $n=\Theta(RM^2\log M)$ vertices and a threshold $T$ with $\alpha(G)=T-R$.

Consider the natural integer program

$$0\le u_v\le1,\qquad u_v+u_w\le1\ (vw\in E(G)),\qquad \sum_v u_v\ge t+1,$$

with all variables binary. For $T-R\le t<T$, the program is infeasible, but any semantic Cutting Planes (CP) refutation of length $s$ satisfies

$$\log_2 s=\Omega((M/\log M)^{1/3}).$$

For arbitrary integer-disjunction branch-and-bound (B&B) with LP-infeasible leaves, the lower bound on log size has an additional divisor $\log n$. For $t\ge T$, syntactic CP proves infeasibility in $O(n)$ lines. For $t<T-R$, the statement is false and has an explicit independent-set countermodel.

With $R=\lceil M^{1/3}\rceil$, both lower bounds imply $2^{\Omega(n^{1/8})}$. With $R=\lceil\log M\rceil$, both imply $2^{\Omega(n^{1/6-\epsilon})}$ for any fixed $\epsilon>0$. These are lower bounds for specified proof systems, not all algorithms. The graphs need not be connected.

## 2. External theorems used

Three published results are essential. Pudlák's monotone real-circuit theorem separates graphs containing a $k$-clique from $c$-colourable graphs and gives size $2^{\Omega((M/\log M)^{1/3})}$ at the parameters above. Hrubeš's semantic CP interpolation theorem turns a binary semantic CP proof of a suitable split Boolean inequality system into a monotone real circuit with size linear in proof length plus polynomial overhead. Gläser and Pfetsch's general-disjunction B&B interpolation theorem gives a real separator whose log size is $O(\log(D+2)(\log(D+2)+\log(s+1)))$, for $D$ variables and $s$ leaves. The required shared-coefficient signs are checked in Section 5. Boolean monotone circuit lower bounds alone would not suffice.

## 3. Compact private verifiers

Use two disjoint private Boolean variable sets. The left verifier chooses exactly $k$ of $M$ labels by membership bits $s_i$, and computes proxies $l_{ij}=s_i\land s_j$. The right verifier assigns each label a binary word encoding one of $c$ colours, and computes $r_{ij}$ indicating equal colours. Neither verifier contains the input host graph. Host-edge labels will be used only in the interpolation argument.

The membership count uses a binary accumulator of width $\lceil\log_2(M+1)\rceil$. Colour range is checked by a binary comparator; equality uses bitwise XNOR and an AND chain. Both circuits have $O(M^2\log M)$ gates and can be encoded by clauses of width at most three: introduce a private bit for each gate and forbid every inconsistent input-output triple, adding unit clauses for required outputs and constants. Every legal choice extends to a satisfying assignment, and every satisfying assignment represents a legal choice. In particular the colour-range check must not be replaced by a single wide clause for each invalid code.

Translate each verifier to a graph: a two-vertex clique per Boolean variable (its two values), and a clique of at most three vertices per clause (its literal occurrences). Join a literal vertex to the incompatible variable-value vertex. Saturating every group is equivalent to a satisfying assignment of that verifier. Join the left value vertex $l_{ij}=1$ to the right value vertex $r_{ij}=1$, labelling the crossing edge by $ij$. Let $T_J$ be the total number of groups in the resulting graph $J$.

An independent set of size $T_J$ would saturate all groups and select a $k$-subset and a $c$-colouring of its labels. Pigeonhole forces a pair of selected labels with the same colour, contradicting the crossing edge. Conversely, colour a chosen $k$-subset so that exactly one pair repeats a colour; all other selected labels receive distinct colours. Choose one true literal per clause. This produces two saturated private sets with exactly one crossing conflict; deleting one endpoint yields an independent set of size $T_J-1$. Hence $\alpha(J)=T_J-1$.

For every host graph containing a $k$-clique, the left private set can be saturated using that clique, so every selected crossing endpoint has a label corresponding to a host edge. For every $c$-colourable host graph, the right private set can be saturated using a proper colouring, so every selected crossing endpoint has a label corresponding to a host nonedge. These implications hold separately for each side.

## 4. Cubic transport

Replace a vertex $v$ of $J$, with $d_v=\max(1,\deg(v))$, by a path of $2d_v-1$ vertices. Each odd-position vertex is a port for one incident edge. Route each edge between its assigned ports. A path independent set has size at most $d_v$, with equality uniquely achieved by all odd vertices; taking all even vertices has size $d_v-1$.

Fill every remaining degree deficit with a fresh copy of $K_4$ having one edge subdivided, attaching the subdivision vertex to the deficit vertex. This produces a simple cubic graph. Each filler contributes at most two independent vertices, attained by the nonadjacent endpoints of the subdivided edge without using the attachment vertex.

Let $B=\sum_v(d_v-1)+2\cdot$(number of fillers). For any lifted independent set, the vertices whose paths attain $d_v$ form an independent set of $J$, so its size is at most $B+\alpha(J)$. Conversely any independent set of $J$ lifts by using odds on selected vertices, evens otherwise, and the fixed filler endpoints. Equality follows. Place each filler on its original side. All private witness sizes increase by fixed side baselines, and every labelled crossing implication remains valid at its port. The lifted size is $\Theta(|V(J)|+|E(J)|)=\Theta(M^2\log M)$.

Take $R$ disjoint copies using the same labels, with $T=R(B+T_J)$. Then $\alpha(G)=T-R$. The private witness sizes sum to $T$; all crossing labels persist. The repeated labels are crucial: no direct-sum theorem about circuit complexity is needed.

## 5. Interpolation transfer

Write the private sizes as $A,C$, with $A+C=T$. Introduce separate shared host bits $z_e$ in an auxiliary split inequality system. Each side contains its private bounds, internal edge constraints and its count bound ($A$ or $C$). For a labelled crossing edge $vw$, left $v$ and right $w$, add

$$u_v\le z_e,\qquad u_w\le1-z_e.$$

On every positive host graph the left system is feasible; on every negative host graph the right system is feasible. Their union implies the natural IP over the reals: addition of these two inequalities recovers each crossing edge and addition of the counts gives $\sum u_v\ge T\ge t+1$. It is infeasible over the Boolean cube for the claimed hard interval.

For CP in greater-than orientation the second side has nonpositive shared coefficients, as required by Hrubeš. In less-than orientation put the colouring side first for Gläser--Pfetsch: its shared coefficients are nonnegative and the clique side's nonpositive. Shared Boolean bounds can be placed on the appropriate sides. The split has $D=O(n)$ variables and $O(n)$ constraints. Replay a semantic CP proof after deriving missing edges and the count in $O(n)$ lines. Interpolation and the real-circuit lower bound give the stated log-length bound. For B&B use the same branch disjunctions with zero coefficients on shared bits. Every split-system LP leaf projects into the corresponding original infeasible LP leaf. Thus the branching tree still works and its size bound follows from the second interpolation theorem. Neither argument assumes small coefficients in the original proof.

## 6. Linear-length proof at the easy endpoint

Write $U_v$ for the sum of path variables. Matching disjoint consecutive edges and adding the unmatched vertex bound gives $U_v\le d_v$. Removing an odd port $p$ splits the path into even pieces, yielding $U_v-u_p\le d_v-1$. For an original edge $vw$, add the two port-deleted inequalities and the port-edge inequality to get $U_v+U_w\le d_v+d_w-1$.

For a group of two this is its required bound; for a group of three sum the three pair inequalities and divide by two, rounding down. The resulting bound is the group's baseline plus one. A singleton uses its path bound. Each original group has size at most three, so the total number of arithmetic lines is linear in the lifted graph size. For a filler with nonadjacent endpoints $a,b$, other original vertices $c,d$ and subdivision vertex $e$, triangle bounds on $(a,c,d),(b,c,d)$ together with edges $a+e\le1,b+e\le1$ yield $a+b+c+d+e\le2$ after division by two. Sum every group and filler bound to derive $\sum u_v\le T$. This proves the easy endpoint in $O(n)$ ordinary CP lines, including axioms. No analogous polynomial B&B endpoint is claimed.

## 7. Robustness and limits

If all changed edges meet a set of $d$ vertices, the untouched induced graph is unchanged. Restricting independent sets gives $|\alpha(G')-\alpha(G)|\le d$. Restrict the private witnesses to this untouched core, losing at most $d$ vertices in total. Fix edited vertices to zero in the split system; the crossing constraints on the untouched core are preserved, and changed edges incident to fixed vertices follow from the bounds. The same interpolation argument proves hardness throughout

$$T-R+d\le t<T-d.$$

Below $T-R-d$ the claim is false, as certified by restriction of a maximum witness. Substituting zero for the edited vertices in the easy endpoint proof and adding their upper bounds gives an $O(n)$ CP proof at $t\ge T+d$. Edits need not preserve cubic degree. The intermediate strips are not classified by this argument.

## 8. Status and references

Eight finite graph constructions, 26,268 private witness pairs and 729,758 CP lines (including axioms) were checked in the recorded run. These tests do not minimise actual refutations. The construction and reductions remain internally derived; independent verification and comprehensive novelty assessment are outstanding. The separate random-cubic candidate is not used.

**References.** P. Pudlák, *Lower bounds for resolution and cutting plane proofs and monotone computations*, JSL 62 (1997). P. Hrubeš, *A note on semantic cutting planes*, ECCC TR13-128, Theorem 1, <https://users.math.cas.cz/~hrubes/PDFs/SCP.pdf>. J. Gläser and M. Pfetsch, *Sub-Exponential Lower Bounds for Branch-and-Bound with General Disjunctions via Interpolation*, SODA 2024, Theorems 2 and 4, <https://arxiv.org/abs/2308.04320>.

**Technical supplement:** `sources/03_cubic_graphs/` contains the complete compact verifier manuscript, previous construction and transfer notes, review checklist, checker and log.
