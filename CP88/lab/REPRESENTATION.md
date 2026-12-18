# PSolver | Selecting a representation

This standalone follow-up builds on the CP85 B experiment in README.md. It leaves the integrated engine unchanged. Run with Python 3.12 and the standard library.

    python3 verify.py
    python3 trial.py
    python3 menu.py

The first command checks the earlier studies. The other two regenerate conversion.jsonl and choices.jsonl in memory and compare every record with the saved output. Each certificate is checked against the original input. The checker reconstructs the equations with plain lists and uses lab.audit for the equality steps, independently of B search. The checker and solver share validation and trust the supplied definitions, axioms and single-domain closure. This is a research harness for well-formed inputs.

## From relation to witness

The original input contains D(a,b), D(b,c) and requested D(a,c), the definition D(u,v) iff there exists w with v=u·w, and associativity. There is no transitivity rule. Direct premise lookup fails. The Python controller follows definition names, assigns a different local constant to each opened premise and puts a hole in the goal. It tries subsets of premises, starting with none, preferring symbol overlap within a size. The search selects the side without a hole and tries reversible equality rewrites in context. It checks for a match after every expansion. The original proof uses eight popped states across attempts, four in the successful attempt.

    c = b·@1 = (a·@0)·@1 = a·(@0·@1)

The goal witness @0·@1 stays inside the derivation. Only the existential conclusion is licensed outside. No cancellation or nonzero premise is used. The controller supports binary facts over named elements, alias chains and single existential equations with a witness-free side. It can use a different definition for each relation name but picks one rendering per name throughout an attempt. It cannot invent definitions, reason with arbitrary quantifiers or prove that search failure implies impossibility. It uses a maximum of 24 popped equality states per subset and 128 per input across attempts. These limits exclude setup, matching and checking costs.

## What was tested

* Original and three-link chains both proved. Direct premise lookup bypassed all conversions.
* 48/48 deterministic variants proved with renamed symbols, irrelevant facts and definitions, shuffled rows, varying equation orientation, aliases and occasional reversed factor order. These are related synthetic cases.
* No proof without the definition or without associativity. An alias cycle terminated. Three false reversed goals produced no proof. The integer assignment a=2, b=6, c=30 refutes all three.
* A successful proof was encoded with Arena.datum as a B object after abstracting input names. All 24 consistent renamings replayed without search. A changed goal and four corrupted certificates were rejected. The schema requires the same ordered structure, definitions and laws. It is a replay cache, with no demonstrated strategy learning.
* In choices.jsonl each row contains the problem, certificate and state counts per attempted rendering. In the first 24 trials the two integer definitions use witnesses w and −w. Negation is bijective but search has no laws for it. The ordinary form succeeded in both orders. In the other 24 trials two operation symbols denote the same multiplication. Only one has a supplied associativity law, alternating between symbols. Both orders worked. Across the panels 24 proofs required a second rendering and 24 succeeded immediately. All 48 substitutions of the wrong rendering index were rejected. The second panel extends the first after its results were known.

The menu is tried in order. Success is checked after search, so these results demonstrate fallback and proof reconstruction. They give no evidence for predicting the better representation before search. In particular, choosing to unfold after direct lookup and trying another definition after failure are human-written decisions. The next useful test would hold the search budget fixed and compare this controller with a learned ordering on unseen relation families, tracking proof rate, attempted matches and all selection costs.
