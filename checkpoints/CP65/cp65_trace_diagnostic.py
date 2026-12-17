"""Repeat a frozen candidate execution, compare every event, count and checkpoint.
No files written except the final small audit JSON on stdout.
This verifies history-sensitive transport costs and actual ready-queue floor,
not independent mathematical discovery.
"""
import json,sys,time,resource
from pathlib import Path
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'stage'/'source'))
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
        if raw!=row:
            def diff(x,y,path):
                if x==y:return
                if type(x)!=type(y):print(path,'TYPE',type(x),type(y),file=sys.stderr);return
                if isinstance(x,dict):
                    for k in sorted(set(x)|set(y)):
                        if k not in x or k not in y:print(path,k,'missing',file=sys.stderr)
                        else:diff(x[k],y[k],path+'.'+k)
                elif isinstance(x,list):
                    if len(x)!=len(y):print(path,'LEN',len(x),len(y),file=sys.stderr)
                    for i,(a,b) in enumerate(zip(x,y)):
                        if a!=b:diff(a,b,path+'['+str(i)+']')
                else:print(path,str(x)[:200],str(y)[:200],file=sys.stderr)
            print('MISMATCH',n,file=sys.stderr)
            diff(raw['event'],row['event'],'event')
            raise AssertionError((n,raw['event'].get('status'),e.get('status')))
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
print(json.dumps(dict(status='exact_frozen_trace_replayed',events=n,paid=m.paid,log_hash=h,ticks=s.ticks,terminal_state_verified=True,ledger_verified=True),sort_keys=True))
