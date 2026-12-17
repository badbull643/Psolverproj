# CP67 — observation-guided higher-order relational discovery

## Design and scope
G1 solver-only experiment. No G2/Qwen comparison. The entire CP66 Python
inventory is byte-identical; the new standalone module relational_discovery.py
shares CP66's scalar semantics, immutable B objects and exact scoped proof
kernel. It adds a competitive relation lane to the existing CP66 forward and
structure lanes under a shared paid meter, not a new legacy Worklets checkpoint
format.

Starting from original graph incidence, compile both numeric sides of an
equality to callable scalar programs. Observe counterfactual inputs generated
independently of the actual target. Synthesize a scalar projection over the two
incident results by typed vector closure. Programs whose observed diagonal
values are constant and whose actual graph values show contrast compete.
These are empirical hypotheses, never universal algebraic axioms. Projection
programs may use other learned named projections.

The projected graph is provided as a first-class callable F to another
synthesis problem. Candidate scalar methods receive F, an observed target
value, and probe-coordinate arguments. All typed numeric operations compete;
dynamic F application and later named method calls also compete. Semantic
vector target joins apply every primitive in both orientations to the desired
response and an observed vector, then look for a matching already observed
vector; candidate constructors are verified on fit and disjoint confirmation
observations. No inverse/derivative/interpolation table, supplied answer,
coefficient extractor or finite-domain witness search.

One acquired return method was (program serialized in training_book):
  G(F,y,a,b) = (y-F(a))/(F(b)-F(a)).
With a=0,b=1 and an affine F of nonzero slope, it recovers the original
coordinate. It is not a universally valid inverse; it was acquired by
observation-guided program synthesis and verified on each subsequent binding
and again by the unchanged exact proof kernel on the original claim.

## Declared human-supplied discovery foundation
- Equality root query and scalar graph compilation are supplied; general
  multi-binder graph constraint network and arbitrary subgraph-program
  extraction not yet learned.
- Typed interpreter: arg, literal, apply, lambda, invoke, named. Literals of
  compiled graph functions come from problem syntax; synthesized methods
  receive observed arguments and callable inputs. Library names are
  content-addressed and dependencies recorded. No native eval.
- Counterfactual probe schedule 0,1,-1,2,-2,..., skipping undefined function
  evaluations. Initial 7 valid probes (seed, not max); methods require at least
  two fit and two independent confirmation rows, and anchor widths compete.
  When a fitting candidate fails root certification, additional independently
  generated observations widen search. All paid under shared cap. Original
  oracle answers are absent. Probe coordinates are generic supplied
  observations, not enumerated candidate domain solutions.
- Vector alias collapse is instance-local; noninvariant and degenerate
  projections refused. Exact scalar operations plus typed relational
  target-join search, observation memoization, virtual cost scheduling,
  content-addressed reusable programs. Scheduling heuristics and synthesis
  operators are still supplied, not fully self-invented.
- Method acquisition is an empirical hypothesis with checked observation
  origin, not a proven universally quantified theorem. Root acceptance
  requires exact proof. Bounded is not a refutation.
- Program-valued synthesis is demonstrated by the learned F-accepting method.
  Program composition is allowed (one acquired projection calls another);
  training acquired just one higher-order method, not a general library of
  mathematically distinct inverse families.

## Fresh frozen experiment
Source and engineering generator frozen before entropy draw. Developer-authored
synthetic grammar, 12 train, 16 test (14 positive; 2 negative). Includes
nested, branching affine, both-open affine, rational and nonlinear cases.
Independent exact finite Fraction oracle computed from literal input and
not passed to solver. Not externally authored/blind custody.
CP66 and CP67 both use same U.Meter and exact proof kernels, paid cap
400,000 per training input and 30,000/400,000 per test query. CP67 additionally
charges its new search/vector/observation work. Paid quantities are algorithmic
accounting, not wall-clock calibration. Each experienced test fork uses the
same trained state; no cross-test learning. Tight tier method-removal
ablation retains CP67 projection definitions and CP66 legacy catalogue,
removes the one acquired callable method before tests, and otherwise uses
identical CP67 code and in-task acquisition.

