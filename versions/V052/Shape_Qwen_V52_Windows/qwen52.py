"""Qwen constructive measurement experiment. All inference is local."""
from pathlib import Path
import hashlib,sys,math,csv,json,os,zipfile,argparse,platform,secrets,io
from time import perf_counter_ns as now
from random import Random
from engine import require,grammar,options,decode,explain,exact,check_input
from backend import get_model,WEIGHT,tokenize
import verify
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'private_v52'
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(f):return json.loads(f.read_bytes())
def save(f,x):
 temp=f.with_suffix('.tmp')
 with temp.open('wb') as fp:fp.write(dump(x));fp.flush();os.fsync(fp.fileno())
 os.replace(temp,f)
def select():
 from tasks import draw
 from compare import room
 allrows=list(draw(520026))
 plain=[i for i in range(128) if i%32<4]
 extra=[]
 for i,t in enumerate(allrows):
  if i in plain:continue
  r=room(t['answers'])
  if 0<r['gkeeps']<r['guided']:extra.append(i)
  if len(extra)==8:break
 return [dict(id=allrows[i]['id'],answers=allrows[i]['answers'],group='primary' if i in plain else 'challenge',index=i) for i in plain+extra]
def prompt(A):
 check_input(A)
 rows='\n'.join(format(i,'04b')+' '+''.join(str(j) for j in range(4) if a>>j&1) for i,a in enumerate(A))
 return ('<|im_start|>system\nYou design binary measurements. Output only requested digits.<|im_end|>\n<|im_start|>user\n'
 'A sender sees x0 x1 x2 x3. A receiver must return any one allowed label. Each row shows the input and its allowed labels.\n'+rows+
 '\nChoose as few fixed one-bit measurements as possible, at most four. Inputs with identical measurement results must share at least one allowed label. A decoder is built automatically. Do not repeat a measurement.'
 '\nWrite each measurement as three digits i j k without spaces. For i=j write k=0 to read xi. For i<j, k=0 means XOR, 1 means AND, 2 means OR, 3 means xi AND NOT xj, 4 means xj AND NOT xi. Indices run from 0 to 3. Choose useful measurements. Stop when sufficient.<|im_end|>\n<|im_start|>assistant\n')
def label(j):return ('\n' if j else '')+'Measurement '+str(j+1)+': '
def plan():
 rows=select()
 jobs=[dict(id=x['id'],arm=a,prompt=sha(prompt(x['answers']).encode())) for x in rows for a in ('syntax','obligation')]
 Random(520052).shuffle(jobs)
 files='backend.py engine.py qwen52.py verify.py compare.py tasks.py review.py tests.py'.split()
 return dict(version='52.0',weights=WEIGHT,backend='0.3.4',context=4096,batch=256,rows=rows,jobs=jobs,
   sources={f:sha((ROOT/f).read_text(encoding='utf8').encode()) for f in files})
def locked():
 p=plan();require(p==load(ROOT/'LOCK.json'),'Modified V52 kit. Extract a clean copy.');return p
def task(p,job):
 return next(x for x in p['rows'] if x['id']==job['id'])
def choose(raw,prefix,legal,syntax):
 require(len(raw)==5 and all(math.isfinite(x) for x in raw),'bad logits')
 def eligible(words):return sorted({int(c[len(prefix)]) for c in words if c.startswith(prefix)})
 allowed=eligible(legal);base=eligible(syntax)
 require(allowed and set(allowed)<=set(base),'digit mask')
 best=lambda ids:max(ids,key=lambda j:raw[j])
 j=best(allowed)
 return dict(raw=raw,prefix=prefix,syntax=base,allowed=allowed,chosen=j,forced=len(allowed)==1,changed=j!=best(base),changed_raw=j!=best(range(5)))
def drive(A,arm,stream,trace):
 require(arm in ('syntax','obligation'))
 G=grammar();code=[]
 for step in range(4):
  syntax,_=options(A,G,code,False)
  if not syntax:break
  legal,d=options(A,G,code,True) if arm=='obligation' else (syntax,0)
  s=''
  for j in range(3):
   raw=stream.read(step,j)
   event=choose(raw,s,legal,syntax);event.update(step=step,conflict=d)
   trace.append(event);stream.push(event['chosen']);s+=str(event['chosen'])
  require(s in legal);code.append(s)
 D=decode(A,G,code)
 if D is not None:verify.check(A,'pair',code,D)
 return dict(code=code,decoder=D)
def replay(A,arm,tr):
 class Replay:
  def read(self,i,j):return tr[i*3+j]['raw']
  def push(self,j):pass
 new=[];result=drive(A,arm,Replay(),new)
 require(tr==new,'digit trace mismatch')
 return result
class Live:
 def __init__(self,m,lib,A):
  self.m=m;self.lib=lib;self.nn=0
  self.start=m.forward
  tick=now()
  self.ids=tokenize(m,prompt(A));self.labels=[tokenize(m,label(i)) for i in range(4)]
  require(len(self.ids)+sum(map(len,self.labels))+12<4096,'context overflow')
  self.encode=now()-tick;m.reset()
  self.feed(self.ids)
 def feed(self,ids):
  t=now();self.m.eval(ids);self.nn+=now()-t
  require(self.m.n_tokens==self.m.forward-self.start,'context length mismatch')
 def read(self,i,j):
  if j==0:
   ids=self.labels[i]
   if len(ids)>1:self.feed(ids[:-1])
   self.feed(ids[-1:])
  ptr=self.lib.llama_get_logits_ith(self.m.ctx,-1)
  require(bool(ptr),'No logits')
  return [float(ptr[15+i]) for i in range(5)]
 def push(self,j):self.feed([15+j])
