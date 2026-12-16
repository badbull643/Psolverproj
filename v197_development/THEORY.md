# V197: removing supplied B composition and reconstructing from proofs
The mathematical kernel is unchanged. V196 had a supplied contract
C.contract and manually assembled proof/fibre-evaluate and
proof/refined-evaluate wrappers. These are **nonprimitive proposal
constructions** distinct from the existing checker and V189 fibre
primitive. V197 ablates their construction in the online learned and
empty routes; C.Checker continues to validate all old and new proofs.
The inherited V191 route is not ablated, and can still independently
solve using its old typed inference grammar.

V131 extraction adapted to interned B proof DAGs: traverse connected
prefix cuts (one or two proof nodes); every downstream proof not in
the cut is explicit boundary. Retain exact source provenance, but
replace boundary proof bodies with typed holes. No hidden support
premises. Rigid operation and contract subobjects recur; whole
evaluation tasks and terms become opaque well-typed holes to avoid
binder capture, integer literals become typed holes even if equal
across observations; boundaries preserve exact task shapes. The
actual V128 Generalizer._id vector-based shared hole allocator is
reused for B. This is not V128's full abstract algebraic guard repair:
learned schemes are conditional proof *program proposals*, not
abstract certified universal theorems. V130-style branch-local
matching binds exact input task and boundary proofs, rejects proposal
metas in bindings, and expands a complete proof DAG using B arena.
Check every source cut reconstructs exactly and independently validate
on distinct source contexts. Use actual V132 subsets enumerator,
validation coverage then size, including empty. Named by content hash;
library is data, excludes concrete source answers and proofs.
At invocation generate premise task through mined contract object
and existing primitive C.offers; check primitive proof plus any
already checked refinement boundary. Only the generic learned
program assembles the root proof; exact C.Checker checks the result.
The learned program has no privileged proof rule. On failure legacy
and other shared jobs continue. This reconstructs a reusable
composition from exact recurring prior proofs; does not invent scalar
laws or reconstruct the V189 primitive from minimal arithmetic.
