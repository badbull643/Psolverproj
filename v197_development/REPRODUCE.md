# V197 reproducibility
Use Python with the inherited dependencies (see V196). From clean extracted
`v197_development` directory:
```sh
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256
sha256sum -c training_sources_frozen.sha256 learned_frozen.sha256 inputs_frozen.sha256
sha256sum -c results_frozen.sha256
PYTHONPATH=. python -m unittest discover -s tests
```
For acquisition re-run, in a disposable extracted directory, retain
`training_sources/` and manifest, then:
```sh
cp learned_library.json original_library.json
cp training_report.json original_training_report.json
PYTHONPATH=. python audit/learn_v197.py train
cmp learned_library.json original_library.json
```
Training report elapsed varies. Compare remaining fields exactly.
Optional prepare step requires the sibling byte-verified V196 hydration
`archive_verify_v196/v196_development/`; it copies parent proof records.
The included source manifest and raw records allow training without the
parent checkout. The fresh literals and reference code were frozen
before primary; no need to remake them. To rerun all primary from
disposable extracted copy:
```sh
mv results_v197 results_v197_original
PYTHONPATH=. python audit/run_v197.py > rerun_primary.log
python audit/reference_v197.py
PYTHONPATH=. python audit/score_v197.py > rerun_score.log
```
Four cold subprocesses, 300,000 or original per-case cap, six seconds
internal, ten seconds process watchdog, 2GiB address-space limit.
The reference program is executed after all primary runs. Compare
statuses, independent exact replay, references, paid ledgers. CPU/wall
depend on system load; time-limited outcomes can differ. Proof replay
and source hashes checked independently of proposal scheduling. Original
V196 mathematical B checker is shared authority, not a different
mathematical implementation. Fresh numeric references use standalone
literal enumeration and real inequality.
