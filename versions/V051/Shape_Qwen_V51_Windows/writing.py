from cases import cases
from math49 import Random,statement,formula,subset,support,check,sha
from controller import number,require
from offline import historical,assess
from repair51 import symbolic

def render(t,code):
 lines=['Candidate assignment in order x1 to x8: '+code[:8]]
 for i in range(8,33,5):
  m=number(code[i:i+5])
  if m:lines.append('Add equations '+subset(m)+' modulo two.')
 return '\n'.join(lines)
def requests():
 historical_d=historical()
 prompts={}
 for t in cases():
  name=t['id'];code=historical_d[name,'D']
  repaired=assess(t,code)['result']
  require(repaired['complete'] and not repaired['trees'],'unexpected historical record')
  reduced=support(t,'conventional');check(t,'conventional',reduced)
  notes={'free':'','linear':'\n'.join('Add equations '+subset(p)+' to obtain '+formula(x,y)+'.' for x,y,p in reduced),
         'hybrid':render(t,code),'repair':render(t,repaired['witness']+code[8:]),'symbolic':render(t,symbolic(t))}
  for method,note in notes.items():
   q=statement(t)
   if note:q+='\nWorking notes to verify before using them:\n'+note
   q+='\nWrite a concise self-contained solution. Compute any sums you use. State all eight bits, check all five equations and exclude every smaller weight. Do not refer to outside notes.'
   s='<|im_start|>system\nYou are a mathematical problem solver. Give a rigorous proof.<|im_end|>\n<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n'
   key=sha(s.encode())
   item=prompts.setdefault((name,key),dict(task=name,sha=key,methods=[],text=s))
   item['methods'].append(method)
 jobs=list(prompts.values())
 Random(510074).shuffle(jobs);return jobs
