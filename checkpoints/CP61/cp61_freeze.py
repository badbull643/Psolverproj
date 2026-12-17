import json,sys,shutil,hashlib
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
data=json.load(open('cp60-cap/input.json'));cfg=json.load(open('cp60-cap/config.json'))
data['tasks'].append({'role':'transfer','mission':{'kind':'evaluate','parameters':{},'schema':'psolver-v185','term':'exists(x, integers(0, 100), ((((x+x)+x)+x)+x)==480-((x+x)+x))'}})
for name,cap,progress in [('cp61-cp60',False,False),('cp61-compose',True,False),('cp61-progress',True,True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    for k,obj in [('input',data),('config',dict(cfg,capability_composition=cap,proof_progress_purchases=progress))]:
        (p/f'{k}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+json.load(open(p/'FROZEN_MANIFEST.json'))['identity']['source']+'\n')
    (p/'replay_script.sha256').write_text(hashlib.sha256(Path('cp39-exploratory/replay.py').read_bytes()).hexdigest()+'  replay.py\n')
    (p/'out').mkdir(exist_ok=True)
