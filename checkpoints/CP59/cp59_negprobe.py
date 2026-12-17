from tranche58_controls import CLOSURE
from tranche57_controls import *
from collections import Counter
for feedback in (False,True):
 a,m=arena();cfg=dict(CLOSURE,hypergraph_economics=True,hypergraph_economic_feedback=feedback)
 z=bounded(a,m,CL.empty(a),0,100,first,cfg);cat=train(z)
 for f,hi in [(first,10),(lambda x:(x+2)*(x+2)==49,100)]:
  sp=OI.space(a,m,bounded(a,m,cat,0,hi,f,cfg).root_task,cat,False,True,True,True,False,True,False,True,feedback)
  cur=OI.initial(a,sp);before=m.paid;obs=Counter()
  for i in range(4096):
   k,cur,o=OI.advance(a,m,cur);obs[o.op]+=1
   if k in ('checked','exhausted'):break
  print(feedback,hi,k,i,m.paid-before,{p:obs[p] for p in ('ec/launch','ec/refused','ec/alias','ec/widen')},flush=True)
