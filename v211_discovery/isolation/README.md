# V211-I1 — proposed isolated engineering environment

D1's mathematical worker is byte-for-byte unchanged. This is a new engineering
envelope, not a new mathematical mechanism or a frozen primary protocol.

Local isolation could not be established: bubblewrap's all-namespace attempt
failed configuring networking; a separate namespace/mount attempt failed
mounting tmpfs; the Landlock ABI query returned ENOSYS. No attempt to relax
the host workspace security policy was made. No local primary run.

The branch-specific workflow is designed for a standard GitHub-hosted
Ubuntu VM and uses a Docker container inside it. The network is disabled
apart from an isolated loopback interface; no host network, PID namespace,
Docker socket, host credentials, repository, old solver or reference corpus
is mounted. The runtime image filesystem is read-only, all Linux
capabilities are dropped, no-new-privileges and the standard Docker seccomp
filter are required, a nonroot numeric UID is used, and memory/CPU/PID bounds
are explicit. Runtime devices and namespace-local /proc and /sys remain
part of the container environment; this is not a claim of formal
noninterference or proof against kernel/container vulnerabilities.

Only a copy of the inventoried strict source and literal engineering
input/config are mounted read-only; only the corresponding output directory
is mounted writable. The isolation probe is a separate trusted external
engineering program; it is not in the strict worker import tree and is not
present in worker inputs. No scorer, reference answers or additional
mathematical procedures are available to the worker. The host checks Docker
inspection data before starting each container; probe failure prevents the
worker from running.

The engineering fixture is deliberately identical to the exposed D1
fixture and cannot be primary evidence. Cold, sliced and resumed worker
runs retain complete results, logs, paused checkpoint and final checkpoints.
The GitHub artifact is temporary (14 days), not the durable primary archive.
The image tag is resolved and logged in this engineering attempt; this
is not a prospective primary runtime freeze. Use the recorded and verified
image digest, exact source/config/input hashes, runner isolation admission
and independent scoring/custody protocol before future primary execution.

Workflow triggers only on pushes changing this envelope on the strict
discovery research branch. It has no write token, no secrets, no primary task
input, and no automatic solver capability promotion. All engineering failure
evidence should be retained; no primary test on failure.

Current status at authoring: launcher and checks reviewed statically only.
Wait for actual hosted execution and artifact inspection before asserting
that the isolation checks passed.

I1 hosted attempt: failed before container creation because Docker requires
explicit rprivate mount propagation for recursively read-only bind mounts.
Evidence ZIP and exact run/status identifiers retained under evidence/.
I2 explicitly requests and checks rprivate for all mounts, pins I1's resolved
image digest, and makes no change to the strict worker or engineering fixture.
