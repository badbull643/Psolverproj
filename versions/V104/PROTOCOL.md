# V104 · protocol (DRAFT, not frozen)

**Charter goals:** G1 (one general core and one problem format) and G2 (Qwen + solver against Qwen alone).
**Status:** draft for Daniel's review. Nothing here is frozen until Daniel approves it and the commit hash is recorded in §9.

## 1 · The question

Can one domain-free solver, given only Qwen's encoding of a plain-language problem, raise the number of problems Qwen answers correctly? The problems are olympiad-style maths and combinatorial search, which neither Qwen nor the solver has seen. Nobody may help during the run.

## 2 · Fixed setting

| Item | Value |
|---|---|
| Reasoner | `qwen2.5:7b` through Ollama, model ID `845dbda0ea48`, on Daniel's machine |
| Machine | Intel i9-9900K, 32 GB RAM, GTX 1080 (8 GB) |
| Where it runs | Daniel's Windows machine, started by Daniel with one command. Ollama is local, and Claude's workspace cannot reach it, so Claude cannot run or steer the test. |
| Budget | **10 minutes wall clock per problem per arm** (agreed by Daniel) |
| Qwen sampling | fixed temperature, seeds and context length, recorded in `config.json` at the freeze |

## 3 · The single problem format

Qwen encodes every problem as a short Python file with a fixed skeleton. It is the same skeleton for every domain:

```python
PARAMS = {"n": 26}            # every constant in the statement, named
KIND = "count"                # count | max | min | value | exists | all
OBJECTS = subsets(range(1, n + 1))   # built from the typed constructors below
def ok(x, n): ...             # the constraint, as written in the statement
def score(x, n): ...          # only for max / min
```

- **Typed constructors** (a small fixed library): `integers`, `tuples`, `subsets`, `sequences`, `permutations`, `functions`, `colourings`, `graphs`, `grids`, `points`.
- **Why typed objects:** the type tells the solver which general operations apply (symmetries of the ground set, neighbouring objects, restricting the size) without anyone writing features for a problem.
- **Why literal constants:** every number in `PARAMS` can be varied, so small cases come for free.
- **Self-repair:** a spec that fails to run is sent back to Qwen with the error message, up to a fixed number of tries. This is part of the frozen loop, so it does not count as intervention.

## 4 · The solver core (built on the development suite only)

One loop for every problem:

1. **Small cases.** Evaluate the spec at shrunk parameters, varying one parameter or two together. Invalid combinations are skipped, not counted as time-outs. These are the two design faults found in the BMO1 run.
2. **Describe.** Fit the results with the library of descriptions:
   - closed forms and binomial forms;
   - recurrences and quasi-polynomials;
   - predicates (for which sizes something holds);
   - patterns in the optimal objects.
3. **When nothing fits, certify why and build.** The data that no description separates become a **failure witness**: for example, the sizes where a property holds against the sizes where it fails. The witness implies an **obligation**: a description must separate them. The core then constructs candidate descriptions from the operation grammar, aimed at that obligation:
   - combine, restrict, compose, reverse, group, count, compare.

   It accepts a candidate only if the candidate also holds on small cases it was not built from. **This is the step the BMO1 run lacked.**
4. **Full size.** For optimisation:
   - find the symmetries of small instances automatically and search within symmetric families;
   - extend patterns from small optima;
   - run local search on the typed objects;
   - feed the best of these into a strong general search.
5. **Library.** Named descriptions and constructions persist from problem to problem within a run, in a fixed problem order. The library is emptied between arms.
6. **Evidence for Qwen.** A plain-text summary:
   - the small-case table;
   - the description found, and what certifies it;
   - the conjectured answer and how strong the evidence is;
   - constructions found;
   - what failed.

Carried over from earlier versions:
- the witness → obligation idea and certified elimination (V76, V98–V99);
- payoff-based time sharing (V94);
- naming by a defining relation (V103);
- varying constants and naming sequences, with the BMO1 faults fixed (olympiad engine).

## 5 · Arms and tracks

