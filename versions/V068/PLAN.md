# V68 · Frozen question after the addendum

- Strand A and B, with algebraic transfer.
- Can a failed composition supply a new intermediate test and a useful constraint on naming, using only the multiplication table?
- Narrow the claim if pair scoring still damages the intended partition, if the correct partition depends on an external convention, or if ordinary methods win on cost.
- Stop after one frozen grid. Count every unsuccessful composition and do not retune. No timed-out or negative control is a proof beyond the grammar. The V65 engine remains closed.

## Before the run

The addendum replay and complete A5 ranking in check_a5.py are exposed. They motivate the experiment. Preserve that ranking and test whether candidates that separate a pair connected by a constructed symmetry can safely be eliminated. The protected partition must be constructed before reading any candidate word, anchor, group name or reference labels. For A5 only, keep E2's old four-cell baseline and maximize pair gain among passing tests in E2 enumeration order. The anchor indexes a class one wants to describe. Moving the argument within that class must not change the answer even with the anchor fixed. This semantic preference is supplied. Compare first improvement, maximum pair gain, and direct use of the constructed partition. Report a counterexample to universal identification of the intended concept.

## Finite model

Input is one anonymous finite binary operation T. A context starts with one hole. Freeze either slot at any element, then compose up to two such maps. Empty context included. A legal change of the argument is a bijection preserving T. The solver must construct the finest partition invariant under all legal contexts in the grammar. Neither conjugation, a group law promise, inverse elements, fixed labels, a class count nor a target word is given to generic arms. Collect distinct basic maps, discard nonpermutations, and keep all actual accepted composite maps as a reusable object. The single-hole convention, legal-map test, depth and orbit objective are human choices. A stage with depth one alone is an ablation. Compare also with unrestricted lengths on small tables by full closure of basic permutations.

All arms must return every different legal map at depth at most two. Each emitted map gets independent full bijection and table verification and an independent orbit calculation. Verify completeness by equality with an offline reference. Include failed work. Use exact arithmetic, report tested cells, map constructions, peak coefficient/index sizes, input generation and wall times including policy and independent output checking separately. Separate table probes from signature reads, equality checks and array writes. No equal-cost assumption for unlike counters. All methods see identical anonymous tables. Same output contract for specialist on labelled monoid subset, with the promise and identity search stated. No automatic specialist routing.

## Arms

1. Direct enumeration, form distinct composites then short-circuit at the first bad cell. Keep cached results. Also compare a lazy direct check without materializing failed maps, with accepted duplicates paid for.
2. Ordinary meet in the middle, form complete relabelled tables on the two sides and match. Exposed primitives include inverse of a permutation by reversing its arrow list, composition, equality, restrict, collect, group and repeat.
3. Witness-guided matching. Start from one block. Try to match forward and reversed states. When their tables disagree, take the first offending cell and use its values as a new key on that block. Keep splitting only blocks with both sides present. Certify equal blocks by checking each member against a representative. Cache observations. No hand-selected identity, diagonal, group-specific or distinguishing cell. Log separating cells and splits.
4. Conventional direct algebra from the monoid promise, with no hard-coded identity label. Compare directly even when it is much cheaper.

## Data and limits

Fixed seed 68023. Exposed A5 and S5 from E2, then symmetric groups of degrees 3 and 4, cyclic groups of sizes 5, 8 and 15, dihedral groups of orders 10, 14 and 24, the quaternion group of order 8, all transformations of a three-element set, all binary two-by-two matrices, and the full power set on five points with union. Also affine tables at prime orders 7,11,17 with coefficient pairs (2,3),(2,−1), and twelve independently shuffled isotopes of cyclic tables at each order 5,6,7. Two independent permutations of labels for each table. Order at most 120. All finite depth-two pairs included. Unbounded-length control only at order at most 7 (at most 5040 permutations). Record all differences, including which longer contexts work. These are author-designed tests, with explicitly related cases. No blind or statistical claims. No exact-cover trials. Graph trial, human and Qwen separate.
