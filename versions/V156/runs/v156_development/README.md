# V156 cap-set stress protocol

Unchanged V155 core. This is an external development harness, not a new
solver feature. `tests/v156_stress.py` encodes a cardinality maximum and
three ordinary nested finite universals over a subset, with a fourth
coordinate quantifier under distinctness and negation. It uses the same
source term for every dimension. Independent pair-generated supports
and independent exact enumeration never enter the engine's search,
projection or proof. No cap-set-specific operation or name is supplied.

Run from the version root with `PYTHONPATH=.:tests`:

    python tests/v156_stress.py oracle 2
    python tests/v156_stress.py oracle 3
    python tests/v156_stress.py project 2
    python tests/v156_stress.py project 3
    python tests/v156_stress.py project 4
    python tests/v156_stress.py project 5
    python tests/v156_stress.py admission 3
    python tests/v156_stress.py admission 4
    python tests/v156_stress.py admission 5
    python tests/v156_stress.py construction
    timeout 45 python tests/v156_stress.py transfer 3
    timeout 45 python tests/v156_stress.py transfer 4
    python tests/v156_transfer_tasks.py

The actual recorded transfer used the first checkpoint containing the
seven-step program (not a manually selected source-level formula).
Verify the recorded exact program and its actual first checked trial
from construction.json; later checkpoints retain its proof.
The optional supplemental transport-task experiment dispatches that same
recorded program as an ordinary existing task. It does not solve a
representation search at larger dimensions, and it does not automate
selection of a smaller source instance.

The projection optimizer starts with its own generic seeded greedy
incumbent and retains the existing branch-and-bound frontier over
successive node ceilings. Only the measured run has wall-time parity;
wall deadlines may stop at different node counts on other machines.
The original literal predicate checks every incumbent. Full projection
certificate replay checks completeness, whereas candidate transport
checks mutual inclusion using the original certificate checker. The
independent small reference enumerates admissible sets with an
increasing-order DFS (prunes by remaining cardinality and pair
conflicts); dimension 2 is exhaustive all subsets. Dimension 4 has no
independent optimality oracle in this experiment.

Construction wall cutoff is checked between actual complete 128-trial
slices, rather than interrupting a proof or discarding live agendas.
Checkpoint serialization is included in its wall time. Each phase uses
the same task population, arm registries and checked evidence; the
initial phase allows normal pause, subsequent phases force continuation.
The 150-second construction allowance and original task/resource caps
may preempt the planned trial ceilings. Projection and construction
were run concurrently as independent local processes; wall timings
are diagnostic budget measurements, not isolated performance claims.

Historical V155 engine and archives are preserved; verify hashes in
FROZEN_SHA256.txt. `V155_STATUS.md` preserves the immediate prior status.
