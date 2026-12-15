# V160 reproducibility

Run from version root:
    export PYTHONPATH=.:tests
    sha256sum -c runs/v160_development/source_sha256.txt
    python tests/v160_experiment.py
    python -m unittest discover -s tests -p 'test_*.py'

Cold d4 run from independently checked V156 full projection. The same
controller/population then acquires source-restricted d5 covers. No full
projection for dimension 5. 9/27/81 proof nodes share exact content names.
cap4_dag.json and cap5_certificate.json contain self-contained DAGs.
cold_pause, cap4_result, cap5_result, population document actual
task dependencies, quanta, names, costs, source literal witness and term
evidence. cold_independent_replay, cap5_independent_replay document
fresh independent verifiers that recheck all required evidence. The warm
cache is exact-context and exact-content; no persistent verified flag.

coupled_cycles.json is the unrelated V159 control. unstructured_graph.json
is a new harder seeded random graph with same total construction/optimization
branch-node ceiling for original and recursive optimizer. Verification,
table and assignment work is separate. This was a development study with
an additional stress case after initial runs, not a frozen blind benchmark.
No expected opt supplied to either algorithm. The unstructured output
was generated via stress() separately after main() and is included by
the full script now. Logs record both invocations.

See STATUS.md for limitations and negative results.
