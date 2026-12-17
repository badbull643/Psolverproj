from tranche60_controls import *
from psolve import capability_composition as CC
from psolve import hypergraph_composition as GC
CAP61=dict(CAP,capability_composition=True)
PROGRESS=dict(CAP61,proof_progress_purchases=True)
def mixed(x):return repeat(x,5)==480-repeat(x,3)
def mixed2(x):return repeat(x,6)==420-repeat(x,4)
for cfg in (CAP,CAP61,PROGRESS):
 a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,cfg);cat=train(z);y=bounded(a,m,cat,0,100,second,cfg);cat=train(y)
 print('arm',cfg.get('capability_composition',False),cfg.get('proof_progress_purchases',False),flush=True)
 for fn in (mixed,mixed2):
  start=m.paid;v=bounded(a,m,cat,0,100,fn,cfg);finish(v,4000);cost=m.paid-start
  print('target',v.status,'paid',cost,'expansions',v.expansions,flush=True)
  if v.status=='certificate_candidate':
   try:r=used(v);p=program(a,r);print('winner',r.args[1].args[10].args[0].atom,p.args[0].op,len(CC.calls(p.args[0])),flush=True);resume(v);cat=train(v)
   except Exception as e:print('err',repr(e),flush=True);raise
 if cfg.get('capability_composition'):
  rows,profiles=CC.selection(a,m,cat);print('acquired',[(x.args[0].args[1].op,len(CC.calls(x.args[0].args[1]))) for x in rows],flush=True)
