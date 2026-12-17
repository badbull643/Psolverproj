"""Exposed post-run diagnostic only, not a frozen benchmark arm."""
import json,time,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,curriculum as CU,occurrence_interfaces as OI,cold_runtime as CR,scoped_proof as C,residual_unified as U
A=O.Arena();M=U.Meter(10000000,time.monotonic()+30)
state=A.unpack(json.load(open(root/'out'/'checkpoint.json'))['state'])
branch=state.args[3].args[13];task=branch.args[0].args[1];cat=CU.choice_catalogue(A,branch.args[6])
s=OI.initial(A,OI.space(A,M,task,cat,True))
# Only the local rehearsal limit changes, in this process. The exact
# original claim and inherited catalogue are recovered from frozen outputs.
CR.MAX_TRIAL=96
for i in range(4096):
    kind,out,obs=OI.advance(A,M,s)
    if kind=='checked':
        assert C.replay(A,M,task,out.args[2])
        print('checked',i+1,'slices; paid',M.paid,'witness',A.to_term(out.args[3].args[1]));break
    if kind=='exhausted':print('exhausted',i+1);break
    s=out
else:print('bounded')
