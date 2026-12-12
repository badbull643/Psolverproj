"""Exercise the runner on fixed unit inputs, with no weights or network access."""
import io,contextlib,tempfile,types
import qwen52 as q,stress
class Tape:
 def __init__(self):self.forward=0;self.ctx=self
 def reset(self):self.n_tokens=0
 def tokenize(self,x,**k):return [b+200 for b in x]
 def detokenize(self,ids):return bytes(i+33 for i in ids)
 def eval(self,x):self.n_tokens+=len(x);self.forward+=len(x)
 def llama_get_logits_ith(self,ctx,pos):
  assert self.n_tokens>0 and pos==-1
  return {15+j:float((self.n_tokens+j)%5) for j in range(5)}
def check():
 def fixture(a,p):
  m=Tape();return m,m
 saved=q.get_model
 try:
  q.get_model=fixture
  for p in [q.locked(),stress.locked()]:
   with tempfile.TemporaryDirectory(dir=q.ROOT) as d,contextlib.redirect_stdout(io.StringIO()):
    folder=q.Path(d)/'unit'
    a=types.SimpleNamespace(command='run',gpu=0)
    assert q.run(a,p,folder)==None
    last=folder/('%03d.json'%(len(p['jobs'])-1));original=last.read_bytes()
    last.unlink()
    assert q.run(a,p,folder)==None
    assert q.load(last)['result']==q.json.loads(original)['result']
    assert q.run(a,p,folder)==None
 finally:q.get_model=saved
 print('Both schedules passed runner and interruption tests. Fixed inputs only.')
if __name__=='__main__':check()
