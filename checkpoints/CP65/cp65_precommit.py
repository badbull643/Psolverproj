import json,sys
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
base=Path('cp63-proof/input.json');cfg=Path('cp63-proof/config.json')
files=cr.source_inventory(cr.SOURCE)
old=cr.source_inventory(Path('cp64-cp63/stage/source'))
assert cr.sha(cr.canonical(old))==cr.read(Path('CP64_PRECOMMIT.json'))['source']
d=dict(source=cr.sha(cr.canonical(files)),source_files=files,baseline=cr.sha(cr.canonical(old)),baseline_files=old,protocol=cr.sha(Path('v212_self_application/docs/CP65_PROTOCOL.md').read_bytes()),base_input=cr.sha(base.read_bytes()),base_config=cr.sha(cfg.read_bytes()),branch_paid_cap=3000000,branch_steps=4000,arms=['cp65-cp63','cp65-coldview','cp65-learned'])
cr.save(Path('CP65_PRECOMMIT.json'),d)
print(d['source'],d['baseline'])
