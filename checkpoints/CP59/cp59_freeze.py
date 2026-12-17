import json,sys,shutil,hashlib
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
input=json.load(open('cp58-cp57/input.json'));cfg=json.load(open('cp58-closure/config.json'))
for name,econ,feedback in [('cp59-cp58',False,False),('cp59-widen',True,False),('cp59-feedback',True,True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    for k,obj in [('input',input),('config',dict(cfg,hypergraph_economics=econ,hypergraph_economic_feedback=feedback))]:
        (p/f'{k}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+json.load(open(p/'FROZEN_MANIFEST.json'))['identity']['source']+'\n')
    (p/'replay_script.sha256').write_text(hashlib.sha256(Path('cp39-exploratory/replay.py').read_bytes()).hexdigest()+'  replay.py\n')
    (p/'out').mkdir(exist_ok=True)
