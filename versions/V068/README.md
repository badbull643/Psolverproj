# V68 · Files and reproduction

Read the [report](V68_RESEARCH_REPORT.md), [proofs](V68_THEOREMS.md), [literature note](PRIOR_WORK.md), [claim ledger](CLAIM_LEDGER.tsv) and [handover](CONTINUE_FROM_V68.md). The [A5 explorer](V68_Explorer.html) works offline in a JavaScript-enabled browser. Its controls were exercised in Node with a simulated document. A browser layout check was not performed.

Extract the checkpoint. With Python 3.12 and assertions enabled, run the following command in the directory containing this README. The new V68 work requires only the standard library. Node is optional for the interaction test.

```sh
python replay.py
```

To include the original addendum script install its dependencies in a separate environment. The following configuration was used here.

```sh
python -m pip install networkx==3.4.2 numpy==2.3.5
python replay.py --addendum
```

The replay checks the manifest, hash records, deterministic JSON except times.json, cost.csv and HTML. The optional addendum step compares seven CSVs byte for byte. It does not validate authorship, chronology externally or review the mathematical proofs. Run times are observations from one host. The scratch copy for regeneration is temporary.

### Evidence map

- Shape_of_a_Problem_V63_Addendum.zip is the original unmodified branch. replayed_addendum.log is the first rerun. The report's historical conclusions should be interpreted with its own caveats.
- check_a5.py generated a5_full.json before the primary experiment. The variables x,y,a name the tested object, counted argument and anchor. Uppercase letters invert. Positions start at 1. This audit used ground truth. The subsequent engine does not import the audit. select_a5.py uses its parity helper to set up the anchor and opens gold scores only after deciding.
- PLAN.md and PLAN.sha256 fix the design, bank and generators. INPUTS.sha256 holds the full input digest. FREEZE.sha256 locks the solver, verifier and trial. SCREEN.sha256 also locks selection. These are local records. The code structure separates input and grading by call interface, without an external sandbox.
- tables.py, engine.py, verifier.py and trial.py produce summary.json, cost.csv, witnesses.json and times.json. Each trace entry records row, column, left count, right count, pairs rejected. A map is paired with its outer then inner generating operation. L fixes the first slot, R the second. Atom and output entries and signature cache capacities are recorded separately. Missing counter columns are unused. Identity and relabellings are checked. analyse.py derives aggregate.csv and analyse.log. The generic win column concerns generic arms only.
- screen.json records the protected bank. PARTIAL.md and PARTIAL.sha256 govern the subsequent exposed A5 diagnostic. partial.json indexes bank entries from zero. The 12-anchor loop in partial.py is extended to 24 in guarantee.py. scope.py, rank.py, strata.py and boundary.py are later diagnostics, each with JSON and a timing log. rank.py checks a shortest set once per class. strata.py uses breadth-first generation in deliberately harder examples.
- explorer.py creates the interactive artifact from local JSON. test_chart.js checks all individual symmetry settings and the other rules. SHA256SUMS.txt covers all other package files. The master includes the previous master byte for byte.
