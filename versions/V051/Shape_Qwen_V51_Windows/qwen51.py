"""V51 local runner. Never calls network services."""
from pathlib import Path
from time import perf_counter_ns as now
import argparse,csv,hashlib,io,json,os,platform,secrets,sys,zipfile
from math49 import statement,sha,canon,Random
from controller import prompt,separator,END,require
from policy51 import Policy,replay51
from verify import verify
from offline import assess,historical
from tasks51 import tasks
from cases import cases
from writing import requests
from proofcheck import check
ROOT=Path(__file__).resolve().parent
T={x['id']:x for x in tasks()}
OLD={x['id']:x for x in cases()}
WEIGHT='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730'
CONFIG=dict(seed=4901,temperature=0.0,stop=['<|im_end|>','<|im_start|>'])
def write(p,data):
 tmp=p.with_suffix('.tmp')
 with tmp.open('wb') as f:f.write(canon(data));f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def read(p):return json.loads(p.read_bytes())
def locate(path):
 if path:return Path(path).expanduser()
 if os.getenv('QWEN_GGUF'):return Path(os.environ['QWEN_GGUF'])
 b=Path(os.getenv('OLLAMA_MODELS') or Path.home()/'.ollama'/'models')
 m=b/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b'
 require(m.is_file(),'No original qwen2.5:7b manifest. Set QWEN_GGUF to the existing model file.')
 d=next(x['digest'] for x in json.loads(m.read_text())['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
 return b/'blobs'/d.replace(':','-')
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(2**22),b''):h.update(x)
 return h.hexdigest()
def get_model(a,p):
 path=locate(a.model)
 print('Checking local model bytes ...',flush=True)
 require(filehash(path)==WEIGHT,'Different weights. Original V7 model required. No inference started.')
 import llama_cpp as lib
 require(lib.__version__==p['backend'],'Use the original llama-cpp-python 0.3.4 environment.')
 if a.gpu and hasattr(lib,'llama_supports_gpu_offload'):require(lib.llama_supports_gpu_offload(),'GPU unavailable. Use --gpu 0 in a separate folder for CPU.')
 class Meter(lib.Llama):
  forward=0
  def eval(self,tokens):
   result=super().eval(tokens);self.forward+=len(tokens);return result
 model=Meter(model_path=str(path),n_ctx=p['context'],n_batch=p['batch'],n_gpu_layers=a.gpu,verbose=False)
 require([model.tokenize(str(i).encode(),add_bos=False,special=False) for i in range(8)]==[[i] for i in range(15,23)],'V7 digit IDs differ')
 for token in [b'<|im_start|>',b'<|im_end|>']:
  require(len(model.tokenize(token,add_bos=False,special=True))==1,'Chat delimiter unavailable')
 return model,lib
def tokenize(m,s):return m.tokenize(s.encode('utf8'),add_bos=False,special=True)
def layout(m,t,arm):
 a=tokenize(m,prompt(t,'D' if arm=='T' else arm))
 extra={} if arm=='F' else {j:tokenize(m,separator(j)) for j in range(33) if separator(j)}
 end=[] if arm=='F' else tokenize(m,END)
 require(len(a)+sum(map(len,extra.values()))+len(end)+1280<4096,'Context overflow')
 return a,extra,end
def digits(m,lib,t,arm,layout_data,r):
 ids,sep,end=layout_data;ids=ids.copy()
 r['initial_tokens']=len(ids)
 if arm=='F':return ids
 tick=now();ctrl=Policy(t,arm);r['policy_ns']=now()-tick
 m.reset()
 m.eval(ids[:-1]);m.eval(ids[-1:])
 s=''
 for j in range(33):
  if j in sep:
   ids.extend(sep[j]);m.eval(sep[j])
  require(m.n_tokens==len(ids),'Prefix length mismatch')
  ptr=lib.llama_get_logits_ith(m.ctx,-1)
  require(bool(ptr),'Missing next-token logits')
  raw=[float(ptr[15]),float(ptr[16])]
  tick=now();step=ctrl.decide(s,raw);r['policy_ns']+=now()-tick
  r['trace'].append(step)
  digit=step['chosen'];s+=str(digit)
  token=15+digit
  ids.append(token);m.eval([token])
 require(m.n_tokens==len(ids),'Final digit missing')
 return ids+end
def preflight(m,lib,p):
 require(m.detokenize([15,16,16,15])==b'0110','Digit concatenation mismatch')
 for a in p['token']:layout(m,T[a['task']],a['arm'])
 # Non-study canary. Identity rows with alternately forced values.
 t=dict(id='check',A=[1,2,4,8,16],b=21)
 r={'trace':[]};data=layout(m,t,'T')
 ids=digits(m,lib,t,'T',data,r);s=replay51(t,'T',r['trace'])
 require(verify(t,s)['feasible'] and s[:5]=='10101','Bad forced assignment')
 m.reset();m.eval(data[0][:-1]);m.eval(data[0][-1:])
 ptr=lib.llama_get_logits_ith(m.ctx,-1);require(bool(ptr),'No replay logits')
 delta=max(abs(float(ptr[15+i])-r['trace'][0]['raw'][i]) for i in range(2))
 require(delta<=0.05,'Reset logit mismatch')
 print('Canary first five digits',s[:5],'/ 10101. Reset difference',delta)
 for x in r['trace'][:5]:
  print('Prefix',x['prefix'] or '(start)','raw',x['raw'],'allowed scores',x['scores'],'chosen',x['chosen'])
 return dict(logit_delta=delta,canary=r,forward=m.forward)
def plan():
 agenda=[dict(task=i,arm=a,sha=sha(prompt(t,'D' if a=='T' else a).encode())) for i,t in T.items() for a in 'CDT']
 Random(510072).shuffle(agenda)
 names='qwen51.py writing.py policy51.py repair51.py controller.py verify.py proofcheck.py offline.py math49.py cases.py tasks51.py RUBRIC.md'.split()
 return dict(version='51.1',token=agenda,proof=[{k:v for k,v in j.items() if k!='text'} for j in requests()],
  weights=WEIGHT,backend='0.3.4',context=4096,batch=256,config=CONFIG,limit=1280,
  sources={n:sha((ROOT/n).read_text(encoding='utf8').encode()) for n in names})
def locked():
 p=plan()
 require(list(T.values())==read(ROOT/'tasks.json') and p==read(ROOT/'LOCK.json'),'Plan/code mismatch. Use an unmodified V51 kit.')
 return p
def validate(x,mode):
 r=x['request']
 if x['status']=='failed':
  require(not x.get('text'),'Failed record with response');return
 if mode=='token':
  t=T[r['task']];s=replay51(t,r['arm'],x['trace']);v=x['audit']
  require(x['status']=='ok' and v['result']['draft']==s and v['initial']==verify(t,s)['certificate'],'Draft mismatch')
  check(t,v['result'])
  require(assess(t,s)['result']==v['result'],'Repair replay mismatch')
 else:
  require(x['status'] in ('ok','empty') and (x['status']=='ok')==bool(x['text'].strip()) and 0<=x['tokens']<=1280,'Prose mismatch')
def loadrun(d,p,mode):
 meta=read(d/'private.json');jobs=p[mode]
 require(meta['mode']==mode and meta['config']['plan']==sha(canon(p)),'Wrong folder or plan')
 ids=meta['ids'];require(len(set(ids))==len(ids)==len(jobs),'IDs')
 rows=[]
 for i,(key,req) in enumerate(zip(ids,jobs)):
  f=d/(key+'.json')
  if not f.exists():continue
  x=read(f)
  require(i==len(rows) and x['id']==key and x['request']==req and x['run']==meta['run'],'Gap or request mismatch')
  validate(x,mode);rows.append(x)
 return meta,rows
def attempt(m,lib,req,x,mode,proofs):
 if mode=='token':
  a=req['arm'];t=T[req['task']]
  tick=now();data=layout(m,t,a);x['encode_ns']=now()-tick
  tick=now();digits(m,lib,t,a,data,x);x['digit_ns']=now()-tick
  tick=now();s=replay51(t,a,x['trace']);x['replay_ns']=now()-tick
  x['audit']=assess(t,s);x['status']='ok'
 else:
  tick=now();ids=tokenize(m,proofs[req['sha']]);x['encode_ns']=now()-tick
  require(len(ids)+1280<4096,'Prompt too long')
  m.reset();tick=now()
  res=m.create_completion(prompt=list(ids),max_tokens=1280,**CONFIG)
  x['prose_ns']=now()-tick;c=res['choices'][0];u=res['usage']
  require(u['prompt_tokens']==len(ids) and 0<=u['completion_tokens']<=1280,'Token count mismatch')
  x.update(text=c['text'],initial_tokens=len(ids),tokens=u['completion_tokens'],finish=c['finish_reason'],status='ok' if c['text'].strip() else 'empty')
def run(a,p,d,mode):
 jobs=p[mode]
 cfg=dict(plan=sha(canon(p)),gpu=a.gpu,python=platform.python_version(),backend=p['backend'],weights=WEIGHT,hardware=os.getenv('QWEN_HARDWARE','unspecified'))
 rows=[]
 if a.command!='check' and d.exists():
  meta,rows=loadrun(d,p,mode);require(meta['config']==cfg,'Changed settings')
  if len(rows)==len(jobs):return export(d,p,mode)
 tick=now();m,lib=get_model(a,p)
 pre=preflight(m,lib,p)
 start=now();proofs={j['sha']:j['text'] for j in requests()}
 for txt in proofs.values():require(len(tokenize(m,txt))+1280<4096,'Proof does not fit')
 pre['prepare_proofs_ns']=now()-start;pre['setup_ns']=now()-tick
 print('Model check and all context checks passed.',flush=True)
 if a.command=='check':return
 if not d.exists():
  d.mkdir(parents=True);meta=dict(config=cfg,ids=[secrets.token_hex(8) for _ in jobs],run=secrets.token_hex(12),mode=mode)
  write(d/'private.json',meta)
 write(d/('startup_'+secrets.token_hex(6)+'.json'),pre)
 for i in range(len(rows),len(jobs)):
  key=meta['ids'][i];req=jobs[i];x=dict(id=key,run=meta['run'],request=req,trace=[])
  start=now();fwd=m.forward
  try:attempt(m,lib,req,x,mode,proofs)
  except Exception as e:
   x.update(status='failed',error=type(e).__name__,text='',tokens=None)
   print('Error',type(e).__name__,str(e)[:250])
  x.update(wall_ns=now()-start,forward=m.forward-fwd)
  write(d/(key+'.json'),x);print(i+1,'of',len(jobs),x['status'],flush=True)
  if x['status']=='failed':
   print('Failed attempt saved. Resolve the error before resuming.');return 2
 export(d,p,mode)
def bundle(d,meta,rows,name,extras):
 with zipfile.ZipFile(d/name,'w',zipfile.ZIP_DEFLATED) as z:
  for f in extras:z.write(f,Path(f).name)
  z.writestr('records.json',canon(rows))
  z.writestr('manifest.json',canon({k:v for k,v in meta['config'].items() if k!='hardware'}))
  z.writestr('checks.json',canon([read(f) for f in sorted(d.glob('startup_*.json'))]))
 print('Saved',d/name)
def save_csv(path,rows):
 with path.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def signals(rows):
 out=[]
 for x in rows:
  validate(x,'token')
  e=x['request'];tr=x['trace'];v=x.get('audit',{}) if x['status']=='ok' else {};r=v.get('result',{})
  out.append(dict(task=e['task'],arm=e['arm'],status=x['status'],initial=int(v.get('initial',False)),final=int(r.get('complete',False)),nodes=r.get('nodes'),cutoff=r.get('aborted'),
   cost_before=r['draft'][:8].count('1') if r else None,lower_before=verify(T[e['task']],r['draft'])['bound'] if r else None,
   cost_after=r.get('upper'),lower_after=r.get('lower'),lifts=len(r.get('trees',[])),
   forced=sum(y['forced'] for y in tr),ties=sum(y['tied'] for y in tr),priority=sum(y['priority_only'] for y in tr),
   forced_changes=sum(y['override'] and y['forced'] for y in tr),other_changes=sum(y['override'] and not y['forced'] for y in tr),
   forward=x['forward'],wall_ns=x['wall_ns'],policy_ns=x.get('policy_ns'),search_ns=v.get('search_ns'),check_ns=v.get('check_ns')))
 return out
def export(d,p,mode):
 meta,rows=loadrun(d,p,mode);require(len(rows)==len(p[mode]),'Incomplete run')
 if mode=='token':
  out=signals(rows);save_csv(d/'tokens.csv',out)
  return bundle(d,meta,rows,'TOKEN_RESULTS_V51.zip',[d/'tokens.csv'])
 buf=io.StringIO();w=csv.writer(buf);w.writerow(['id','complete','notes'])
 with zipfile.ZipFile(d/'BLIND_V51.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('RUBRIC.md',(ROOT/'RUBRIC.md').read_bytes())
  for x in sorted(rows,key=lambda x:x['id']):
   k=x['id'];t=OLD[x['request']['task']]
   z.writestr(k+'.txt',statement(t)+'\n\nRESPONSE\n'+(x['text'] or '[No answer]'))
   w.writerow([k,'',''])
  z.writestr('grades.csv',buf.getvalue())
 print('Share only',d/'BLIND_V51.zip','with the grader.')
def analyse(d,p,path):
 meta,rows=loadrun(d,p,'proof');require(len(rows)==len(p['proof']),'Incomplete')
 with open(path,encoding='utf-8-sig',newline='') as f:g=list(csv.DictReader(f))
 grades={x['id']:x['complete'].strip() for x in g}
 require(len(g)==len(rows) and set(grades)==set(meta['ids']) and set(grades.values())<={'0','1'},'Need one binary grade per ID')
 out=[]
 for x in rows:
  i=x['id'];v=int(grades[i]);require(not v or x['status']=='ok','Empty response cannot pass')
  for a in x['request']['methods']:
   out.append(dict(task=x['request']['task'],method=a,id=i,complete=v,shared=len(x['request']['methods']),status=x['status'],
     finish=x.get('finish'),input_tokens=x.get('initial_tokens'),tokens=x.get('tokens'),wall_ns=x['wall_ns']))
 save_csv(d/'paired.csv',out)
 stats={'unique_calls':len(rows),'wall_ns':sum(x['wall_ns'] for x in rows)}
 for g in 'PN':
  tasks=[i for i in OLD if i[0]==g];v={(r['task'],r['method']):r['complete'] for r in out}
  stats[g]={a:sum(v[i,a] for i in tasks) for a in ('free','linear','hybrid','repair','symbolic')}
  for a,b in [('repair','hybrid'),('repair','symbolic'),('symbolic','linear')]:
   stats[g][a+'_vs_'+b]=[sum(v[i,u]>v[i,w] for i in tasks) for u,w in [(a,b),(b,a)]]
 print(stats);write(d/'summary.json',stats)
 clean=d/'frozen_grades.csv';clean.write_bytes(Path(path).read_bytes())
 bundle(d,meta,rows,'PROOF_RESULTS_V51.zip',[clean,d/'summary.json',d/'paired.csv'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['audit','check','token','proof','analyse'])
 ap.add_argument('--model');ap.add_argument('--gpu',type=int,default=-1);ap.add_argument('--grades',default='grades.csv')
 a=ap.parse_args();p=locked()
 if a.command=='audit':
  from tests51 import audit
  return audit()
 mode='proof' if a.command in ('analyse','proof') else 'token'
 d=ROOT/('private_'+mode+'_v51')
 if a.command=='analyse':return analyse(d,p,a.grades)
 return run(a,p,d,mode)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:print('Stopped:',type(e).__name__,e);sys.exit(1)
