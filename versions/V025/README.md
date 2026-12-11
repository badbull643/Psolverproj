# Shape of a Problem V25 — failure-directed law routing / human pilot

Start with CONTINUE_FROM_V25.md and unchanged RESEARCH_STRATEGY_GUIDE.md. RESEARCH_REPORT.md is the full report. The participant test is prepared, not executed. `pilot/FACILITATOR.md` gives the first session plan. Do not send the full archive to participants (solutions included). `CLAIM_LEDGER.tsv` separates mathematical results, empirical tests and open claims.

Reproduce the executed finite diagnostic with Python 3.13 (3.10+ likely, not tested), NumPy/SciPy; the pilot identity check uses SymPy. From this directory:

```
python freeze.py
sha256sum -c PROTOCOL.sha256
OPENBLAS_NUM_THREADS=1 python experiment.py
python audit.py
python pilot_math_check.py
```

Reruns replace raw JSON/timings, so work on a copy and keep frozen originals. All primary cases are finite, researcher-formalized. `results/` holds raw evidence, summaries, audits and inherited archive checks. No human or model inference data. `LOG_TEMPLATE.csv` intentionally header-only. The unchanged V24 complete bundle is in the continuation ZIP. No speedup, human efficacy or general invention claim.
