"""Freeze after V5 development; references excluded from solver input."""
import json,hashlib
from pathlib import Path
from v5_freeze import build
ROOT=Path(__file__).parent
# Held-out same-generator scaling, plus fixed small exact controls.
spec=[('L1',28,'pairs',6201,False),('L2',32,'swaps',6202,False),('L3',40,'pairs',6203,False),('L4',48,'swaps',6204,False),('L5',56,'pairs',6205,False),('L6',64,'swaps',6206,False),('L7',32,'pairs',6207,True),('L8',48,'swaps',6208,True)]
# These are new seeds and dimensions, not new mathematical families.
tasks=[];refs=[]
for s in spec:
 t,r=build(*s);tasks.append(t);refs.append(r)
p=dict(version='lazy-v6-1',support_bound=16,node_cap=5000,work_cap=2000000,full_column_cap=15000,tasks=tasks,methods=['small-row','first-row','degree','structural'])
for fn,obj in [('protocol.json',p),('references.json',refs)]:
 (ROOT/fn).write_text(json.dumps(obj,indent=2)+'\n')
(ROOT/'PROTOCOL.sha256').write_text(hashlib.sha256((ROOT/'protocol.json').read_bytes()).hexdigest()+'  protocol.json\n')
