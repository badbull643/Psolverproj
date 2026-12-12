# Reproduce V41

Unzip this checkpoint into an empty directory. CPython 3.12.16 on Linux, standard library only. Keep assertions enabled. Run from that directory.

    sha256sum -c SHA256SUMS.txt
    python replay.py
    python validate.py

Replay runs generation and all substantive searches in a fresh temporary directory. It checks the deterministic portions of the exhaustive logs and compares the tables, priced results, exposures and tie audits after excluding floating timing fields. Allow roughly a minute. validate.py independently reconstructs each cell cone and checks four named examples with a separate raw recurrence. Logs record original measurements. Checksums establish integrity only.

PLAN.md preceded the primary run. PRIMARY.sha256 covers generation, engine, main and tables. audit.py and boundary.py implement the four-bit checks. FOLLOW.md and FOLLOW.sha256 record the exploratory exposure test. ties.py was added after those outcomes. stats.py summarizes main results. The nested continuation contains prior versions.

Each results.jsonl line gives task, prices, initial block existence, three adaptive records (raw, root-only, recursive), plan counts, check time, fixed cost, order and time. Adaptive records contain cost, plan, counters and time. An ask node gives input positions, derived truth table, then both branches. Within any table the first listed position changes fastest. A read node reads its entire remaining list. Block price is recalculated by independent minimax in main.check. The policy evaluation uses raw optimal continuations.

expose.json entries store cover/direct seconds, candidate counts, internal counters with different meanings and two priced records. Each non-null record stores the chosen (price, block, fixed inputs, values, operation), optimum, forced-first cost, policy cost and time. ties.json gives optimum, trial count, minimum and maximum policy tuples (full cost, first cost, block, order, values, operation) for each pricing. Times are in seconds and RSS is in KiB.
