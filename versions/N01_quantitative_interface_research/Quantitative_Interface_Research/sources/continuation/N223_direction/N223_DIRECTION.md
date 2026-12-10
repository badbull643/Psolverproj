# N223 — Direction checkpoint (no experiments)
**User direction:** "make a checkpoint noting curr direction here first". This records where the project stands,
the decisions taken in conversation, and the design of the next experiment, before it starts.

## Where we are (after N222)
- **The pipeline:**
  1. model the problem and compute exhaustive ground truth;
  2. search for certificates with a growing vocabulary;
  3. lift to all sizes with held-out validation;
  4. write a Lean proof, with faithfulness checks.
- **Vocabulary so far:**
  - invariants mod m and Smith-form lattice invariants (N213, N220);
  - periodic colourings (N213, N219);
  - generic polynomial potentials and m-step potentials (N215, N216);
  - witness blocks with composition (N219);
  - loop certificates (N221);
  - residue traps (N222).
- **Rule-selected Shortlist problems:** 3/3 fully Lean-proved: ISL 2023 C1 (N219), ISL 2022 C4 (N220/N221),
  ISL 2022 C6 (N222).
- **Recurring pattern:**
  - the machine supplies the impossibility direction (invariants, colourings, traps);
  - the possibility direction keeps needing recursive constructions (doubling, Euclid-like pouring);
  - the proof architecture for all n has been mine every time.
- **Outlook given to the user:**
  - real but narrow progress;
  - a selection bias toward easier problems;
  - process problems are only part of the IMO;
  - the weak-model question is untested since N207.

## The two feedback loops (user's idea, discussed and agreed)
**Loop A — feed results back into the engine.**
- A proposer suggests models, conjectures and certificates. The engine's checkers return exact counterexamples,
  and the proposer revises.
- **Decision: test this first, with Qwen as the proposer (N224).**

**Loop B — failures grow the vocabulary.**
- Structured failure reports lead to new generic items. Every item faces a regression suite over all past
  problems and is tracked in a transfer ledger. An item counts as learned only if it solves a later problem it
  was not designed for; items that never transfer are pruned.
- **Decision: later.**
- **Guardrail already identified:** items so far were designed by me after seeing the problem (the N222 trap
  especially), so they must prove themselves by transfer.
- **Transfer so far:**

  | item | transferred? |
  |---|---|
  | colourings, Smith-style invariants | yes |
  | loop certificate, residue trap | untested |

## The N224 Qwen test (decisions from the user)
**Infrastructure** (checked 2026-12-10):
- Ollama 0.40.21 with qwen2.5:7b, digest 845dbda0…697e, the same model as N207;
- about 1 s per generation (N207 median).

**Scope approved:**
- **Model slot:** Qwen writes `start` and `moves` in a fixed state encoding. The check compares successor sets
  with the reference implementation, and the counterexample is a specific state with its missing or extra
  successors.
- **Conjecture slot:** Qwen proposes an answer formula from a computed data table. The check runs on held-out
  sizes and returns a counterexample.
- **Certificate slot:** Qwen proposes the parameters of a vocabulary item. The engine verifier returns the
  breaking move or the instance that is not separated.
- **No Lean slot:** Lean errors are poor feedback for a 7B model.

**Loop design:**
- up to K = 5 rounds with feedback;
- a **no-feedback baseline** with the same number of calls (pass@5 from independent samples), so the loop's
  effect is separated from extra attempts.

**Contamination** (the user asked me to deal with it). Qwen 2.5's training data may include ISL 2022/2023.
Handling:
1. Statements are paraphrased.
2. **Uncontaminated control problems:** new variants that I write myself, with computed ground truth and
   reference certificates, for each of the three problem types.
3. **A contamination probe:** Qwen states an answer from the statement alone, with no data. Correct answers on
   the ISL problems that do not also appear on the controls indicate memorisation, and that is reported.

**Discipline as always:**
- plan, prompts, seeds and settings locked and hashed before any inference;
- checkers self-tested against the reference solutions and against wrong ones before locking;
- Qwen-written code run isolated: `python -I`, a timeout, a scratch folder, and a static guard against
  file, network and process imports;
- all failures kept.
