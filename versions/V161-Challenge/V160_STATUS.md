# V160 · Recursive bound proof tasks and named proof DAGs

15 December 2026. Opt-in continuation of V159 (V159_STATUS.md).
Inherited engine source, tests and historical records are retained unchanged.
Adds psolve/recursive_bounds.py, experiment, eight regression tests, and
checked proof/task/experiment records.

## Mechanism

One existing task population contains local table, bounded search and source
cover jobs behind a single new recursive_bound control adapter. Every
non-leaf job has actual immutable successful task dependencies for its
chosen local evidence. The host descends strictly by local cardinality,
selects offers using ordinary T minimum verified against literal selection,
and resumes the generator and retained worker across paid quanta. The
candidate grammar is still supplied coordinate fibers/index chunks and
conflict block overlap; size caps now include up to 96 for this experiment
(within existing 128 global projection capability on each local restriction).
This extends a size budget, not a mathematical rule. Larger-block search
may return a replay-checked incomplete interval; only its actual upper is
used, never a greedy guess. A cover-only proof or unresolved block's
trivial residual cardinality is also admissible. Mixed table/scalar/trivial
covers use the same positive weighted coverage inequality. No new T opcode
or branch law; the existing optimizer _offer is inherited.

The content-addressed proof DAG stores exact normalized induced conflict
relations. Verifier checks every named dependency against its exact induced
relation and validates positive weighted coverage, weighted sums and
search snapshots. Strict descent prevents cycles; no foreign bound status
is transferred by resemblance. Table names inherited from V158 hash the
relation, so the memo additionally binds the full body hash. Cached status
is restricted to the exact in-process verifier, checking content/dependency
identity on each use. A fresh independent verifier replays the complete
reachable DAG. Actual term tasks check coverage/sum of the source covers.
Cold construction loads a checked V156 global d4 projection, not archived
V158/V159 local proofs. No cap-set formula or optimum supplied to selection.

## Results

Cold d4: task stack 81 -> 27 -> 9. Twenty-seven-point worker pauses at
32,768 search nodes with exact dependency on one table task. Same worker
resumes and proves local optimum 9 at 75,910 nodes (V159 75,847).
Three separate covers share one 512-entry exact local table; cold V159
constructed 17,426 entries. D4 parent uses ten covers and 12,000 nodes,
returns [18,27]; total constructed search 87,910, replay 87,910 (one
replay per verified search node in DAG), 512 table generation and replay
entries. 81-point proof is incomplete; upper 27 is valid. A fresh checker
replays 87,910 nodes once across its three named proof nodes.

Warm d5: root certificate contains 5 covers (two 9-point partitions, two
27-point partitions and one 81-point partition) referencing the same
3-node DAG. Zero newly generated local table entries or new search nodes,
zero redundant search/table replays in live verifier. Checked original
witness 37, upper 81. Independent source checker reconstructs all needed
restrictions and replays all 87,910 search nodes once. D5 global projection
never performed. No exact solution claimed.

Important negative result: trying the 81-point restriction route does not
improve 81. It requires 1,987,983 ordered assignments for discovery and a
further 1,987,983 for independent source restriction rechecks inside the
live verifier, compared with V159's 393,660 and 196,830. The configured
probe ceiling 2M and per-block cap 600k are explicit separate resource
budgets; the repeated source checks aren't free. The extra 81-point route
is redundant numerically here, and we do not claim a total speedup.
The 81-point worker's 12k-node search also does not improve its cover
bound. A future policy should price verifier and projection cost as well
as construction, skip redundant unpromising routes and prefer cheaper
equivalent evidence. Independent validation cost is additional.

## Unrelated controls

35-point coupled seven-cycles (V159): exact optimum 15, 0 branch nodes,
152 newly generated table entries vs V159 adaptive 132, fixed 20,676.
Original literal witness checked. Recursive controller spent 20 extra
entries on alternative structures; not universal improvement.

60-point seeded random graph (seed 160, edge probability .16; no coordinate
or component labels): old optimizer at 3000 branch nodes [16,23]. V160 at
same total branch-node allowance (482 subproblem and 2518 outer nodes)
[16,23], plus 28,944 table entries and 3,000 replay nodes. Both witnesses
checked. Same bound at extra work, a clear null/negative efficiency result.
No exact optimum claim. This stress case was added after initial
cap-set and coupled-cycle runs; not a prospectively frozen blind suite.

## Limits / V161 recommendation

- Same engine population, actual dependency DAG, but host still orchestrates
  recursion and supplied static candidate tiers; not yet learned arbitrary
  proof strategy. Pending generator state is in-memory, not a durable
  cross-process continuation. Task dependencies are strict and acyclic.
- Session-local cached proof verification doesn't imply zero-cost source
  rechecking or permanent trust. Full proof DAG exported for fresh replay.
- Larger blocks rely on supplied generic partition grammar; no cap-specific
  operation, no full d5 optimizer. Branching at 12k d4 does not close 27.
- Resource ledger covers new table entries, branch nodes, source assignment
  probes. Verification work metered separately, not a common total cost
  budget; candidate scoring, compilation and interpreter effort not fully
  metered. Larger candidates can be expensive without improving the bound.
- Next: generalize the engine's internal optimization target to the value
  of additional evidence per complete cost (including proving, binding,
  verification and use), and make cover selection revise itself after
  measured outcomes. Compare cold/warm under matched total work and more
  difficult non-coordinate problems. Try genuinely different overlapping
  covers only when predicted marginal gain warrants the cost, rather than
  extending block size by itself.

Validation: 456 regression tests passed in V160 worktree (eight new).
Inherited file-close warnings still present. Release verification streams
all ZIP members against their file hashes, extracts new/changed members
and hardlinks verified unchanged history into a hybrid verification tree
under disk capacity. This is not a fully independent archive extraction.
