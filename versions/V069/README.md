# V69 · Reproduction and navigation

Read the [research report](V69_RESEARCH_REPORT.md), [theorems](V69_THEOREMS.md), [claim ledger](CLAIM_LEDGER.tsv) and [next questions](CONTINUE_FROM_V69.md). Open [the interactive example](V69_Failure_Lab.html) locally in a browser. It needs no network connection. Its example is recorded data and its large-width question counts use the formula. The stress experiment itself runs through width eight.

## Reproduce

Extract the checkpoint, or open V69 inside the extracted master. From the folder containing this file, run

```sh
python replay.py
```

Tested with Python 3.12.16, standard library only. Use normal mode with assertions enabled. The script verifies the manifests and local freezes, copies the experiment to a temporary directory, regenerates deterministic tables, traces and audit results, and compares them against the record. It skips equality of timing files, timing aggregates and console logs. If Node.js is installed, it runs the optional script check for the interactive page. This exercises the controls against a simulated document. Browser layout has not been visually verified.

For new timings use a disposable copy and run the following commands there. Regenerating outputs directly in the saved folder changes its manifest.

```sh
python run.py
python analyse.py
python stress.py
python audit.py
python diagnostic.py
python lift.py
python audit_lift.py
python pipeline.py
```

## What to inspect

- [Protocol](PROTOCOL.md), [costs](ACCOUNTING.md), [correction](ERRATA.md), [stress plan](STRESS.md), [gate experiment](LIFT.md) and [sources](SOURCES.md). The local hashes document the file versions. They provide no external timestamp. The initial interrupted run is archived under initial. INPUTS.sha256 is checked against the generator's canonical data in run.py.
- population.py and inputs.json define the simulated presentations and teacher. syntax.py and learn.py define the observations and question choices. build.py constructs expressions. verify.py, audit.py and diagnostic.py check claims and examine witnesses. No separate researchers have validated the proofs.
- setup.csv, learn.csv and construct.csv give individual outcomes. questions.json records answers as triples with true for different. expressions.json gives the constructed tuples. times.json has raw nanoseconds in run order. aggregate.csv and analyse.log contain summaries.
- lift_data.py and lift.py generate the separate full-target experiment. See lift.csv, lift.json, lift_times.json and audit_lift.json. pipeline.py feeds recorded learner predictions into the original builders. The output in pipeline.json counts correct and incorrect reconstructions separately.
- The archived V68 master contains the previous checkpoints and the researcher's original addendum. The guide and active direction remain unchanged.
