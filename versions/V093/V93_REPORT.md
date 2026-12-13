# V93 · Time flows to what works; structure feeds the strongest operation

**13 December 2026 · follows the V92 diagnosis. Protocol frozen before the evaluation; later checks are marked exploratory.**

## What changed from V92 (`code/engine_v93.py`)

**Combinatorial problems, in three phases:**
1. **Structure phase (15% of the time):** the cheap generated operations collect a starting answer, symmetric and residue-class solutions, and certificates.
2. **Window bounds (up to 10% of the time):** a generalisation of V85's block cuts. Wherever elements carry 1- or 2-dimensional labels, every interval or k × k box W gives the valid cut |S ∩ W| ≤ f(W). Here f(W) is the exact maximum over the forbidden configurations lying inside W. Windows with the same pattern are solved once.
3. **One uninterrupted CP-SAT run** for all remaining time, with the best answer as a hint and all the cuts.

**Continuous problems:** the V91 B2 loop as the core, plus cut-and-splice recombination, opened only after 10 attempts without improvement, and one random stream per operation.

## Combinatorial results (25 s each)

| problem | V93 | CP-SAT alone | V92 | V93 proved bound | CP-SAT alone bound |
|---|---|---|---|---|---|
| square-free 12 | 83 | 84 | 83 | **96** | 144 |
| cap set F₃⁵ | **45** (optimum) | 45 | 40 | 243 | 243 |
| code 10,3 | 70 | 71 | 64 | 91 | 91 |
| tiles | 16 (proved) | 16 | 16 | 16 | 16 |
| 3-AP-free 120 | 30 | 30 | 30 | **46** | 120 |
| Sidon 100 | 12 | 12 | 12 | **50** | 100 |
| random graph, hypergraph | 43, 47 | 43, 47 | 43, 47 | 61, 120 | 61, 120 |
| timetable | 40 (proved) | 40 | 40 | 40 | 40 |
| rectangle-free 10, 13 | 34, 52 | 34, 52 | 34, 52 | 48, 90 | (not recorded) |
| x + y = 3z, 150 | 75 | 75 | 75 | 128 | (not recorded) |

- **Values:** V93 matches CP-SAT alone on 10 of 12 and is one short on two (square-free and code). It improves on V92 for cap sets (45 against 40, the known optimum) and codes (70 against 64). It still never beats CP-SAT alone on the value found.
- **Proofs:** the window cuts give **far tighter proven upper bounds:**
  - square-free 96 against 144;
  - 3-AP-free 46 against 120;
  - Sidon 50 against 100.

  This is where structure helps the solver: not by finding better answers, but by proving how good an answer can possibly be. That is the certificate side of the project (V77–V85), now automatic.
- **Source of the bounds:** the CP-SAT-alone bounds are from its 25 s runs in V87. Problems without labels (random graph and hypergraph) or with high-dimensional labels (cap set, code) get no window cuts.

## Continuous results (Lennard-Jones 8–26, 5 s each; LJ 38, 30 s)

| | seeds 3000 | seeds 4000 |
|---|---|---|
| V91 B2 | **18** | **17** |
| V93 as frozen | 12 | — |
| V93, no doubling (exploratory) | 11 | 15 |
| **V93, no splicing** (exploratory) | 16 | 16 |

- **My first diagnosis was wrong.** I thought the V92 port of B2 erred by doubling the number of re-placed points after "same basin". Removing that changed nothing.
- **The splicing was the cause.** Without it, V93 reaches 16 on both seed sets, within one or two sizes of B2. With single runs per size, that remaining gap is within noise.
- **Gating wasn't enough:** opening the operation only after 10 failures did not contain the harm.
- **Lennard-Jones 38 was not found by any variant.** The best was 0.79 above the reference (no splicing, seeds 4000).

## What this says

1. **"Time flows to what works" fixed the combinatorial side.** Letting the strongest operation run uninterrupted, with structure fed to it as hints and cuts, raised V93 to CP-SAT's level, and its proofs are much stronger.
2. **An operation that sometimes helps can still hurt overall.** Recombination is a strong idea in the literature (Deaven–Ho cut-and-splice for clusters). Here, at 5 s per instance, it cost more than it gave. The engine should decide this from evidence: an operation whose average payoff is negative should lose its time share. The current rule (untried first, then gain per second) gives every operation repeated chances, which isn't enough.
3. **For continuous problems the strongest engine is still V91 B2,** or V93 without splicing, which is almost the same thing.

## Deviations, logged

- **The continuous checks after the frozen run are exploratory:** the no-doubling and no-splicing variants, and the seed-4000 runs. Each is one run per size.
- **The engine is single-threaded except CP-SAT (2 workers);** the CP-SAT-alone comparison also used 2 workers.

## Files

- `code/engine_v93.py`: the engine, with switches for the exploratory variants.
- `code/run_v93.py`: the evaluation runner.
- Earlier modules are included.
- `results/`: the result rows, every answer and every configuration.
- `python replay.py` uses the standard library only, checking every answer and recomputing every energy.
