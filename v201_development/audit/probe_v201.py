import json,time,os
from pathlib import Path
from psolve import demand_engine as D,demand_program as F,interface_program as I,dependency_engine as V,partition_engine as P,mission_engine as E,reasoning as R,residual_unified as U
root=Path(__file__).resolve().parents[1]
libs=[E.read(root/p) for p in ('control/v187_templates.json','control/v191_library.json','control/v192_library.json','v193_library.json','learned_library.json')]
for name in ['regression_exposed/D5','regression_fresh/D3','v191_fresh/04','v191_fresh/05','v200_fresh/01','v200_fresh/05','v200_fresh/09','v200_fresh/11','v200_fresh/12']:
    d=E.read(root/'cases'/f'{name}.json')
    r=D.solve(d,300000,6,*libs)
    p=root/'results_prefreeze'/name;p.mkdir(parents=True,exist_ok=True);E.dump(p/'answer.json',r)
    print(name,r.get('status'),r.get('answer'),r.get('total_paid'),r.get('demand_stats'),r.get('demand_checked'),flush=True)
