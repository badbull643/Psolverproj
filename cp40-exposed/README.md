# CP40 exposed matched curriculum
Engineering rerun, not fresh or formally isolated discovery.
Inputs are the original CP39 curriculum; configuration differs only in the
two opt-in switches. Launch with portfolio experiments disabled as CP39.
Stage the exact strict source and input/config using engineering/candidate_readiness.py.
Reuse cp39-exploratory/replay.py with stage and output paths to verify chain,
empty-start, paid ledger and proof replay; run compare.py after creating out/
and replay.json. The worker never reads comparator or CP39 references.
SUMMARY.json reports all paired branches. PROOF_ARCHIVE.json retains packed
certificates, checked composition evidence and selected trace rows.
ARTIFACT_HASHES.json identifies original raw artifacts, which remain in the
current workspace and are not included in Git. Hashes alone cannot verify
missing raw data. replay.json is the fresh external replay report. Checker
replay is not an independent mathematical oracle. CP39 formal freeze unchanged.
