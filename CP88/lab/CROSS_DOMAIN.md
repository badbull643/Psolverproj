# PSolver | Which parts of a proof transfer?

This is a standalone follow-up to COMPARISON.md. Read TRANSFER_PROTOCOL.md for the initial scope. The two-route and robustness checks were added after the primary trials. All examples were constructed for this diagnosis. No production or upstream change.

## The experiment

The original blind search found a divisibility script and, separately, a strict integer order script at 2,331,586 whole candidates each. These counts are over the equation language in FINAL_ONLY.md. We verified that the positive-increment witness is admissible separately. Two B comparisons, one between the supplied definitions and one between successful programs, found a single corresponding change. The induced B program copies the symbol at definition address (3,2,3,1) into the witness at program address (3,1). Addresses include operator nodes and start at one. The code supplying this learning rule only accepts unique changed symbol pairs and does not interpret their names. The primitive copy operation, positional language and alignment strategy are supplied. A reversed definition layout breaks this positional recipe.

The inferred edit was tested on word prefix, word suffix and integer congruence modulo 3. The target derivation uses the archived interface matcher to place premises and the earlier supplied inliner to expand longer proofs. For each relation there are 2 + 6 + 24 = 32 permutations of two-, three- and four-premise chains, all using the same names and operand layout. Each ordered fixture submits one constructed script per arm. A cold two-premise prefix search regenerated the edited script at attempt 2,331,586. Prior training, B comparison and ordering are extra work. No runtime claim follows.

| Witness relation | Literal divisibility script | Edited, equation alone | Edited, full check |
|---|---:|---:|---:|
| Divisibility, source | 32 | 32 | 32 |
| Integer strict order, source | 0 | 32 | 32 |
| Word prefix | 0 | 32 | 32 |
| Word suffix | 0 | 32 | 32 |
| Congruence modulo 3 | 0 | 32 | 32 |
| Integer adjacency | 0 | 32 | 0 |
| Integer inequality (distinct values) | 0 | 32 | 0 |

The last two rows count rejected scripts. Some longer chains can entail stronger conclusions under additional assumptions. A single two-premise countermodel suffices to refute each universal transitivity claim.

## What the terms mean

The trusted interpretation for each row is R(a,b) iff there exists x in W with b = a ⋆ x. The equation layer treats names as carrier elements and never claims that its witness belongs to W. The extra checker proves membership of each witness tree from its leaves and available binary closure evidence. It trusts the declared definitions, associativity and closure axioms. It does not derive them from arithmetic or inspect the real-world meaning of a symbol. In particular, the earlier unguarded equality certificate alone is insufficient for restricted witnesses. Domain annotations belong to the fixture and are passed separately to the guarded checker. transfer_checks.py cross-checks the stored declarations against the intended fixtures.

| Relation | Operation | W |
|---|---|---|
| Integer divisibility | multiplication | integers |
| Integer strict order | addition | positive integers |
| Prefix | concatenate in argument order | all words |
| Suffix | concatenate in reverse argument order | all words |
| Congruence modulo 3 | addition | integer multiples of 3 |
| Adjacency | addition | −1 and 1 |
| Distinct integers | addition | nonzero integers |

For example, b = a + x and c = b + y imply c = a + (x + y). For strict order, positivity survives addition. For adjacency, steps 1 and 1 yield a step of 2. For distinctness, 1 and −1 yield zero. The equation is correct in all three settings. Removing closure evidence from strict order also blocks the script, even though the theorem is true. Never turn a rejection into a counterexample.

The friendly-pair example uses a supplied symmetric three-vertex path with no loops. Friendship and adjacency each have the explicit counterexample (0,1,2), while distinctness has (0,1,0). All three pattern-match the transitivity request. Friendship has no supplied witness definition and was tested only as a graph. The path demonstrates failure of an implication for unrestricted symmetric friendship relations, not a claim about specific people.

## A different proof family

Subset uses A ⊆ B iff A ∩ B = A. Breadth-first equality search found a four-step proof after 20 expanded states. These are intermediate-state search counts, incomparable with blind submissions.

    A ∩ C = (A ∩ B) ∩ C = A ∩ (B ∩ C) = A ∩ B = A

The same positional rewrite script works for integer ≤ via minimum, and inclusion of fixed-width bit sets via bitwise AND. No fresh search is needed for transfer. Separate searches for each target were run as controls. In this panel plain_case supplies the equation representation. These runs test the rewrite part of the source programs. The full witness grammar is not forced onto plain equations.

| Target | Divisibility rewrite sequence | Subset sequence | Own sequence |
|---|---:|---:|---:|
| Subset | 0 | 32 | 32 |
| Integer ≤ | 0 | 32 | 32 |
| Bit inclusion | 0 | 32 | 32 |
| Equality | 0 | 0 | 32 |

Equality instead uses two direct premise rewrites. All four families share the same outer task pattern. In total there were 224 witness-panel equation certificates and 128 plain-panel certificates, including the repeated sources and the 64 rejected witness transfers. They are not 352 distinct theorems.

## What information is necessary?

The primary deletion test on each of five positive witness fixtures found that replacing the used associativity law with an identity or removing the relevant closure blocked the fixed script. Removing a decoy law or decoy closure did not. This says which assumptions that derivation uses.

The follow-up tested all 64 subsets of six evidence items for integer ≤ with fixed premises. CP86's supports function was copied unchanged from CP86/bridge.py in the local integrated archive fa301d8. It found two minimal successful sets among the available representations and scripts.

1. Nonnegative increment definition, addition associativity and closure of nonnegative integers under addition.
2. Minimum definition and minimum associativity.

The sixth item was inert. None of the five active items occurs in both sets. There are six minimal ways to block both demonstrated paths by deleting one item from each set. The minimum route remained valid with all increment evidence absent. This finite observation is relative to two scripts, trusted logic and the listed items. New routes could change the result.

## Reproduce

Python 3.12, standard library only. Run python3 transfer_trial.py, python3 transfer_checks.py and python3 routes.py in order. The first and last compare regenerated files byte-for-byte with transfer.jsonl and routes.json. The checks replay the proofs, verify the three countermodels and try bad evidence, witness order and layout changes. Previous checkpoints and tests are retained. See COMPARISON.md for prior suites and costs.

The next meaningful challenge is automatic selection between structurally different proof families when definitions are offered together, including renamed and rearranged encodings. This checkpoint supplies each representation and the candidate families externally.