| Engine | training positive | fresh 30k | fresh 400k |
|---|---:|---:|---:|
| CP66 experienced | 6/12 | 2/14 | 4/14 |
| CP67 cold | no pretraining | 2/14 | 10/14 |
| CP67 experienced | 11/12 | 10/14 | 10/14 |
| CP67 methods removed | same train minus method | 2/14 | not run |

Both negative controls refused certification in all arms. Four rational /
nonlinear positive tests (test-10..13) remained bounded even at 400k.
Eight new positive test IDs 02..09 are solved at 30k ONLY by experienced
CP67, and all use the same inherited higher-order program acquired on
train-01 (id 2fe01eb2b37899412b3b9aa0c62aa7cc2cfc71202f5d8f88301318219b25563b).
Four branching, four both-open. Removing only learned methods removes all
eight solves. At 400k cold finds the same 10, while CP66 finds only 4.
No learned-only unique solves at high cap, no claim of general nonlinear
discovery. Positive cases and all proof outputs preserved.

Training worked with an empty book: CP67 810,516 paid; CP66 2,782,108 paid.
CP67 acquired 3 projection names and 1 callable method name. One projection
calls an earlier projection. Across 400k matched solved tests:
cold 1,076,674 vs experienced 78,995 paid (92.663% reduction, 13.63x lower).
All 16 400k tests: cold 3,476,674 vs experienced 2,478,995;
experienced+full training cost = 3,289,511, still 187,163 less than cold
evaluation alone on this cohort. At 30k the small batch did not amortize
training. Results from the two test caps are repeated runs of the same cases,
not independent samples, and training overhead explicitly separated.

Prior CP66 branching test-08 and test-09 were both unresolved at 120k.
Retrospective frozen CP67 using the freshly trained method certified them
in 5,151 and 6,431 paid respectively (prior dataset read during development,
not additional fresh discovery evidence).

## Verification
Candidate and baseline run again under identical frozen inputs. Byte-identical
full result/event JSON:
CP67 4bdfb31740c6d55a485dd2ec91bbf8938a8b4f2967606514d0ad1038735ac1a9
CP66 2a923eeb6f038c67f169b7075b6c8af55d94daf2e77f74c1c857c66eafdfcdbe
Post-run auditor independently recomputed finite truth and witness sets from
each original encoded mission; 57 fresh root proofs replayed; zero false
positives. 31 relational and 26 legacy winner programs re-executed; 23 of
31 relational winners used inherited methods (includes training, repeated
budget tiers). 218 legacy local proof checks; 692 graph observation rows
audited against independent original syntax evaluation; 4,612 projection
and 528 method observation checks. Definition and binding events with
names, dependencies, callable source and observed values reconstructed.
Counts include repeated events/tiers, not distinct universal theorems.
Six new controls pass. CP66 source unchanged; no old full regression rerun.
Two additional prior-problem certificates individually replayed.

## Implication
Clear controlled evidence of autonomous acquisition and reuse of a
higher-order structural callable, sufficient to unlock fresh roots under
matched resource caps and amortize training on one cohort. This is still
synthetic affine generalization, not unrestricted mathematical structural
discovery. No supplied affine inversion formula, but supplied query
projection and observation scaffolding.

Next direction: learned relational programs over *collections* of callable
subgraphs and proof constraints, including multibranch decompositions and
program-producing methods. Compete new projections/constraint partitions
without providing problem-family-specific algorithms (factorization,
polynomial solving etc.). Keep existing exact root evaluator and measure
further cross-family learning rather than tune to these test cases.

Standalone experimental route; no remote GitHub push. Upgrade patch applies
after CP66.
