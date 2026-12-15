# Psolver research handoff — after V178

Start here when continuing the project in a new session. This is a documentation-only handoff; the measured V178 source, protocol, results and raw archive are unchanged.

## Research objective and design constraints

Build a general mathematical problem-solving engine whose primary achievement is discovering solutions autonomously from formally specified problems, not a collection of manually supplied problem-specific solvers. Natural-language interpretation is deferred; accept precise formal contracts for now. Typed representations and applicability checks are legitimate; classification or routing by named mathematical discipline is not the intended architecture. A subproblem may have a structurally very different representation from its parent.

Elementary operations and search grammar are distinct: the elementary operations supply the semantics, while the search grammar controls what compositions can be explored. Verified discoveries should be abstracted, named and activated as new searchable constructions, with checked primitive expansions. Preserve the distinction between supplied interpreter/search machinery and autonomously discovered algorithm bodies. Test algorithm-design contracts as well as mathematical statements, without giving the engine target code or problem-specific algorithms.

The subproblem/cut goal is to discover intermediate interfaces and obligations. For example, given the goal A or B => C, find L and verify both A => L and L or B => C; A => L alone does not entail the second obligation. The eventual goal is automatic construction of the partition, intermediate statement and representation/transport, not merely solving a supplied cut interface.

## Where the project stands

* V177 baseline: branch `psolver-v177-statement-autonomy`, commit `1330facd9405c2eb6580b75cffdb8a68cd4b5a81`. Formal suite 67/80 exact (65 certified). Automated statement interpretation was investigated; it is not the priority now.
* V178 immutable research commit: `0b9ae89b0cf78312f55e1c366763fe494bc3341a` on branch `psolver-v178-grammar-growth-cuts`, directory `v178_development`. Read [STATUS.md](STATUS.md), [V178_PROTOCOL.md](V178_PROTOCOL.md), [summary.json](summary.json) and [regression_summary.json](regression_summary.json).
* Source: `psolve/growth.py`, `psolve/run.py` and the inherited package. A persistent typed catalogue holds both expression definitions and symbolic proof procedures. Saved names can be actual search productions. Expression/proof search mechanisms still differ; legacy .py and .txt routes remain unchanged and do not consume the new catalogue.
* Controlled 20-task sequential curriculum, 4 arms: fixed 8/20; naming only 8/20; grammar growth without cuts 14/20; grammar growth and cuts 15/20. Full gains seven versus fixed, loses none; 14 learned constructions. All arms start empty, have identical task order and budgets; the cut-availability arm is an explicit ablation. All 80 records replayed; 33 unit tests pass.
* V178 exact regression score 66/80 (64 certified), versus 67/80 in V177; the single watchdog timeout recovered certified answer 43 in isolated 6-second and 15-second reruns of both versions. Keep primary score unchanged.
* Expression contracts are exhaustive on the finite supplied grids, not proofs for arbitrary real or integer inputs. Proof procedures use the inherited exact symbolic kernel. The experiment is a designed reuse curriculum, not a representative random benchmark.
* Two unresolved satisfiable cases, 10 and 20, have separately verified manual diagnostic witnesses, not given to the engine. Both remain unresolved at 300k trials. This is a search bottleneck: global macro activation can greatly increase branching (e.g. easy addition 9 vs 514 trials). Full expression trials decrease but total CPU time does not. Do not report universal correctness or an overall runtime speedup.
* For cuts, V178 constructed and verified L = min(x,y)>0 on a finite grid, eliminated a variable, named the intermediate and reused it. The supplied A/B/C/interface means automatic decomposition of arbitrary goals is still unimplemented.

## Complete archived data

[Archive index](archive_index.json) describes seven byte chunks in `raw_archive/`. In a checkout of this branch, enter `v178_development` and run:

```sh
cat raw_archive/part-* > v178_complete.tar.xz
sha256sum v178_complete.tar.xz
tar -xJf v178_complete.tar.xz
cd v178
sha256sum -c MANIFEST.sha256
```

Expected SHA-256: `8baee3297efa5f121a80ce1011b897d457747a81dba08675cfb59b372b4fcf40`. 517,964 compressed bytes; 1,491 manifest entries. All seven remote blob IDs were checked against the originally published parts, and the archive was reconstructed and every manifest file checked. Extracted contents include full primary cases/results/catalogue transitions/certificates, regression, diagnostics, pilot, engine, tests, audit scripts and logs. No previous version was overwritten. The handoff itself is outside the frozen archive.

Use the archive as the reproducibility source, with the directly accessible source and report for inspection. When starting new experiments, copy out V178 as the baseline and create a new V179 directory/branch. Do not rerun over the published frozen records.

## Proposed next step (V179; not yet implemented)

1. Generic backward/goal-directed search: select candidate constructions by typed input/output compatibility and contract obligations; develop intermediate-goal synthesis instead of a sort-specific rule.
2. Selective, budget-aware activation and ordering of discovered operations; avoid blind macro expansion, retain checked progress, record actual candidate counts and replay primitive costs. Include fixed/naming-only and global-activation controls under equal budgets.
3. Re-run V178 cases 10/20 separately as diagnostic regressions. Freeze V179 engine and protocol before a fresh structurally diverse evaluation cohort; score those separately.
4. Investigate automatic cut/interface discovery, allowing transformations between structural representations with checked correspondence. Do not assume a discipline taxonomy. Add stronger property proofs or counterexample refinement, distinguishing exact finite evidence from universal claims.
5. Incrementally integrate the growing catalogue with remaining inherited engine routes and maintain formal regression tests.

A good next experiment should demonstrate genuinely new searched compositions, not performance from embedding an externally supplied sorting, graph or optimization algorithm. Measure where search fails (expressibility, search budget, verifier, or actual unsatisfiability) and report limitations.
