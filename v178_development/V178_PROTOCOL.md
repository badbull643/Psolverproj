# V178 protocol (frozen before primary inputs)
Research question: does the grammar itself grow from verified constructed
objects, and does activating them improve subsequent autonomous search under
equal resource limits? Is a constructed intermediate predicate reusable?
Natural-language interpretation is outside the scope. No problem labels,
discipline identifiers, expected programs, known solutions, prior catalogues,
or answer oracles supplied to the engine. Formal contracts include types,
literal finite input sets, and predicates for correctness; proof contracts
include premises and target, with inherited exact symbolic kernel.
Pilot exercises precede freezing and are not counted. This is a designed
sequential curriculum, not a random sample of mathematical problems.
Arms (identical cold process, same ordered tasks, empty initial catalogue):
* fixed: elementary search, no saved abstractions, cut constructor enabled.
* name: name verified constructions but do not enable invocation; cut enabled.
* grow: dynamic grammar, cut constructor withheld (ablation).
* cut: dynamic grammar including cuts (default full V178).
All rows exhaustive on specified finite inputs; not universal proof over
unseen inputs. A cut is a supplied conjecture interface (A,B,C, permitted
variables), not automatic decomposition of an arbitrary target; synthesis
must find L and check A => L, (L or B) => C, A proper subset L proper subset C.
General search mechanism fixed; newly discovered expression bodies and actual
proof steps are not supplied. Composite operations cost one search production,
while expanded primitive cost is measured separately. No assertion of runtime
speedup without measuring it. Same max 30,000 expression candidate trials,
five production cost, six seconds internal deadline; symbolic proof depth two
and 4096 states. All time, candidate and depth failures retained. External
watchdog 12 seconds. Four arms may execute concurrently; wall time includes
process startup, I/O, and CPU contention. Catalogue hashes tracked before and
after; independent replay of every successful certificate, including named
invocation and expanded proof; check no unauthorized catalogue changes.
Separate diagnostics (not primary scores): depth ladder, extended domains,
and inherited test suite. Distinguish new path from inherited .py/.txt route.
