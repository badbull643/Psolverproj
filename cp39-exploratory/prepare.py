"""Disclosed developer-selected CP39 exploratory preparation, not formal custody."""
import json,sys,hashlib,secrets
from pathlib import Path
root=Path(__file__).resolve().parent
project=root.parent/'v212_self_application'
sys.path.insert(0,str(project/'engineering'))
import candidate_readiness as CR
def lit(term):return dict(schema='psolver-v185',kind='evaluate',parameters={},term=term)
def row(role,term):return dict(role=role,mission=lit(term))
cold=[
 ("19*43-29==788",True,"817-29=788"),
 ("exists(x, integers(), x*x==289)",True,"x=17"),
 ("exists(x, integers(), exists(y, integers(), (x+y==31) and (2*x-y==8)))",True,"x=13, y=18")]
tasks=[
 ('train',"exists(x, integers(), x+37==92)",True,"x=55"),
 ('train',"exists(x, integers(), 19*x==437)",True,"x=23"),
 ('train',"exists(x, integers(), (x+23)*17==1547)",True,"x=68"),
 ('validate',"exists(x, integers(), 29*(11+x)==1479)",True,"x=40"),
 ('transfer',"exists(x, integers(), 331==17*x+8)",True,"x=19"),
 ('transfer',"exists(x, integers(), 31*((x+9)*13)==25792)",True,"x=55"),
 ('transfer',"exists(x, integers(), (x-14)*23==1657)",False,"1657=23*72+1; left side a multiple of 23 for integer x.")]
plan=dict(schema='psolver-discovery-input-1',cold=[lit(t) for t,_,_ in cold],curriculum=dict(schema='psolver-v212-curriculum',branch_paid_cap=4_000_000,branch_steps=6000,tasks=[row(r,t) for r,t,_,_ in tasks]))
refs=dict(schema='cp39-exploratory-references-1',nonce=secrets.token_hex(32),cold=[dict(truth=y,justification=j) for _,y,j in cold],curriculum=[dict(truth=y,justification=j) for _,_,y,j in tasks])
f=CR.read(project/'protocol'/'CP35_CANDIDATE.json')
common=dict(syntax_cost=1,frontier_states=2400,checkpoint_every=1000,construction_learning=True,goal_construction=True,construction_composition=True)
cold_cfg=dict(f['cold_config'],**common,paid_cap=4_000_000,wall_seconds=60)
curr_cfg=dict(f['curriculum_config'],**common,paid_cap=55_000_000,wall_seconds=300)
configs={'cold':cold_cfg,'curriculum':curr_cfg}
CR.save(root/'plan.json',plan);CR.save(root/'references.json',refs);CR.save(root/'configurations.json',configs)
cases=root/'cases';cases.mkdir(exist_ok=False)
rows=[]
for name,data,mode in [(f'cold-{i+1:02}',d,'cold') for i,d in enumerate(plan['cold'])]+[('curriculum',plan['curriculum'],'curriculum')]:
 inp=root/'stage-input.json';cfg=root/'stage-config.json'
 CR.save(inp,data);CR.save(cfg,configs[mode])
 manifest=CR.prepare(cases/name,inp,cfg,mode=mode)
 rows.append(dict(case=name,stage_sha256=manifest))
 inp.unlink();cfg.unlink()
files=CR.source_inventory(CR.SOURCE);source=CR.sha(CR.canonical(files))
assert source=='b72652f22549039624f5f7bce168256990333cfc8ed72f95fa4b38acad7b7b79',source
comm=dict(schema='cp39-exploratory-commitment-1',engine_commit='b59700ae693099a0c925955be4b364f3194ac4f1',exploratory_only=True,independent_custody=False,os_isolation_verified=False,primary_discovery=False,source_sha256=source,source_files=files,plan_sha256=CR.sha((root/'plan.json').read_bytes()),reference_sha256=CR.sha((root/'references.json').read_bytes()),configurations_sha256=CR.sha((root/'configurations.json').read_bytes()),curriculum_worker_options=['--no-portfolio-experiments'],cases=rows,replay_limits=f['verifier'],notes='Developer-selected unseen-to-engine literal claims, actual proof checked externally; no external feedback during search. Outer portfolio/economic experiment wrapper disabled prospectively for runtime, all engine structural switches enabled except archived full-path experiment width 0.')
comm['runner_sha256']=CR.sha((root/'run.py').read_bytes())
comm['replay_sha256']=CR.sha((root/'replay.py').read_bytes())
CR.save(root/'commitment.json',comm)
print('Pre-execution commitment',CR.sha((root/'commitment.json').read_bytes()))
