# V184 → V185 research direction
## What is learned
The engine now accepts recursive typed ASTs and persistent definitions
with no explicit feature pool, interface dimension, depth, expression
complexity, catalogue size or definition size/arity ceiling in this new
path. Finite work/time, host limits, trusted int/bool/pair and 16 existing
primitive semantics remain; this is not arbitrary native execution or
automatic invention of primitive semantics. Syntax harvesting generically
lowers every supported public literal subterm in A/B/C, not a preselected
separator/technique or injected answer, but these subterms are given
information (not discoveries). Ordering/loss, fixed seeds, dedup and
promotion policies remain supplied.

Disentangle the factorial result:
- Removing ceilings alone does not improve solve rate (22 vs 23).
- Syntax harvesting + freedom: 38 of 40, gains 15 vs V183, no losses.
- Catalogue reuse is genuine (15 named successes across the two transfer
  arms) but net negative. Retaining verified compositions is not enough.
- Finite certificates can fail outside their original grid, as seen in
  7 of 38 best-arm cuts; additional counterexample testing is necessary.

## Next prospective experiment
Keep V184 obligation without catalogue as baseline. Do not impose more
structural restrictions or invent mathematical technique families. Treat
each primitive and learned composition as an eligible production; learn
relative measured return on search investment from earlier tasks and
within-task verified loss improvements. Avoid fixed top-k retrieval,
hard maximum arity, depth or number of definitions. Explore each permitted
production in a budget-accounted manner; learned priority is not a
permanent rejection. Compare frozen uniform vs learned production utility,
and identical empty-catalogue vs transferred-catalogue controls.
Charge validation, calls, per-primitive execution, selection, failed probes,
feedback update and training explicitly. Check whether gains persist as
catalogue grows, on new independently sourced cases if possible. Record
paired gains and losses, named calls that actually appear in certificates,
time/CPU/memory, common-case paid counts, and full held-out robustness.
Do not change source after precommit; train only earlier tasks, freeze
catalogue/policy before held-out evaluation. Maintain no-information
leakage for future benchmark selection. Consider counterexample-guided
refinement over multiple finite samples (not proof outside them unless a
separate symbolic proof succeeds). Add expressive primitives only as
explicitly trusted semantics or derived verified compositions, not
handcoded special routes for failed cases. Test broader inherited suite
before promoting to default.

## Reproduce
From the v184_development directory, with Python stdlib only:
1. Verify engine_frozen.sha256 and inputs_frozen.sha256.
2. Fresh copy without training/results and knowledge.json:
   PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python audit/train.py
   Training replay: PYTHONPATH=.:audit python -c 'from replay import train_replay; train_replay()'
   Verify knowledge_frozen.sha256; wall cutoffs may affect reproduced outputs.
3. Remove primary results only in fresh reproduction copy, then:
   PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python audit/run.py
   PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python audit/replay.py
   PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python audit/posthoc_grid.py
   python audit/summarize.py
4. PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m unittest discover -s tests
Archive: concatenate raw_archive/part-* in lexical order into
v184_complete.tar.xz, verify SHA256 against archive_index.json and extract
in a new directory, then cd v184_development and sha256sum -c MANIFEST.sha256.
All raw evidence and scripts included. No source changed between freeze
and result; post-hoc grid/report scripts are explicitly post-freeze.
