import json,sys,shutil,secrets
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
from tranche63_generator import generate
base=json.load(open('cp62-bind/input.json'));cfg=json.load(open('cp62-bind/config.json'))
gen=Path('v212_self_application/engineering/tranche63_generator.py')
files=cr.source_inventory(cr.SOURCE)
pre=dict(source=cr.sha(cr.canonical(files)),source_files=files,generator=cr.sha(gen.read_bytes()),generator_dependency=cr.sha(Path('v212_self_application/engineering/tranche62_generator.py').read_bytes()),protocol=cr.sha(Path('v212_self_application/docs/CP63_PROTOCOL.md').read_bytes()),base_input=cr.sha(Path('cp62-bind/input.json').read_bytes()),config=cr.sha(Path('cp62-bind/config.json').read_bytes()),branch_paid_cap=base['branch_paid_cap'],branch_steps=base['branch_steps'],arms=['cp63-cp62','cp63-proof'])
cr.save(Path('CP63_PRECOMMIT.json'),pre)
seed=secrets.randbits(128);data=generate(base,seed)
cr.save(Path('CP63_DRAW.json'),dict(seed=seed,precommit_sha256=cr.sha(Path('CP63_PRECOMMIT.json').read_bytes()),input=data))
for name,pc in [('cp63-cp62',False),('cp63-proof',True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    cr.save(p/'input.json',data);cr.save(p/'config.json',dict(cfg,parameterized_proof_composition=pc))
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    assert cr.read(p/'FROZEN_MANIFEST.json')['identity']['source']==pre['source']
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+pre['source']+'\n')
    (p/'out').mkdir()
print(pre['source'],seed)