CANARY=[1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2]
def startup(m,lib,p):
 require(m.detokenize([15,16,17,18,19])==b'01234','Wrong digit mapping')
 for r in p['rows']:
  require(len(tokenize(m,prompt(r['answers'])))+sum(len(tokenize(m,label(j))) for j in range(4))+12<4096,'Prompt too long')
 tests=[]
 for _ in range(2):
  trace=[];ans=drive(CANARY,'obligation',Live(m,lib,CANARY),trace)
  require(ans==replay(CANARY,'obligation',trace) and trace,'Canary replay failed');tests.append(trace)
 delta=max(abs(a-b) for a,b in zip(tests[0][0]['raw'],tests[1][0]['raw']))
 require(delta<=.05,'Reset mismatch')
 print('Verified digit IDs, contexts, replay and reset. Difference',delta,flush=True)
 return dict(tests=tests,delta=delta,forward=m.forward)
def validate(p,job,x):
 require(x['job']==job and x['status'] in ('ok','failed'),'job mismatch')
 if x['status']=='failed':
  require('result' not in x and bool(x.get('error')),'failure mismatch');return
 A=task(p,job)['answers']
 require(x['result']==replay(A,job['arm'],x['trace']),'wrong result')
 require(x['forward']==x['initial']+sum(x['labels'][:len(x['result']['code'])])+len(x['trace']),'token accounting')
def prior(d,p,cfg):
 meta=load(d/'run.json')
 require(meta['config']==cfg,'Use original settings to resume')
 saved=[]
 for i,j in enumerate(p['jobs']):
  f=d/('%03d.json'%i)
  if not f.exists():continue
  x=load(f);require(i==len(saved) and x['run']==meta['run'],'gap or mixed run')
  validate(p,j,x);saved.append(x)
 return meta,saved
def export(d,p,cfg):
 meta,rows=prior(d,p,cfg);require(len(rows)==len(p['jobs']),'incomplete')
 path=d/'DISCOVERY_RESULTS_V52.zip'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for n,obj in [('manifest',meta),('records',rows),('checks',[load(f) for f in sorted(d.glob('check_*.json'))])]:
   z.writestr(n+'.json',dump(obj))
 from review import review
 review(path,p)
 print('Send this file:',path)
def run(a,p,d=OUT):
 cfg=dict(plan=sha(dump(p)),python=platform.python_version(),gpu=a.gpu,weights=WEIGHT,backend=p['backend'])
 saved=[]
 if a.command=='run' and d.exists():
  meta,saved=prior(d,p,cfg)
  if len(saved)==len(p['jobs']):return export(d,p,cfg)
 start=now();m,lib=get_model(a,p)
 pre=startup(m,lib,p);pre['setup_ns']=now()-start
 if a.command=='check':return
 if not d.exists():
  d.mkdir();meta=dict(run=secrets.token_hex(12),config=cfg);save(d/'run.json',meta)
 save(d/('check_'+secrets.token_hex(6)+'.json'),pre)
 for i in range(len(saved),len(p['jobs'])):
  job=p['jobs'][i];A=task(p,job)['answers']
  x=dict(run=meta['run'],job=job,trace=[])
  start=now();fwd=m.forward
  try:
   stream=Live(m,lib,A)
   ans=drive(A,job['arm'],stream,x['trace'])
   x.update(result=ans,status='ok',initial=len(stream.ids),labels=list(map(len,stream.labels)),neural_ns=stream.nn,encode_ns=stream.encode)
  except Exception as e:
   x.pop('result',None);x.update(error=type(e).__name__,status='failed');print(type(e).__name__,str(e)[:240])
  x.update(wall_ns=now()-start,forward=m.forward-fwd)
  save(d/('%03d.json'%i),x);print(i+1,'of',len(p['jobs']),x['status'],flush=True)
  if x['status']=='failed':print('Saved as failed. Resolve issue before resuming.');return 2
 export(d,p,cfg)
def custom(a):
 A=load(Path(a.input));check_input(A)
 code,counts=exact(A,a.kind)
 if code is None:print('No code of length at most two in the deeper grammar.');return
 proof=explain(A,code,a.kind)
 verify.check(A,a.kind,code,proof['decoder'])
 ref,n=verify.direct(A,a.kind,len(code));require(len(ref)==len(code))
 print(json.dumps(dict(code=code,certificate=proof,direct_tests=n,statistics=counts),indent=2))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['audit','check','run','solve','review'])
 ap.add_argument('--model');ap.add_argument('--gpu',type=int,default=-1);ap.add_argument('--input');ap.add_argument('--kind',default='pair')
 a=ap.parse_args();p=locked()
 if a.command=='audit':
  from tests import test
  return test(p)
 if a.command=='solve':return custom(a)
 if a.command=='review':
  from review import review
  return review(a.input or OUT/'DISCOVERY_RESULTS_V52.zip',p,True)
 return run(a,p)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:print('Stopped:',type(e).__name__,e);sys.exit(1)
