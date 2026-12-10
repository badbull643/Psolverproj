# Sharp-pattern frontier checkpoint

Read RESEARCH_REPORT.md first. This additive checkpoint audits T24–T26, reproduces exact D(5), proves T27–T29, and records partial six-message search. It does NOT solve unrestricted D(6). No previous archive modified.

Reproduce six-message tests (C++17 with GNU unsigned __int128, Python 3 standard library):

    g++ -O3 -std=c++17 six_search.cpp -o six_search
    python six_reference.py
    python block_classification.py
    ./six_search 7 70 15
    ./six_search 7 5 18

The last two commands are time-limited attempts, not certificates of infeasibility. `small_universe_six.cpp` is a separate unfinished DP experiment; compile with the same flags. Archived five-message checker in previous checkpoint can be rebuilt and run with argument 4; log here is a reproduction.

The new private-leaf bound includes the linear correction floor(17(r-2)^2/8-(r-2)/4). The clean asymptotic upper coefficient is 17/8. All new theorem claims are internally derived, not formally or externally certified.
