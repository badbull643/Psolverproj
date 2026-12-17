from tranche62_controls import PARAM
from tranche53_controls import bounded,finish
from tranche49_controls import arena
from tranche54_controls import train,events
from psolve import construction_learning as CL,occurrence_interfaces as OI,structural_views as SV,scoped_proof as C,terms as T
CFG=dict(PARAM,parameterized_proof_composition=True,structural_views=True,learned_views=True)
a,m=arena();cat=CL.empty(a)
for label,f in [('two',lambda x:x+11==54),('reversed',lambda x:72==x+17),('nested',lambda x:(x+7)*3==90),('rational',lambda x:42/x==7),('rational2',lambda x:T.Node('const',1)/x+T.Node('const',2)/5==T.Node('const',1)/2)]:
 z=bounded(a,m,cat,0,100,f,CFG);before=m.paid
 print(label,'start',flush=True);finish(z,4000)
 print(z.status,m.paid-before,flush=True)
 ev=events(z,'occurrence_used')
 if ev:
  r=a.unpack(ev[0]['receipt']);print('winner',OI.is_view(r.args[1]),[(q.op,a.value(q.args[2]) if q.op=='choice/view' else '') for q in OI.leaves(a,r.args[3].args[0])], 'learned',len(r.args[3].args[-1].args),flush=True)
  if OI.is_view(r.args[1]):print('view',[(q.args[0].args[0].atom,q.args[1].atom) for q in OI.leaves(a,r.args[3].args[0])],flush=True)
 if z.status=='certificate_candidate':
  cat=train(z)
  print('entries',len(z.choices.entries),'acquired',len(SV.acquired(a,m,cat)),flush=True)
