# Constructive feedback v2 — pre-inference checkpoint

## Motivation

The exact original uploaded pilot log contains 60 generations: 30 independent and 30 feedback, all rejected. Replaying every answer with the archived original checker reproduced every verdict and message. The recorded model digest is frozen in this runner. It is therefore important to address both representation misunderstandings and inadequate feedback, rather than increase mathematical vocabulary again.

## Constructive obstruction constraints

Let a submitted rule have masks (a,b,d). For a missing transition x -> y, some rule must satisfy (x & a)=b and d=x XOR y. For an extraneous transition every rule with that d must violate the guard at x. These constraints are necessary, not by themselves sufficient; the entire rule set is rechecked on each submission.

For a proposed residue modulus m, first verify m belongs to the additive semigroup S. The shortest path from residue 0 to r in the graph of residues modulo m with positive edge weights the move sizes is the least element D[r] of S in that class (infinity if none). If m belongs to S, every D[r]+km, k>=0, also belongs to S. Conversely, every S member of residue r is at least D[r]. Thus exact threshold comparison proves the unrestricted formula. A missing reachable witness t requires a finite threshold <=t of the same residue. A false reachable witness t requires a threshold >t or null. Such constraints are conditional on the chosen modulus.

For linear modular conservation, write I=a*x+b*y modulo q. Every move v imposes v[0]*a+v[1]*b=0 modulo q; the endpoint displacement imposes a nonzero value. The feedback communicates these equations instead of only naming a bad move. For Boolean polynomials, evaluation differences identify exactly which monomial masks must have an even (conservation) or odd (endpoint separation) number of selected terms. This directly instantiates O1's linear constraint mechanism.

## Offline verification

The solver baseline solved all 12 structured tasks. Tests compared 72 model-state successor sets against separately written bit-list semantics, 128 Dijkstra residue tables against independent DP, checked 128 alternative-modulus acceptance decisions, rejected 1,045 corrupted residue entries, checked 17,936 residue predictions and independently checked 144 Boolean transitions. All 12 reference solutions accepted and 12 wrong plus 48 malformed answers rejected. Prompt isolation checked for all 12 tasks. Artificial temporary logs tested 120-row replay, partial replay, incomplete summary rejection and tamper rejection. Tests are not model results. Some reference synthesis and verification use common problem definitions; independently written concrete checks reduce but do not eliminate implementation risk.

## Analysis status

The prior pilot is negative and remains preserved. The new model experiment has not been executed. No claim of reasoning amplification, total cost advantage, autonomous formalisation or literature novelty is made. Synthetic tasks are near-transfer to the earlier pilot; the symbolic baseline solves every task by design. If constructive feedback improves success, it establishes a limited benefit of actionable constraints in structured proposal repair, not evidence the language model discovered those mathematical principles independently. The primary contrast D versus F controls prompt scaffolding and feedback-history policy. The richer feedback can cost more tokens; observed costs must accompany success counts.
