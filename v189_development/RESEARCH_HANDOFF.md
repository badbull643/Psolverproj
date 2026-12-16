# Beyond V189 — search over proof programs, not supplied procedures

V189 introduces a concrete compositional instruction language and exact
semantic interfaces, but the scheduler remains structural and applies
a supplied sequence of candidates. The checker is separately callable
and does not rerun the candidate scheduler; it still shares trusted
lowering, algebra, and certain execution kernels. The engine does not
learn arbitrary sound primitive inference laws.

The next major step is to turn *partial programs* and their open
obligations into first-class searchable objects. Generate candidate
instructions from the types and denotation contracts rather than
hardwired sequences. Allow concurrent alternative representations
under one metered work queue and rank by checked progress (e.g. smaller
carrier, tighter bound, fewer open obligations, compositional cost).
Re-use partially proven transformations after failure and learn
parameterized program fragments that can instantiate across several
instruction families, not only local relation materialization.

A proof can then combine abstraction, construction, decomposition,
counterexamples, and exact verification in structures not chosen by
the developer. Keep a small trusted kernel; semantic laws must be
checked, not learned as unchecked claims. General open-ended tasks
require richer mathematical input and independent, genuinely held-out
benchmarks beyond the current engineered finite and polynomial suite.
Do not equate high regression coverage with G1 completion.
