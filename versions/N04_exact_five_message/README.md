# Reproduce exact five-message checkpoint

Compile: `g++ -std=c++17 -O3 -Wall -Wextra exact_five.cpp -o exact_five`

Run `./exact_five 3` (7,148 full encodings), `./exact_five 4` (0), and `python3 reference_check.py` (52,447 independent full-type comparisons, 0 disagreements). `./exact_five 4 nosym` disables same-set swap pruning; this separate run was not completed here. C++ and Python standard libraries only. Logs are retained. See RESEARCH_REPORT.md for proofs, scope, finite hypotheses and limitations. Original savepoints are unchanged.
