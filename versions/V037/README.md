# V37 reproduction

Use a fresh unpacked copy on Linux, Python 3.12.16, standard library only. Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V37.md and V37_RESEARCH_REPORT.md. Keep assertions active. Before replay check

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done

Then run in sequence

    python cases.py
    python run.py
    python audit.py
    python challenge.py
    python example.py
    python replicate.py
    python grouped.py

The full replay took about one minute locally. Regeneration overwrites JSON with changed timings. The protocol hashes are local records without third-party time stamps. The ten-second guard applies inside instrumented search loops at 128-state intervals. Small reference computations ran uncapped. No primary search timed out.

previous.json is the exact V36 small input. cases.json rows contain name, column masks, offset, obligation masks or bin definitions, and costs. A set bit in y means a violated equation. Output indices refer to the flattened row order starting at zero. Bin indices also start at zero. raw.jsonl stores results in case order. Rank records contain optimum, visited states, attempted splits, search seconds, plan and emission seconds. A node is [fresh indices, functional, left, right, mask of cached bits, constant]. Take the right branch when fresh bit parity XOR cached masked parity XOR constant equals one. Leaves contain out. Coordinate records omit the plan and emission time. Reference and discard triples contain cost, states and seconds.

audit.json contains group counters and initial shortcut gaps. challenge.json stores detailed first-split costs for losses and all follow-up bases. Base numbers are zero-based global indices. A challenge record contains free optimum, best commitment and rows [partition, paid coordinates, unrestricted cost after that cut, committed cost]. example.py uses a copy of the first-split helper without the driver. replicate.json and grouped.json store both timing comparisons. Logs preserve original measurements. The initial solver, failed output and diagnostics are archived for comparison. The challenge selects the seven original losses from initial.jsonl, whose costs agree with raw.jsonl. Only the corrected plans in raw.jsonl should be used. The initial code is historical.
