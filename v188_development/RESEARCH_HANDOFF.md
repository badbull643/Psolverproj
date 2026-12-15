# Beyond V188: unified transformation programs

V188 removes the requirement that an optimizer search the original
object space, and cleanly separates proposed proof programs from
admission. It still supplies four semantic constructors and a sequential
allocation policy; it does not freely compose every constructor across
the same problem. Relative clique fragments transfer only after checked
instantiation and are not unrestricted new theorem invention.

The next major research direction is a single typed intermediate
language for proof-producing transformations, with explicit source and
target denotations, fibres, multiplicity, conservation, aggregate and
bound contracts. Lift V187 and V188 constructions into this language
and permit the engine to synthesize and compose programs in any order,
including recursively creating fresh obligations. The checker should
validate a proposed program without re-running discovery. Search should
maintain multiple partial programs, use failed obligations as evidence,
and learn abstractions that span representation families rather than
only relative clique offsets.

Benchmark same inputs and wall/paid budgets, plus independently designed
cross-representation tasks; report proof composition depth, newly
synthesized programs, exact checked coverage, and transfer over empty
library. Retain V187 and V188 controls. Goal is not another list of
manually selected techniques: solve open-ended tasks via invented
compositions of a small semantic vocabulary.
