# V15 standalone checkpoint

Read `CONTINUE_FROM_V15.md` and unchanged `RESEARCH_STRATEGY_GUIDE.md`. Full proofs, exact assumptions, historical links and results in `RESEARCH_REPORT.md`.

Python 3 standard library only, CPU. From extracted directory:

```
sha256sum -c SHA256SUMS.txt
python experiment.py > run.log
python audit.py > audit.log
python repair.py > repair.log
```

The first command checks the archived state before rerunning. Reruns overwrite generated outputs and timings; compare logical results/certificates rather than wall-time hashes. `protocol_original.json`, `cases_original.json`, `preflight_partial.log` record initial aborted execution; amended `protocol.json` used for final experiments. Secondary protocol frozen separately. No external packages or network needed. Manifest verifies bytes, not mathematical truth. Historical extracts are verbatim copies from V8 quantitative-interface savepoint; complete history in continuation bundle, original N176 absent.
