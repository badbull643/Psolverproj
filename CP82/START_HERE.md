# Running CP82

Use Python 3.12 and the standard library. In the public branch, start in CP82. In the full archive, start in the extracted package root. The public source regenerates the evidence locally. The complete package also includes the recorded runs and prior checkpoints.

```sh
export PYTHONPATH=full_engine
python -m unittest test_cp82
python cp82_experiment.py
python cp82_inquiry.py
python cp82_theory.py
python cp82_transfer.py
python verify_cp82.py
```

The scripts overwrite their own JSON files. Keep an untouched copy if you need the original checksums. In the full package, run the verifier immediately or run all 88 tests with `python -m unittest discover -p 'test_*.py'`. Run `sha256sum -c SHA256SUMS` before regenerating files.

## Continue an experiment

Run the theory script first or use its recorded results. Only load trusted checkpoints. Each input row contains x and optionally y followed by the observed output. Fit uses only the train rows. A finite fit can fail later, including at singular inputs.

```sh
export PYTHONPATH=full_engine
echo '{"name":"example","train":[[3,4,19],[4,5,29],[5,3,23],[7,6,55]],"test":[[8,7,71],[9,4,49]]}' > example.json
python cp82_resume.py example.json generation6.json --state cp82_theory_results.json
```

Select a lineage using --lineage 0, 1 or 2. Use --state generation6.json with a new input file and a fresh output filename for the next generation. Omit --state for a cold start. State indices start at zero. The continuation utility studies one additional table and saves its B memory, formula, proofs and predictions. It does not run the batch controller.

## Implementation map

- full_engine/psolve/b_generations.py implements selector synthesis, counterexamples, checkpointing and point proofs.
- full_engine/psolve/b_inquiry.py ranks objectives and boundary experiments.
- full_engine/psolve/b_relations.py searches for relationships and checks guarded rational identities.
- cp82_worlds.py contains the observations and reference families.
- cp82_transfer.py restores checkpoints without changing the original histories.
- verify_cp82.py reconstructs tasks and replays the evidence.
