from controller import Controller,require
class Policy(Controller):
 def __init__(self,t,method):
  require(method in ('C','D','T'),'Unknown policy')
  self.method=method
  super().__init__(t,'D' if method=='T' else method)
 def decide(self,s,raw):
  event=super().decide(s,raw)
  opts=self.options(s)
  allowed=[i for i,(why,v) in enumerate(opts) if why is None]
  mathbest=max(allowed,key=lambda i:opts[i][1])
  tied=len(allowed)==2 and opts[0][1]==opts[1][1]
  if self.method=='T' and not tied:
   event['chosen']=mathbest
   event['scores']=[raw[i] if i==mathbest else None for i in range(2)]
  if self.method=='T' and tied:event['scores']=list(raw)
  event.update(bias=[v for why,v in opts],tied=tied,override=event['chosen']!=int(raw[1]>raw[0]),
               priority_only=self.method=='T' and not tied and len(allowed)==2)
  return event
def replay51(t,method,trace):
 p=Policy(t,method);s=''
 require(len(trace)==33,'short trace')
 for e in trace:
  require(p.decide(s,e['raw'])==e,'controller mismatch')
  s+=str(e['chosen'])
 return s
