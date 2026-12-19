# PSolver CP88

This is an integrated research build. Run with Python 3.12 and the standard library from the extracted project root. Use trusted local inputs. The engine re-executes recorded work when opening state.

```sh
python3 psolver.py CP88/demo.json --steps 8 --save paused.json
python3 psolver.py --state paused.json --save finished.json
python3 psolver.py --state finished.json CP88/demo.json --save extended.json
python3 CP88/verify.py
```

The first command stops immediately after the first failed slice. The second finishes the generated question and its parent. The third submits the same jobs again with memory. To seed a new workspace with the historical 120 finite events run

```sh
python3 psolver.py --import-finite CP88/lab/continuous_state.json CP88/demo.json --save seeded.json
```

Each line of output is a JSON event or the final summary. Use IDs to follow parent and child requests. Jobs are B objects with given information and an explicitly typed target. Submissions, remaining jobs, results, model state and evidence are one portable B graph. A load reconstructs the indexes and checks that replay produces that exact graph. This costs time proportional to the work being replayed, potentially much more than reading the file. The initial imported finite history is trusted and its successful answers are checked. A checkpoint is neither authenticated nor a sandbox. A step boundary can be a whole search. Use --save to persist work.

## What the engine does

See [the input examples](demo.json). Inputs are JSON arrays. Each record includes kind and the fields below.

| kind | fields | scope |
|---|---|---|
| panel | tables, labels | Binary labels for square operation tables of a common order. Find unresolved distinctions, ask for separating equations, then synthesize an integer program over their truth values if the labels are separable. |
| separate | table, other | Find a universally quantified equation with different truth values on these two finite structures. |
| fit | table, outputs | Find a term agreeing with all triples of arguments in lexicographic order. |
| integer | inputs, outputs | Synthesize a bounded integer expression on rectangular examples. |
| sequence | prefix, forecast | At least eight integers and a positive count. Only the prefix is checked. |
| relation | facts, defs, laws, goal | Binary relations on atoms, aliases and a single existential witness over total operations. See CP88/lab/conversion.py. |
| equality | start, rules, goal | Check contextual rewrites. Variables prefixed with ? must occur on both sides of each rule. A goal may contain witness holes. |
| compare | left, right | Structural differences and conflicting substitutions in nested B data. No inference of semantic equivalence. |

Finite elements are numbered from zero. A panel with identical observational signatures and different labels is ambiguous. A generated child can run up to three slices of 96 distinct tests each. Use slice, slices and questions (default four child questions per panel) to change those limits. A queued parent wakes when its child finishes. A miss only describes the bounded search. Use cap for integer search (including the panel classifier), proofs and sequence trials. The accounting units differ. Sequence shadow evaluation, integer reflection, checking and replay can cost additional work.

To apply a fitted panel classifier without labels, put a JSON array of bare operation tables in tables.json and run

```sh
python3 psolver.py --state finished.json --predict 1 tables.json
```

The law vector is recomputed for each table. Raw program outputs on unfamiliar inputs need not be binary. Finite verification applies only to the examples. Symbolic proofs rely on the supplied laws and definitions. Finite observations never enter the proof checker as axioms.

## Research result

[The recorded diagnostic](measure.txt) uses the previous experiment's first conflict, tables 7 and 1 among 4,096 conservative operations on four elements. The evaluator uses the historical C1 discrepancy labels. The fresh solver sees only the two tables and labels. Its finite seed is the application F(x,y), with no C1 file read. The first 96 checks failed. The next 77 reached the equation

```
F(F(x,y),z) = F(F(y,x),z)
```

The numeric solver predicted label 1 when this equation failed. It matched both examples. Among the other 4,094 tables it correctly identified 40 negatives and 3,700 positives. It missed 314 negatives and 40 positives. Always predicting 1 also got 3,740 right. The pair was selected using prior panel results, so this is an exploratory diagnostic.

On the complete labelled panel the minimum mistakes forced by identical observations fell from 353 to 337. After three generated questions, both a fresh and a previously trained session ended at 337. The trained session started at 337 and made an additional distinction without improving this bound. Replaying the first equation alone cost 194,828 cell reads. No full-panel classifier was obtained. Ambiguity is a property of this sample and feature set, not a prediction score.

## Controls and limits

Use --arm shared, reset, answers, parts or isolated for finite candidate retrieval. These controls govern proposals. Panel observations still use verified equations. Use --numeric both, fifo, plain, shared, rules or policy for CP86. The default both exercises rule acquisition and reflection. Earlier CP86 results include regressions with this combination. The default was chosen for integration testing. No general advantage is claimed. Controls are fixed when creating a state.

The supplied scheduler, task contracts, initial term language, interpreter, editing operations and verifiers still constrain discovery. Proof search and sequence evaluation retain their own internal representations. The main transfer demonstrated here is from finite grammar editing through reusable observations to integer synthesis. Domain selection and the decision to ask for a separator remain programmed. The work establishes neither general mathematical discovery from nothing nor sustained recursive self-improvement.

Run python3 CP88/verify.py --history to include four CP86 checks and the 39 archived research scripts. See [feature retention](../FEATURE_RETENTION.md) for controls and boundaries. The historical lab documents describe earlier versions. This distribution includes the local research checkout and lab, not the entire upstream Git archive.
