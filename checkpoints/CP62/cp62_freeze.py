import json,sys,shutil,hashlib,secrets
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
from tranche62_generator import generate
base=json.load(open('cp61-compose/input.json'));cfg=json.load(open('cp61-compose/config.json'))
gen=Path('v212_self_application/engineering/tranche62_generator.py')
files=cr.source_inventory(cr.SOURCE)
pre=dict(source=cr.sha(cr.canonical(files)),source_files=files,generator=cr.sha(gen.read_bytes()),protocol=cr.sha(Path('v212_self_application/docs/CP62_PROTOCOL.md').read_bytes()),base_input=cr.sha(Path('cp61-compose/input.json').read_bytes()),config=cr.sha(Path('cp61-compose/config.json').read_bytes()),branch_paid_cap=base['branch_paid_cap'],branch_steps=base['branch_steps'],arms=['cp62-cp61','cp62-bind'])
cr.save(Path('CP62_PRECOMMIT.json'),pre)
seed=secrets.randbits(128)
data=generate(base,seed)
cr.save(Path('CP62_DRAW.json'),dict(seed=seed,precommit_sha256=cr.sha(Path('CP62_PRECOMMIT.json').read_bytes()),input=data))
for name,pi in [('cp62-cp61',False),('cp62-bind',True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    cr.save(p/'input.json',data);cr.save(p/'config.json',dict(cfg,parameterized_interfaces=pi))
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    assert cr.read(p/'FROZEN_MANIFEST.json')['identity']['source']==pre['source']
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+pre['source']+'\n')
    (p/'out').mkdir()
print(pre['source'], seed)
