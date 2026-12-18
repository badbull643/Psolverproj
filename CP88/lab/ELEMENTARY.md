# Can elementary operations reconstruct definition use?

Yes for proposal generation in this restricted experiment. The proof still depends on an external checker that knows the meaning of equivalence. The checker can identify a correct instance by matching both sides, which is already much of the work of direct expansion. Enumerating before checking is a test of expressiveness, with no demonstrated efficiency advantage over direct matching.

## Hand trace

Input is a B tree iff(D(?x,?y), exists(=(?y, *(?x,#)))) and the statement D(a,b). Question marks mark replaceable atoms. The bound marker # belongs to one existential, with no nested binders.

1. Extract child 1 of the law, the entire existential expression.
2. At path [0,0] find ?y. Replace every occurrence by the subtree at statement path [1], namely b.
3. At path [0,1,0] find ?x. Replace every occurrence by the subtree at statement path [0], namely a.
4. The result is exists w. b = a·w. The verifier checks the input and output against opposite sides of one trusted equivalence under a single substitution.

These paths are search outputs. The proposer enumerates all distinct law fragments and breadth-first replacements of marked atoms by statement subtrees, capped at 6,000 proposals per law and statement. It has no branch on D, multiplication, iff or exists, and no pattern matcher. Global replacement of a marked atom is itself a supplied primitive. Tree structure, ordered arguments, variable marking, breadth-first search, deduplication and the stopping test are supplied.

For D(b,c) the same instructions give exists w. c=b·w. For D(a,c) they give exists w. c=a·w. The controller assigns fresh local names to the two premise witnesses and a hole to the objective. The earlier equality search uses the supplied associative law to reach c=b·y=(a·x)·y=a·(x·y). The controller assumes each statement has one applicable existential equation, with the goal hole on the right. It does not search subsets or backtrack among multiple valid conversions. Earlier experiments remain separate. Inputs are trusted, well-formed, single-domain fixtures with total operations.

## Results and limits

* The original used 63 proposals per statement, then four equality states. A three-link chain also succeeded. Removing extraction, copying proper subtrees or replacement separately stopped the original proof in this grammar.
* Removing the equivalence or associativity stopped the proof. Reversing the divisibility goal failed. One-way implication and an unlabeled pair were refused by the equivalence checker. These are tests of the fragment, not proofs of general impossibility. Four damaged certificates were rejected.
* A distractor first raised the count to 137 per statement. Reversing the equivalence took 55. Fixed paths failed on reversal. Six renamed examples with a nested argument used 249 proposals each from scratch and three checked outputs with fixed paths.
* Conversion alone handled unary duplication, reverse use and ternary permutation, and rejected a repeated-variable clash. Ternary permutation took 372 proposals. No broad generalization claim follows.
* In a separate six-problem run, the controller tries saved path sequences, then enumerates on a miss. Provisional paths may be reused within the same proof. Only a verified proof commits them to memory as B objects. Fresh proposal counts were 63, 0, 55, 0, 0, 0. The six problems used 16 successful and 9 failed cached attempts as well. Every equality proof was searched again. The memory contains two positional procedures. The retention policy is hand-written.

All panels are constructed diagnostics. Counts exclude internal generation work, verifier costs and equality search. The next test should withhold per-conversion feedback and return only whole-proof success, measuring whether a reusable operation sequence remains discoverable and how the search cost changes.

## Reproduce

Use Python 3.12, standard library only. Run python3 probe.py and python3 retention.py. They check against primitive.jsonl and retention.json. In retention.json each attempts pair gives failed cached programs and new enumerated proposals for one statement. Zero new proposals means a cached program succeeded. The new experiments import lab.py and the archived CP85 runtime. They do not call conversion.py. Run python3 verify.py, python3 trial.py and python3 menu.py for the earlier panels. See README.md and REPRESENTATION.md for the previous scope.
