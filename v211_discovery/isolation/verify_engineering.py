"""Host-side engineering equivalence checks, not an independent mathematical scorer."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]); cold=json.loads((p/'cold/result.json').read_text()); resumed=json.loads((p/'sliced/result.json').read_text()); paused=json.loads((p/'paused-result.json').read_text())
checks={
    'probe_all_pass':all(json.loads((p/'probe/probe.json').read_text()).values()),
    'cold_replayed':cold['status']=='certified_claim' and cold['verified'],
    'resumed_replayed':resumed['status']=='certified_claim' and resumed['verified'],
    'paused_not_certified':paused['status']=='paused' and not paused['verified'],
    'identical_certificate_and_work':all(cold[k]==resumed[k] for k in ('identity','certificate','paid','counts','search','replay_paid')),
    'identical_explicit_log':(p/'cold/events.jsonl').read_bytes()==(p/'sliced/events.jsonl').read_bytes(),
    'empty_derived_library':cold['search']['derived_library_size']==resumed['search']['derived_library_size']==0,
}
(p/'engineering-checks.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
print(json.dumps(checks,sort_keys=True))
if not all(checks.values()):raise SystemExit(1)
