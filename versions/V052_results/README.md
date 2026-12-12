# Replaying V52 live results

Read V52_DISCOVERY_RESULTS.md and CONTINUE_FROM_V52_RESULTS.md. PLAN.md and the packaged Windows kit are unchanged. DISCOVERY_RESULTS_V52.zip and STRESS_RESULTS_V52.zip are the original data. There is no need to rerun Qwen.

Extract this checkpoint. With Python 3.12 and assertions enabled run the following from its folder.

```
python audit_results.py
python audit_results.py --bench
```

The first command verifies the three ZIP digests, unpacks only the pinned kit to a temporary directory, rebuilds the schedules, runs both frozen reviewers, reconstructs every conflict and digit decision using scalar semantics, enumerates shortest sets, and checks the derived files byte for byte. If a derived CSV, certificate or reviewer log is absent, it is regenerated. Output from the first command is recorded in replay.log. The optional second command additionally prints fresh timing samples. local_timings_ns.json contains the original pairs of selection including decoder and separate verification times in nanoseconds. Timings vary. To check file integrity on a system with sha256sum, run `sha256sum -c SHA256SUMS.txt` before replay.

- DISCOVERY.log and STRESS.log give frozen reviewer totals. The two corresponding results CSVs contain one line per attempt. A blank lost_at indicates success at the optimum. A technical success can still have an invalid mathematical answer.
- diagnostics.csv adds first lost digit, gate and input counts, forcing breakdown and conflicting input states. pairs.csv gives guided minus syntax outcomes and first divergence. traces.csv lists the permitted and optimum-preserving digits at each recorded prefix. Empty optimal_digits means the optimum was already lost. Read codes and binary states as strings to retain leading zeros.
- certificates.json includes original generator descriptions, label tables, all shortest sets, exact and greedy solutions. State order is 0000 to 1111. Bit j of a table entry permits answer j. The two raw ZIPs hold the original scores, decoders, startup checks and manifests.
- fixed_orders.csv tests all fixed digit priorities. handoff.csv records a greedy continuation from each recorded first word. all_starts.csv records the same continuation for every possible first word. The guided flag indicates first-word eligibility only. A tied_top of 1 includes unique maxima. For the expected uniform-splitter result average optimal over eligible words separately per problem, then sum these averages within each group. The exploratory comparisons are entirely offline.
- The report and checkpoint are internal analysis. The hashes check file integrity. Certificates and replay check finite mathematical and recording consistency. Neither constitutes external adjudication.
