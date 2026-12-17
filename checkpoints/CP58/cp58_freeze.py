import json,sys,shutil,hashlib
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
def rep(n):
    s='x'
    for _ in range(n-1):s=f'({s}+x)'
    return s
forms=[(f'{rep(5)}=={rep(2)}+123','train','0, 100'),
       (f'{rep(6)}+8=={rep(2)}+196','train','0, 100'),
       (f'{rep(7)}=={rep(3)}+212','validate','0, 100'),
       ('((x+x)+(x+x))+8==(x+x)+94','transfer','0, 100'),
       (f'{rep(2)}+196=={rep(6)}+8','transfer','0, 100'),
       ('(x+x)*2==(x+x)+84','transfer','0, 100'),
       (f'{rep(5)}=={rep(2)}+123','transfer','0, 10'),
       ('(x+2)*(x+2)==49','transfer',''),
       (f'{rep(3)}==171','transfer','0, 100')]
tasks=[dict(role=role,mission=dict(kind='evaluate',parameters={},schema='psolver-v185',term=f'exists(x, integers({bounds}), {expr})')) for expr,role,bounds in forms]
input=dict(branch_paid_cap=3000000,branch_steps=4000,schema='psolver-v212-curriculum',tasks=tasks)
cfg=json.load(open('cp57-program/config.json'))
for name,comp,learn in [('cp58-cp57',False,False),('cp58-closure',True,False),('cp58-learned',True,True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    for k,obj in [('input',input),('config',dict(cfg,hypergraph_composition=comp,hypergraph_subprogram_reuse=learn))]:
        (p/f'{k}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+json.load(open(p/'FROZEN_MANIFEST.json'))['identity']['source']+'\n')
    (p/'replay_script.sha256').write_text(hashlib.sha256(Path('cp39-exploratory/replay.py').read_bytes()).hexdigest()+'  replay.py\n')
    (p/'out').mkdir(exist_ok=True)
