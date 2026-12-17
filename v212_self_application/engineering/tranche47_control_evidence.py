"""Portable evidence for exposed CP46 source and natural CP47 changed-shape control."""
import json,sys,time
from pathlib import Path
from tranche47_controls import source,transfer
from tranche42_controls import events
from psolve import base_objects as O,residual_unified as U,scoped_proof as C,construction_learning as CL,proof_transfer as PT

e=source();z=transfer(e);a=z.a;m=z.m;t=z.root_task
for _ in range(700):
    if z.status!='searching':break
    z.expand()
assert z.status=='certificate_candidate' and events(z,'proof_transfer_used')
use=events(z,'proof_transfer_used')[0];receipt=a.unpack(use['receipt'])
assert receipt.args[2] is z.certificate and C.replay(a,m,t,z.certificate)
cat=z.choices.inherited
data=dict(source_task=a.pack(e.root_task),source_proof=a.pack(e.certificate),source_catalogue=a.pack(cat),target_task=a.pack(t),target_proof=a.pack(z.certificate),transfer_receipt=a.pack(receipt),use=use,primary_discovery=False,
          target_whole_shape_changed=True,source_route_isolated=True,target_route_isolated=False)
b=O.Arena();n=U.Meter(10000000,time.monotonic()+60)
cat=b.unpack(data['source_catalogue']);CL.verify_catalogue(b,n,cat,64)
assert C.replay(b,n,b.unpack(data['source_task']),b.unpack(data['source_proof']))
t=b.unpack(data['target_task']);rec=b.unpack(data['transfer_receipt'])
assert PT.execute(b,n,t,cat,rec.args[0]) is rec and C.replay(b,n,t,b.unpack(data['target_proof']))
data['fresh_arena_replay_paid']=n.paid
Path(sys.argv[1]).write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
print('source and complete changed-shape target proof replayed',n.paid)
