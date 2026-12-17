"""Exact feedback-off natural source/acquired bundle/target certificates."""
import json,sys,time
from pathlib import Path
from tranche48_controls import episode,target,finish,CONFIG
from tranche42_controls import events
from psolve import base_objects as O,residual_unified as U,scoped_proof as C,construction_learning as CL,durable_fragments as DF,terms as T
rows=[]
for relation in ('eq','le'):
    e=episode(relation);a=e.a
    z=target(e,(lambda x:(x+5)+7==46) if relation=='eq' else (lambda x:T.wrap(700)<=(x+10)+5))
    finish(z);assert z.status=='certificate_candidate'
    use=events(z,'proof_transfer_used')[0];receipt=a.unpack(use['receipt'])
    row=dict(relation=relation,source_task=a.pack(e.root_task),source_certificate=a.pack(e.certificate),source_catalogue=a.pack(e.choices.catalogue()),target_task=a.pack(z.root_task),target_certificate=a.pack(z.certificate),receipt=a.pack(receipt),source_acquired=events(e,'proof_fragment_acquired'),consuming_event=use,source_isolated=False,target_isolated=False)
    b=O.Arena();m=U.Meter(10000000,time.monotonic()+60);cat=b.unpack(row['source_catalogue']);CL.verify_catalogue(b,m,cat,64)
    assert C.replay(b,m,b.unpack(row['source_task']),b.unpack(row['source_certificate']))
    t=b.unpack(row['target_task']);r=b.unpack(row['receipt'])
    assert DF.execute(b,m,t,cat,r.args[0]) is r and r.args[2] is b.unpack(row['target_certificate'])
    assert C.replay(b,m,t,r.args[2]);row['fresh_arena_replay_paid']=m.paid
    rows.append(row)
Path(sys.argv[1]).write_text(json.dumps(dict(config=CONFIG,primary_discovery=False,controls=rows),sort_keys=True,separators=(',',':'))+'\n')
print('both exact source and target roots and durable acquisitions replayed')
