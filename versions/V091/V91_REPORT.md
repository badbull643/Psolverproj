# V91 · All operations always available, chosen by failure witnesses: the first non-combinatorial test

**13 December 2026 · direction from the collaborator:**
- every operation is always available to the engine;
- the choice among operations is tied back to the earlier failure-exploration work (V26, V76, V77);
- tests stay short.

## Set-up (`code/continuous_v91.py`; protocol frozen before the main run)

**Problems:** two continuous energy-minimisation problems, run by the same engine with the same settings.
- The **Thomson problem:** N points on a sphere, minimising Σ 1/r; N = 10, 12, …, 40.
- **Lennard-Jones clusters:** N atoms in free space; N = 8–26.

References are published best-known values: the Wikipedia table for Thomson, and the Cambridge Cluster Database for Lennard-Jones. The engine sees only an energy with its gradient, a domain map and N points. It is not told which problem it has.

**The universal menu, every operation always available:**

| Operation | Elementary family | What it does |
|---|---|---|
| repeat.relax | repeat | random start, local relaxation |
| group.symmetric | group + restrict | optimise only configurations with a k-fold rotation that the engine detected itself, then release |
| transform.break_unstable | transform / reverse | move along the most unstable direction of a saddle, then relax |
| separate.local_repair | separate + repeat | re-place the most strained points, then relax |
| combine.grow | combine | add points to the engine's own best answer for a smaller N |

**Failure witnesses after every attempt:** saddle, same basin, stuck in a worse minimum, or improved. Arm B maps these to the next operation (saddle → break; same basin or stuck → local repair). Otherwise it picks by gain per second.

**Arms, 5 s per instance:**
- **A:** random restarts with relaxation, the standard baseline;
- **B:** the failure-directed engine;
- **C:** the same engine choosing operations at random.

**Calibration before the main run**, logged: a smoke test on Thomson 12 and Lennard-Jones 13 showed the saddle test firing falsely at a true optimum. The relaxation tolerance and saddle threshold were tightened before the frozen run.

## Results (every saved configuration's energy is recomputed by `replay.py`)

| | A restarts | B failure-directed | C random choice |
|---|---|---|---|
| Thomson, 16 sizes | 16 | 16 | 16 |
| Lennard-Jones, 19 sizes | 10 | 14 | 14 |

- **Thomson is too easy at these sizes:** even plain restarts solve every one, so it cannot separate the methods.
- **Lennard-Jones:** the universal menu beats plain restarts (14 against 10), but failure direction as frozen did no better than random choice.

### What the witnesses did (arm B logs)

| After this witness | the chosen operation | improved |
|---|---|---|
| saddle | break_unstable | **11 of 22 (50%)** |
| stuck in a worse minimum | local repair | 17 of 433 (4%) |
| same basin | local repair | **0 of 664** |

In arm C, after a saddle, no operation chosen at random improved more than about 1 in 5. The saddle comparison is between arms, so it is indicative, not controlled.

**So a specific witness names the right operation.** A saddle says exactly which direction to move, and breaking along it worked half the time. Vague witnesses don't. "Same basin" kept requesting a repair that had already failed, the frozen rule never escalated, and B lost Lennard-Jones 10 and 18 inside that loop. This is V77's cost rule in a new form: a witness shows that a move exists, not that it pays.

### Exploratory variant (written after seeing the results)

**B2 changes one thing:** when a witness's mapped operation has just failed (same basin), or has failed three times in a row (stuck), the choice goes back to gain per second.

| Lennard-Jones, 19 sizes | A | C | B | B2 |
|---|---|---|---|---|
| original seeds | 10 | 14 | 14 | **19** (exploratory) |
| **fresh seeds** (confirmation, frozen before running) | 9 | 11 | — | **14** |

The confirmation holds but is smaller: 19 of 19 was partly luck. On fresh seeds the escalating witness rule is the best arm, at 14 against 11 (random choice) and 9 (restarts). Each arm is a single run per instance, so this is modest evidence.

### Which operations found the final best (arms B and C)

- **Local repair and grow found the most final bests,** with symmetry and breaking contributing a few each. Restarts appear often only because they finish easy instances on the first attempt.
- **Grow was the most productive operation in the random arm (14 final bests).** It reuses the engine's own smaller solutions, a combine/reuse move that the combinatorial engine never had.

## What this says

1. **"All operations always available" works across two different continuous problems,** with no per-problem setup, and beat plain restarts on the harder one.
2. **Failure exploration helps when the witness is specific,** as with the saddle and its unstable direction, and when the rule escalates after a mapped operation fails. A fixed witness-to-operation table without escalation can be worse than random choice.
3. **Symmetry was useful but minor here.** Lennard-Jones optima are often low-symmetry, and the gains came from repair, grow and breaking. This matches V87: the operations that matter depend on the problem.
4. **Not yet tested:** harder sizes (Thomson only gets hard well beyond 40; Lennard-Jones 38 is a known hard case), law discovery, and number theory.

## Files

- `code/continuous_v91.py`: all arms. Arms A, B and C are as frozen; B2 and the fresh-seed option were added later and are marked in the code.
- `results/`: one row per instance and every final configuration.
- `python replay.py` uses the standard library only and recomputes every energy.
