# Exact construction of finite solving programs

A literal finite question is lowered using V185's term semantics into an
expression DAG over independent finite slots and validity indicators.
For each scalar expression, V186 constructs either a scoped finite table
or a functional relation on operand variables and a fresh output
variable. Each output has exactly one admissible value for given inputs.
A primitive gate can be any supported scalar operation; finite relation
rows are evaluated, not assumed. Associative operations admit any binary
grouping; candidate group costs are estimated from domains. The
compiler chooses from table and circuit representations by estimated
work, not a fixed domain technique or width cap. Bounds used for
economic selection are not correctness assumptions.

For count/exists/forall, valid rows have weight 1, forbidden rows absent.
For maximum/minimum use max-plus/min-plus (absence = impossible), and
for totals the dual-number semiring (count,sum):
(a,b)+(c,d)=(a+c,b+d), (a,b)*(c,d)=(ac,ad+bc).
A score factor has weight (1,s) or s for optimization.
Conjunction indicators and additive scores can be split by distributivity.
For forall count counterexamples and test zero. No answer from an empty
optimization is admitted. All auxiliary domains are exactly generated
finite images of local relations, including feasible overapproximations
of correlated input combinations. Graph constraints subsequently remove
those inconsistent combinations.

Invariant: reduce over all live variables of product of all factors,
with absence the additive zero. Joining two factors is multiplication
over common assignments; eliminating a variable joins ALL incident
factors then marginalizes over it. Factors not incident commute through
this reducer by distributivity. Free variables contribute their domain
multiplicity (or neutral cost). Any permutation of variable elimination
is valid, including any introduced variable. No guessed independence.
The constructed program records each operation, representation, joins
and reductions. Replay recompiles from the literal input, executes the
portable program without search or training, checks exact expansion,
closure, factor history and value. It shares the semantic kernel, not
an independently implemented theorem prover; independent reference
answers give a separate check.

A dense contraction cost beyond remaining resources creates a scoped
obligation, not a proof that no better program exists. A repair can
construct a quotient: two values of a variable are equivalent iff
every incident weighted factor slice is exactly identical after removal
of that variable. All rows and zero/absent rows are represented by the
complete sparse slice. Replace each equivalence class by one value,
coalesce equal rows and insert its exact multiplicity weight. Product
and marginal preserve the invariant for all continuations. Class
membership and sizes are replayed from the network, not learned labels.
A failed macro guard commits only its verified prefix and leaves the
remaining obligation for further construction. Failed compile of a
dynamic finite literal can be discharged by the metered literal
interpreter; partial operations are evaluated only on relevant rows.
No finite enumeration proves an infinite-domain assertion.

## Self-constructed operations
Successful elimination traces can be abstracted at every connected
consecutive subprogram, subject only to promotion-work budget. A macro
contains relative addresses into earlier boundary variable lists, and
rooted incidence signatures as applicability suggestions. No original
slot values, numeric answers, variable IDs or task-specific parameter
values are embedded. The catalogue keys are hashes of bodies. Calling
a macro executes actual eliminations, not an answer lookup or route
selection. It may execute a prefix or fail its guard; only fully
executed multi-instruction calls count as complete transfer.
The checker needs no evidence of generalization from examples: any
legal instantiated program maintains the invariant. Training is needed
for economic relevance, not mathematical soundness.

## Remaining supplied structure / limitations
The trusted term semantics, exact finite lowering and algebras, sparse
join/reduce/equivalence operations, two representation choices, greedy
cost model, local quotient trigger, macro relative-address language,
incidence signatures and ranking are supplied. This is not an arbitrary
program synthesizer or unbounded theorem prover, and not a proof of
optimality of chosen program. Representation choice and program search
remain greedy; candidates can exhaust time/work. No structural
width/arity/depth cap in the new VM; Python runtime/memory bounds remain.
General evaluation can execute newly constructed program macros, but
V185 pointwise typed operation synthesis is still separate; its scalar
catalogue is not yet integrated with the relation VM. There is no
universal real/infinite-domain proof or autonomously learned primitive
semantics, no self-modifying verifier. These are substantive outstanding
G1 gaps, not scheduling issues. Old V185 implementations are preserved
as controls and compatibility entry for construction.
