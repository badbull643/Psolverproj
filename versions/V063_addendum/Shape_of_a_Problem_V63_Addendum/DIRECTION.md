# Shape of a Problem · streamlined research direction

12 December 2026 · Updated after the V63 addendum. This complements the unchanged research strategy guide and does not replace it.

## Thesis

When a solver's available operations provably cannot settle a problem, can the certified reason for that failure specify the next operation to add, cheaply enough to beat plain search? The addendum supports the first half on small cases: witnesses choose the right move, and the engine can derive which moves a witness rules out. The second half (cheaply enough) is untested, because the witnesses used were expensive.

## Active strands

### A · Theory: languages, witnesses and escalation
- **Question.** For a class of operations, what exactly blocks it, and how does a blocking witness determine the next class?
- **Builds on.** V26–V35 obligations, V53, V57–V58, V62 directions theorem and signed covers, V63 ceiling, addendum E1–E6.
- **Next.** A framework note: moves, witness types, the derivation principle (a move cannot help against a witness it preserves). A literature audit: Weisfeiler–Leman and counting logics, Cai–Fürer–Immerman, individualisation–refinement, clones and polymorphisms, Nullstellensatz and related proof systems, automated theory exploration.
- **Success.** One proved result linking a witness to the cost of the next rung.
- **Narrow if.** The escalation is a known hierarchy with known costs. Then reposition as a costed, witness-driven application.

### B · Engine: witness-driven escalation
- **Question.** Do cheap, partial witnesses choose the right next move and save work once the witness is paid for?
- **Next.** A frozen trial with bounded symmetry search, within-structure symmetries and WL certificates as witnesses. Harder held-out cases, including Cai–Fürer–Immerman pairs and signed-consistent exact-cover instances. Baselines: naive ladder, individualisation–refinement (nauty or Traces where available), minimum-column search for exact cover. Full cost accounting including witness search time.
- **Success.** Correct move choice with lower total cost than the naive ladder on held cases.
- **Stop if.** Witness cost exceeds savings in two consecutive frozen trials.

### C · Transfer and evaluation
- **Olympiad transfer** due about V66–68: record which witnesses and moves real solutions use.
- **Second domain:** apply the move-derivation machinery to exact cover (V62) and algebra (A5-style).
- **Qwen** paused until there is a checkable interface and evidence of benefit.
- **Human pilot** held by the researcher.

## Demoted and parked

- **Demoted:** learned scheduling from generic search features (failed V61, V62); standalone probability ordering; free search over operation sequences; Qwen prompt interventions.
- **Parked:** the positive-upper-slack conjecture and circuit work, N155, N176, V47 questions, equal-two-visit separation, fixed-three-row relative slack, transport, N163E/N177, N181, N224, cone interfaces, approximation, general amplification, the V63 determinant argument.

## Roadmap (proposal)

- **V64:** audit and framework note; freeze the V65 design.
- **V65:** cheap-witness engine trial on held cases.
- **V66:** a cost theorem attempt; transfer to exact cover and algebra.
- **V67–68:** olympiad transfer; consolidated manuscript; Qwen gate review.
- **Longer term:** the engine proposes a new move when every existing one is ruled out.

## Choosing the next step

Before a checkpoint, write four lines: the strand, the question, the result that would disprove or narrow it, and the stop rule. The standing practices remain: freeze before held scoring, no labels or winning routes at inference, charge all work, keep raw evidence and preserve every negative result.
