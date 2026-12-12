# Reproducing V42

Extract the checkpoint into an empty directory. CPython 3.12.16, standard library, assertions enabled. Run from that directory.

    sha256sum -c SHA256SUMS.txt
    python replay.py
    python verify.py

Allow roughly two minutes. Replay regenerates corrected sweeps and extra analyses in a temporary directory, checking deterministic JSON fields and certificate counts. The separate verify command independently checks every positive comparison using consistent assignment sets. Source tables and engine.py are inherited from V41. Its continuation includes the generator, rule convention and seed. No network needed.

four.jsonl and seven.jsonl store task, prices, raw optimum, counters, gap records and timings for exhaustive raw, optimized raw and incremental constrained search. Each gap record contains block indices, costs by cap, strict-policy cost, trees by cap then strict tree, and initial row count. A tree is [index,zeroChild,oneChild], [-1,answer], or [-2,remaining indices...] for direct residual lookup after those reads. Inputs use least significant bit first. The last spectral bucket 4 means unresolved through depth three. family.py tests two constructed weighted examples. Original files prefixed original are archived failures. Do not use their trees. CORRECTION.md describes the repair. FIRST.md and OLYMPIAD.md are the pre-comparison proof record and subsequent audit.