| Track / arm | What it is | Runs where | Counts towards |
|---|---|---|---|
| **A · Qwen alone** | Qwen answers directly: several samples, then a majority vote, within the budget | Daniel's machine | G2 baseline |
| **B · Qwen + solver** | Qwen writes the spec, the solver runs, Qwen answers using the evidence | Daniel's machine | **G2, the main autonomy test** |
| **S · Solver only** | A literal encoding by Claude or Daniel under charter §2b, frozen before the run; the solver's own output is the answer | anywhere, including Claude's cloud workspace | **G1**, reported separately |

- **The primary G2 measure** is B against A: correct answers, compared problem by problem.
- **Track S** also separates encoding errors from solving errors. Where S has a problem right and B has it wrong, the encoding was the weak point.
- **Track S can run on any day.** Daniel's machine is not needed.

## 6 · Problem sets

- **Development suite:** about 30 problems, used only for building and debugging, and never for claims (open choice B):
  - about 20 olympiad problems with a final answer, from contests before 2024;
  - about 10 combinatorial problems with known optima, stated in plain language.
- **Held-out set:** about 20–30 problems chosen by Daniel, ideally from contests after September 2024 (Qwen 2.5's release), each with a final answer or a checkable objective.
  - Daniel gives them **only after the freeze**, as plain-text files in `versions/V104/heldout/`.
  - Claude does not read them before the run, and never attempts them.

## 6b · Problems are run one at a time

Agreed by Daniel: no batches, so improvements stay quick.

- **Development problems:** run individually whenever useful. The engine may change freely between runs.
- **Held-out problems (rolling):**
  - each held-out problem is run **once**, by the engine revision frozen at that moment;
  - after its run it is **exposed**: it joins the development material and is never counted as held-out again;
  - between two held-out problems the engine may be improved, but each improvement is frozen as a new revision (tag `V104.1`, `V104.2`, …) **before** the next held-out problem is read;
  - the results table records, for every held-out problem, the revision that ran it.
- **Supplying held-out problems:** Daniel supplies them one at a time, or in a folder that only the harness opens one problem at a time. For track S, Claude reads a held-out problem only after the current revision is frozen, encodes it literally (charter §2b), commits the encoding, and then runs it once.

## 7 · Scoring

- **Final answers:** exact match after normalising forms, against the official answer.
- **Track S:** the solver's own final answer, scored the same way. Each encoding's hash is recorded before its run.
- **Optimisation:** the answer must be valid according to an independent checker, and its value is reported against the best known value.
  - The checkers are written after the run; they check answers and do not produce them.
- **Report:**
  - per-problem results for every arm;
  - B against A, paired;
  - cost (time, tokens, solver work);
  - where each idea came from;
  - the full NOT IMPLEMENTED list.

## 8 · Rules (from the charter)

- **No intervention during the run.** A crash voids the run. The fix goes into a new frozen version, and the run starts again from the beginning.
- **Claude does not see the held-out problems before the freeze,** and never solves them.
- **Everything is committed unchanged:** prompts, specs written by Qwen, solver logs and answers.

## 9 · Freeze record

- **Frozen on 14 December 2026, at Daniel's request,** as the baseline for V105. The code is that of commit `998305b4a646`, copied to `engines/psolve_V104/` with `SHA256SUMS.txt`, and tagged `V104`.
- **Frozen without the three correctness fixes found in the development audit.** These were the false hypergeometric certificate, extrapolating patterns that are zero only because the condition is impossible at small sizes, and the minimum number of held-out checks. They are left for V105, so that the baseline is exactly the code that produced the development results.
- **No held-out problem has been run or read.** No development baseline has been run on the Qwen track either; plumbing test 1 found three harness bugs, which are fixed.

## Open choices for Daniel

- **A · Budget:** agreed: 10 minutes per problem per arm, problems run individually (§6b).
- **B · Development suite:** agreed: Claude chooses it; Daniel may swap any problem.
- **C · Python:** confirmed: Python 3.10 or later is installed on Daniel's Windows machine.
