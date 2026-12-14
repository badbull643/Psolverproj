# V114 · witnesses the engine reasons over (not frozen)

**14 December 2026 · Claude.** Daniel's diagnosis: the engine should reason on its witnesses; that was the point of
them. The witness-to-construction link was the weakest part of the engine. Too often it observed the right witness,
and Claude made the leap to the construction.

## What changed
- **Typed witnesses** (`psolve/witnesses.py`). Each has a kind, its data and its origin, and is emitted where it is
  observed:
  - product structure: exact counts or small cases that factor into small primes;
  - cost blow-up: an exact counter timing out;
  - no description: the failure certificate;
  - insufficient information;
  - symmetry: detected on a small instance of the same family when the stated one is large;
  - near split: the interaction graph;
  - rival disagreement;
  - obligation unmet.

  A witness with new data (for example more exact counts) replaces the old one and reopens its obligations.
- **Obligations.** Each obligation requires one or more witness kinds; combining witnesses is how the engine reasons
  across them. For example, *product structure + cost blow-up* asks for a cheaper exact counter. Each obligation
  states what must be constructed and the exact test. The table of obligations is declared core.
- **Constructions** (`psolve/construct.py`) are compositions of verbs, each with an exact test:
  - group positions by a key, then fit exponents over the classes (the multiplicative law);
  - describe each exponent sequence;
  - decide a separator class first (adopted only if measured cheaper with identical counts);
  - residual classes;
  - inverse description;
  - conjecture from named sequences;
  - refine a summary on its conflicting fibres;
  - orbit languages;
  - compute the most even splitting case.
- **Learned links, not written rules.** Every attempt is recorded in the library as (witness kinds → obligation →
  construction, successes, failures), and constructions are tried in order of that record. Constructions that succeed
  under different witness kinds are anti-unified into general links, which offer them across kinds.
- **A scheduler task works the open obligations.** It reopens when new witnesses arrive; obligations raised by the
  discovery stage are worked at the end.
- **Symmetry is witness-driven.** The detector only emits a witness, and orbit search runs as the construction that
  meets the obligation.

## K1 at its real budget (600 s), through the chain
- The exact counts (sizes 1–6) give a *product structure* witness, which opens the obligation "explain the product
  structure".
- The construction "group positions by a key, then fit" tries its keys:
  - local type: no fit under the evidence standard;
  - coordinate parities and border: a unique fit with two spare informative sizes.
- Result: **3^4 · 5^16 · 7^16, which is right**, as a pattern (not a proof).
- The *cost blow-up* witness combined with *product structure* opened "get more sizes cheaply". Both counter variants
  were measured and rejected: residual classes were slower, and separator-first did not finish its baseline in the
  measurement window.
- **Disclosure:** Claude added the key "coordinate parities and border" knowing K1's answer. The junction cells are
  exactly a parity class, and corners and edges are the border. This success is therefore development, not evidence
  of discovery. An honest test needs fresh problems.

## What was tried and did not work for K1
Deciding a separator first, even exactly the junction cells, does not make the count factorise. It is faster (size 6
in 8–10 s against 38 s) but still exponential: size 7 takes over 480 s. K1's product comes from independent local
choices at the junctions, which conditioning does not expose. Merging subproblems that are the same up to renaming
(an isomorphism-invariant cache) is the likely route, and it is not built.

## Test (20 problems at 60 s)
- **19/20.** K1 is missed at 60 s, where it reaches only size 5. It is right at 600 s (above).
- **Fixed during the test:** symmetry detection on O02's 2026×2026 board exhausted memory. Detection now runs on a
  small instance of the same family.
- **Witnesses emitted across the 20 runs:**

| Witness | Count |
|---|---|
| obligation unmet | 10 |
| insufficient information | 9 |
| no description | 4 |
| symmetry | 2 |
| product structure | 1 |
| cost blow-up | 1 |
| near split | 1 |

  Obligations were worked on 10 problems.
- **Learned record after the run:**
  - orbit languages: 1 success in 2;
  - refining summaries: 0 in 9;
  - the description constructions: 0 in 4 each.

  Later runs will order these accordingly.

## Limits
- **The obligation table and the construction list are declared, not discovered.** What is learned is which
  construction meets which obligation.
- **Keys for grouping positions are hand-written** (local type, parities with border, interaction degree, parities).
  One of them, parities with border, was written with K1 in view.
