# CP86 | One discovery runtime across five task families

**Decision.** Keep the common runtime for research. Do not promote the
combined policy and library. Its initial advantage did not repeat. The
earlier CP85 and CP86 engines are unchanged.

[Primary freeze](https://github.com/badbull643/Psolverproj/commit/41ea45a507052902f60bc82657eec43d4e11f2ea)
· [Protocol](PROTOCOL.md) · [Primary results](summary.txt)
· [Follow-up design and failed launcher](FOLLOWUP.md)
· [Verification](verify.txt) · [Capability register](features.tsv)

## What's integrated

The [engine](engine.py) accepts tables of integer observations. It has no
task-family argument. The [external panel](panel.py) supplies inputs and
checks predictions. Sequences receive the index and three preceding values.
Graph tasks receive six incidence bits. Constraints ask for a feasibility
predicate on a grid. This tests one representation of these problems,
with no claim to handle arbitrary graphs or symbolic proofs.

The [campaign](campaign.py) represents goals, mathematical expressions,
acquired templates, contrast witnesses, training evidence and the priority
expression in the CP85 B arena. All arms use 0, 1, input columns, addition,
subtraction, multiplication and strict comparison. Alternating expansions
use a common store. When two rows give the same intermediate value but
need different outputs, the engine can seek an operand separating them.
If both values agree on those rows, no deterministic binary operation
on the pair can separate them. Finding a distinguishing operand is only
a necessary step for that combination.

The engine also builds a new supervised problem from its own history.
It labels used intermediate expressions and nearby unused alternatives.
The same expression search runs on that goal, with the acquired library.
Its best partial fit becomes an executable ranking expression. The host
supplies what is measured, the labels, search budget and stopping rules.

## Results

Of 38 fitting tasks, 19 produced an expression matching every visible
row. The engine extracted six templates. The expression x + y² appeared
in both a sum-of-squares sequence and an arithmetic task. The expression
(x − y)² appeared in arithmetic and as exclusive OR on two bits. These
instances show common syntax across input representations.

The priority program selected just the third supplied feature, which
indicates that a candidate has no observed output conflict. It matched
23 of 34 training labels after 1,600 work units. This is feature selection,
not invention of an observation or proof of a generally useful strategy.

| Arm | Validation / 27 | Exam / 42 | Follow-up / 120 | Follow-up work |
|---|---:|---:|---:|---:|
| FIFO | 4 | 7 | 66 | 105,323 |
| Alternating FIFO and agreement | 7 | 7 | 47 | 122,554 |
| Add contrast requests (shared) | 7 | 7 | 47 | 122,516 |
| Shared plus templates | 4 | 5 | 34 | 151,944 |
| Shared plus learned priority | 4 | 7 | 59 | 112,158 |
| Shared plus both | 4 | 13 | 39 | 133,331 |

Validation selected shared on a 12-unit tie-break against plain. The declared
test was an improvement over shared, so the primary test failed. The
combined arm's 13/42 was visible only after evaluating all controls.
Nine of those 13 correct programs combined work from both expansion orders.
Eight reused an acquired template. For example, it predicted the sum of
odd squares through index 40 by adding the square of 2n−1 to the previous
value. None of the arms solved any of the six primary graph tasks.

The frozen follow-up used 24 generated problems per family and no refitting.
The combined arm gained five and lost thirteen against shared. The priority
alone gained sixteen and lost four. FIFO beat every arm overall. It found
66 correct programs and seven that failed on hidden rows, with 47 misses.
The combined arm found 39 correct programs and seven wrong fits, with
74 misses. Contrast requests activated 120 times for shared, with no
difference in the set solved relative to plain. These are conditional
findings under a common counted-work cap. Extra evaluation and macro
charges leave less room to enumerate expressions.

| Follow-up family | FIFO | Shared | Priority only | Both |
|---|---:|---:|---:|---:|
| Integer sequences | 11 | 6 | 9 | 1 |
| Arithmetic | 17 | 17 | 16 | 17 |
| Logic | 11 | 11 | 11 | 10 |
| Graphs | 7 | 3 | 7 | 1 |
| Constraint predicates | 20 | 10 | 16 | 10 |

The initial follow-up launcher failed before scoring a task. The replacement
[freeze](https://github.com/badbull643/Psolverproj/commit/5acf7ce1b4b693ee5f6048e710eed88e26d11fa2)
corrected only the call and checked the cap. See [records.json](records.json)
for the portable campaign and primary evidence and [followup.json](followup.json)
for individual follow-up outcomes.

## Running the prototype

Run from this directory with Python 3.12 and the standard library.

```sh
python3 verify.py
python3 solve.py examples.json --state records.json
python3 solve.py examples.json --arm fifo
python3 solve.py examples.json --state records.json --arm both --save trial.json
```

The saved default is the validation winner. A new campaign also starts
with shared search. To train from scratch, provide a JSON object with
a train list and a queries list like [examples.json](examples.json).
Each entry has inputs (equal-width integer rows) and outputs (one integer
per row). Query entries may include predict rows. With --save, use a
new path. Use trusted snapshots only. Training is a single batch and
validation selection belongs to the experiment harness. Query results
do not retrain the campaign. An example fit has no independent guarantee
on new inputs.

Verification runs six unit tests, restores state, checks predictions with
a separate scalar stack interpreter, verifies recorded contrast witnesses,
and regenerates both studies byte for byte. The repository-wide historical
zip check needs the full Git checkout and was not run in this subset.

## NOT IMPLEMENTED

No general proof discovery, arbitrary problem parsing, invented execution
semantics, autonomous choice of input columns, indefinite improvement,
mid-search switching by the retired scheduler, independent blind benchmark
or automatic promotion. Python still controls queues, storage, expansion,
feature definitions, acquisition, validation and stopping. Work counts
omit bookkeeping, memory and verification. The follow-up reused the same
problem families. A failed bounded search establishes no impossibility.
