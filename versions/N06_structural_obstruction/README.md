# Quantitative Interface — Structural Obstruction Checkpoint

Additive research checkpoint. Read RESEARCH_REPORT.md for T30–T33, scope, proofs, and limitations. Read CLAIM_LEDGER_UPDATED.tsv and OPEN_PROBLEMS_UPDATED.md for the updated research state. Original archives unchanged.

Reproduce:

    python3 check_blocks.py
    g++ -std=c++17 -O3 -Wall -Wextra singleton_four_direct.cpp -o singleton_four_direct
    ./singleton_four_direct 4
    g++ -std=c++17 -O3 singleton_four.cpp -o singleton_four
    ./singleton_four 4
    python3 singleton_reference.py

The reference script uses the compiled direct evaluator in this directory and independent full subset/partition pruning. Both exhaustive runs should match their archived logs. SHA256SUMS.txt lists the files in the packet. Results internally checked, not formal verification or literature novelty certification. Unrestricted D(6) remains open.
