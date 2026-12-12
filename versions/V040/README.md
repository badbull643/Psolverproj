# Reproduce V40
Extract the checkpoint into an empty directory. Use CPython 3.12.16 on Linux, standard library only. Run from this directory with assertions enabled.

    sha256sum -c SHA256SUMS.txt
    python replay.py

Replay regenerates cases from V39 inputs.json and transfer.json, runs the original and corrected sweeps, stats, exhaustive enumeration, audit and baseline in a temporary directory and compares JSON after ignoring floating times. It compares the first two lines of exact.log as well. Allow about a minute and 1 GiB RAM. Recorded replay.log is the original check. Checksums establish integrity only.

PLAN.md and PLAN.sha256 record the initial design. CHANGE.md and CHANGE.sha256 describe the implementation correction. The exhaustive script implements the planned check. The complete recursive solver, portfolio and optimized raw budget comparison are follow-ups. Inherited diagram.py, spectrum.py, run.py, retry.py and second.py serve as modules. Do not run their old main programs for V40.

Each cases.json value is [bit count, gate list, output index, prices]. Gate indices follow primary inputs. Final JSON lines contain case ID, order time and method records. Test masks encode parity and children for zero and one. Leaf masks specify all remaining bits to read, with residual ID local to the diagram. Audit rows give five diagram records, elapsed time, recursive result [degree, plan or null, counts, allocations], recursive time, independent [optimum, state count] if small and minimax time. Baseline rows give states and time. The five orders are grouped, DFS, support-sorted DFS, use frequency and numeric. See stats.log for totals. Full historical materials are in the continuation.
