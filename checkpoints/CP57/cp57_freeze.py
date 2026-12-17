import json,sys,shutil,hashlib
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
def rep(n):
    s='x'
    for _ in range(n-1): s=f'({s}+x)'
    return s
forms=[(f'{rep(5)}=={rep(2)}+123','train','0, 100'),(f'{rep(6)}+8=={rep(2)}+196','train','0, 100'),(f'{rep(7)}=={rep(3)}+212','validate','0, 100'),(f'{rep(6)}==x+205','transfer','0, 100'),(f'{rep(6)}+11=={rep(3)}+170','transfer','0, 100'),(f'{rep(5)}=={rep(2)}+123','transfer','0, 10'),('(x+2)*(x+2)==49','transfer',''),(f'{rep(3)}==171','transfer','0, 100')]
task=[dict(role=role,mission=dict(kind='evaluate',parameters={},schema='psolver-v185',term=f'exists(x, integers({bounds}), {expr})')) for expr,role,bounds in forms]
input=dict(branch_paid_cap=3000000,branch_steps=4000,schema='psolver-v212-curriculum',tasks=task)
cfg=json.load(open('cp56-hyper-batch/config.json'))
for name,program,reuse in [('cp57-cp56',False,False),('cp57-program',True,False),('cp57-interface',True,True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    for k,obj in [('input',input),('config',dict(cfg,hypergraph_programs=program,hypergraph_proof_reuse=reuse))]:
        (p/f'{k}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+json.load(open(p/'FROZEN_MANIFEST.json'))['identity']['source']+'\n')
    (p/'replay_script.sha256').write_text(hashlib.sha256(Path('cp39-exploratory/replay.py').read_bytes()).hexdigest()+'  replay.py\n')
    (p/'out').mkdir(exist_ok=True)
