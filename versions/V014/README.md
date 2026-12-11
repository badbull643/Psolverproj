# V14 checkpoint

Start with `CONTINUE_FROM_V14.md` and unchanged `RESEARCH_STRATEGY_GUIDE.md`. `RESEARCH_REPORT.md` contains proofs, comparison and limitations. Frozen statement-based attempts are in `FIRST_ATTEMPTS.md`; post-comparison diagnostics in `diagnostic_protocol.json`.

Reproduce using Python 3.10+ and SymPy: `python diagnostics.py`, then `python audit.py`. Results overwrite local JSON; timing naturally varies. Original recorded JSON/logs are included. Verify protocol/attempt hashes before reproduction: `sha256sum -c PROTOCOL.sha256 FIRST_ATTEMPTS.sha256 DIAGNOSTIC_PROTOCOL.sha256`. Full checkpoint `sha256sum -c SHA256SUMS.txt` (before rerunning). On Windows Python hashes can be computed with hashlib. Neither a GPU nor external data is required for diagnostics. Source URLs in report; no claim of independent solution discovery or blinded grading. Next evaluation design in `V15_EVALUATION_GATE.md`.
