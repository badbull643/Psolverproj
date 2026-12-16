# Windows host: CP35 isolation preflight

No Windows replacement or change to host security settings is required.
Use a normal Linux guest VM (e.g. Ubuntu in VirtualBox; Debian is another
option); the VM must support the actual Bubblewrap namespace probes.
Suggested initial allocation if available: 4 vCPU, 4–8 GB RAM, 30 GB disk.
The engine's formal cold worker budget is 512 MiB address space, but
Linux, staging, runtime image and logs require further resources.

In the Linux guest, install the normal trusted system tools:

    sudo apt update
    sudo apt install git python3 bubblewrap

If you have not already cloned the repository:

    git clone --depth 1 --branch psolver-v212-cp35-exploratory-math https://github.com/badbull643/Psolverproj.git
    cd Psolverproj

If you already cloned the CP35 freeze branch, from the repository root:

    git fetch --depth 1 origin psolver-v212-cp35-exploratory-math
    git switch --detach FETCH_HEAD

The exploratory branch leaves all strict source and formal tools unchanged.
Then run as your normal Linux user (no sudo):

    python3 cp35-exploratory/host_preflight.py "$HOME/psolver-host-check"

The destination must not already exist. The script verifies the CP35
freeze, copies a minimal reviewed-system-runtime image for the diagnostic,
and runs the existing actual namespace, read-only mount, environment,
network and privileges probe on a trivial disclosed input. It does not run
a discovery mission or materialize independent questions or answers.

Send only the short JSON printed by the script. The detailed system-library
inventory, image and probe files are retained locally; they should not be
committed or sent by default. If the result is blocked, do not bypass the
probe or weaken host protection; report the blocker and use another
suitable guest/host if needed. A passed smoke probe is necessary but not
sufficient for formal certification. The custodian must independently
review the runtime, select never-disclosed claims and seal their references,
then follow the frozen formal protocol.

See v212_self_application/docs/CP35_DISCOVERY_PROTOCOL.md.
