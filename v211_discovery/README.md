# PSolver V211-D0 engineering candidate
Separate research branch. No primary tasks have been selected or run.
See docs/BOUNDARY.md and docs/PROTOCOL_DRAFT.md. The runnable worker's
only source is strict_source/psolve; historical archives are not on its
import path. Archived foundation lineage is in audit/recovered_source.json
and audit/design_origins.json; audit/ALLOWLIST.json is a static inventory.
Run static check from repository root:
```sh
python v211_discovery/audit/static_audit.py
```
Exposed engineering probes (not discovery tests), after source freeze:
```sh
PYTHONPATH="$PWD/v211_discovery/strict_source" python -B v211_discovery/dev/mechanics.py
```
The prototype is limited to positive closed Boolean claims. No learned
mathematical procedures, no transfer, no restoration of archived knowledge,
and no independent primary evidence. A separate OS isolation and primary
custody plan must pass before any primary run.
