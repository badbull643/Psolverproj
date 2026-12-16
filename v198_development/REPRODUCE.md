# Reproduce V198 (G1)
From clean extracted v198_development directory:
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 training_inputs_frozen.sha256 library_frozen.sha256 acquired_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
```
The original V185 literal cut files are preserved locally with verified
Git blob IDs, so no network needed. To reproduce acquisition in a
disposable extraction (preserve original files first):
```sh
mv acquisition_v198 acquisition_v198_original
cp repair_candidates.json original_candidates.json
cp repair_selected.json original_selected.json
PYTHONPATH=. python audit/train_v198.py train
cmp repair_candidates.json original_candidates.json
cmp repair_selected.json original_selected.json
```
Training report measured CPU/environment may alter capped progress;
candidate/selection exact identity is expected on deterministic work
caps. Fit/validation manifest supplied; no new training item from primary.
Primary after freeze:
```sh
mv results_v198 results_v198_original
PYTHONPATH=. python audit/run_v198.py > rerun.log
PYTHONPATH=. python audit/score_v198.py > rerun_score.log
```
Original caps, 6 seconds internal, 10s watchdog, 2 GiB address space,
4 cold subprocesses. Old proof checker independently replays every
claim; score_v185 construction is separate direct scalar check of
actual supplied finite row obligations. No reference answers in child.
Evaluation reference values are archived; fresh construction scores
check the requested finite contract, no target expression. Program
proofs are conditional on literal finite domains; no universal claim.
