"""Replay identical frozen execution against compatibility-repaired source.
Use original startup identity to compare original event chain, separately report actual repaired source hash.
No files written except the final small audit JSON on stdout.
This verifies history-sensitive transport costs and actual ready-queue floor,
not independent mathematical discovery.
"""
import json,sys,time,resource
from pathlib import Path
root=Path(sys.argv[1]);sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from psolve import curriculum as CU,worker,residual_unified as U
from psolve.structural_runtime import RuntimeArena
def read(p):return json.loads(p.read_bytes())
data=read(root/'stage'/'input.json');cfg=worker.valid_config(read(root/'stage'/'config.json'));r=read(root/'out'/'result.json');cp=read(root/'out'/'checkpoint.json')
resource.setrlimit(resource.RLIMIT_AS,(cfg['memory_bytes'],cfg['memory_bytes']))
m=U.Meter(cfg['paid_cap'],time.monotonic()+cfg['wall_seconds']);a=RuntimeArena(m);plan=CU.plan(a,data)
s=CU.Curriculum(a,m,cfg,plan,portfolio_experiments=False,economic_experiments=False)
s.emit('curriculum_startup',initial_programs=len(s.catalogue.args[0].args[0].args),
initial_grammar=len(s.catalogue.args[1].args[0].args),initial_receipts=len(s.catalogue.args[2].args),
initial_policy=s.catalogue.args[3].atom,initial_recursive=0,initial_construction_definitions=0,initial_construction_examples=0,identity=r['identity'])
stream=(root/'out'/'events.jsonl').open('rb');n=0;h='0'*64
def flush():
    global n,h
    for e in s.events:
        raw=json.loads(stream.readline());row=dict(index=n,prev=h,event=e);h=worker.digest(row);row['hash']=h
        assert raw==row,(n,raw['event'].get('status'),e.get('status'))
        n+=1
    s.events.clear()
def snapshot():
    flush();old=a.m;a.m=None
    try:return a.pack(s.snapshot())
    finally:a.m=old
snapshot()
while not s.done:
    s.advance();flush()
    if s.ticks%cfg['checkpoint_every']==0:snapshot()
comparison=a.value(s.selection.args[2]);state=snapshot()
assert not stream.read(1) and (n,h)==(r['log_events'],r['log_hash'])
assert state==cp['state'] and m.paid==r['paid'] and dict(m.count)==r['counts'] and s.ticks==r['ticks']
assert worker.digest(comparison)==worker.digest(r['comparison'])
print(json.dumps(dict(status='repaired_source_exact_trace_replayed',frozen_source=r['identity']['source'],repaired_source=worker.source_hash(),events=n,paid=m.paid,log_hash=h,ticks=s.ticks,terminal_state_verified=True,ledger_verified=True),sort_keys=True))
