"""Local Qwen V50. Raw digit logits, deterministic intervention and a separate prose grade."""
from pathlib import Path
from time import perf_counter_ns as now
import hashlib,csv,io,json,os,platform,secrets,sys,zipfile,argparse
from math49 import sha,canon,Random,statement
from cases import cases
from controller import ARMS,SCALE,Controller,prompt,separator,END,require,replay
from verify import verify
ROOT=Path(__file__).resolve().parent
T={t['id']:t for t in cases()}
WEIGHT='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730'
CONFIG=dict(seed=4901,temperature=0.0,stop=['<|im_end|>','<|im_start|>'])
def plan():
 agenda=[]
 for t in T.values():
  for arm in ARMS:
   agenda.append(dict(task=t['id'],arm=arm,sha=sha(prompt(t,arm).encode())))
 Random(500072).shuffle(agenda)
 names='qwen50.py fast.py controller.py verify.py audit.py math49.py cases.py RUBRIC.md'.split()
 return dict(version='50.1',schedule=agenda,tasks=list(T.values()),weights=WEIGHT,backend='0.3.4',context=4096,batch=256,
   config=CONFIG,limit=1280,scale=SCALE,files={n:sha((ROOT/n).read_text(encoding='utf8').encode()) for n in names})
def write(p,data):
 tmp=p.with_suffix('.tmp')
 with tmp.open('wb') as f:f.write(canon(data));f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def read(p):return json.loads(p.read_bytes())
def locked():
 p=plan();require(p==read(ROOT/'LOCK.json') and p['tasks']==read(ROOT/'cases.json'),'Changed lock or code. Extract a clean kit.')
 return p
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
 a=tokenize(m,prompt(t,arm))
 extra={} if arm=='F' else {j:tokenize(m,separator(j)) for j in range(33) if separator(j)}
 end=[] if arm=='F' else tokenize(m,END)
 require(len(a)+sum(map(len,extra.values()))+len(end)+1280<4096,'Context overflow')
 return a,extra,end
def digits(m,lib,t,arm,layout_data,r):
 ids,sep,end=layout_data;ids=ids.copy()
 r['initial_tokens']=len(ids)
 if arm=='F':return ids
 tick=now();ctrl=Controller(t,arm);r['policy_ns']=now()-tick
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
 for a in p['schedule']:layout(m,T[a['task']],a['arm'])
 # Non-study canary. Identity rows with alternately forced values.
 t=dict(id='check',A=[1,2,4,8,16],b=21)
 r={'trace':[]};data=layout(m,t,'D')
 ids=digits(m,lib,t,'D',data,r);s=replay(t,'D',r['trace'])
 require(verify(t,s)['feasible'] and s[:5]=='10101','Bad forced assignment')
 m.reset();m.eval(data[0][:-1]);m.eval(data[0][-1:])
 ptr=lib.llama_get_logits_ith(m.ctx,-1);require(bool(ptr),'No replay logits')
 delta=max(abs(float(ptr[15+i])-r['trace'][0]['raw'][i]) for i in range(2))
 require(delta<=0.05,'Reset logit mismatch')
 print('Canary first five digits',s[:5],'/ 10101. Reset difference',delta)
 for x in r['trace'][:5]:
  print('Prefix',x['prefix'] or '(start)','raw',x['raw'],'allowed scores',x['scores'],'chosen',x['chosen'])
 return dict(logit_delta=delta,canary=r,forward=m.forward)
def attempt(m,lib,req,r):
 t=T[req['task']];arm=req['arm']
 tick=now();data=layout(m,t,arm);r['encode_ns']=now()-tick
 first=m.forward;tick=now()
 ids=digits(m,lib,t,arm,data,r)
 r['digit_ns']=now()-tick;r['digit_forward']=m.forward-first
 r['handoff_tokens']=len(ids);r['handoff_sha']=sha(canon(ids))
 tick=now();s=replay(t,arm,r['trace'])
 r['objective']=verify(t,s) if s else None
 if arm in 'HCD':require(r['objective']['feasible'] and r['objective']['rows_ok'],'Invalid controlled draft')
 r['verify_ns']=now()-tick
 # Fresh context containing the exact committed token IDs, no answer key or repair.
 m.reset();tick=now();first=m.forward
 res=m.create_completion(prompt=ids.copy(),max_tokens=1280-len(s),**CONFIG)
 r['prose_ns']=now()-tick;r['prose_forward']=m.forward-first
 c=res['choices'][0];u=res['usage']
 require(u['prompt_tokens']==len(ids) and 0<=u['completion_tokens']<=1280-len(s),'Token accounting mismatch')
 r.update(text=c['text'],tokens=u['completion_tokens'],finish=c['finish_reason'],status='ok' if c['text'].strip() else 'empty')
def checked(x):
 a=x['request'];arm=a['arm'];t=T[a['task']]
 require(x['status'] in ['ok','failed','empty'],'Bad status')
 if x['status']=='failed':
  require(not x['text'],'Failed row has prose')
  return None
 s=replay(t,arm,x['trace'])
 obj=verify(t,s) if s else None
 require(obj==x['objective'] and x['tokens']+len(s)<=1280,'Replay mismatch')
 require((x['status']=='ok')==bool(x['text'].strip()),'Text mismatch')
 return obj
def loadrun(d,p):
 meta=read(d/'private.json')
 require(meta['config']['plan']==sha(canon(p)),'Plan differs')
 ids=meta['ids'];require(len(set(ids))==len(ids)==len(p['schedule']),'Bad IDs')
 rows=[]
 for i,(key,req) in enumerate(zip(ids,p['schedule'])):
  f=d/(key+'.json')
  if not f.exists():continue
  x=read(f)
  require(i==len(rows) and x['id']==key and x['request']==req and x['run']==meta['run'],'Gap or wrong row')
  checked(x);rows.append(x)
 return meta,rows
def run(a,p,d):
 cfg=dict(plan=sha(canon(p)),gpu=a.gpu,python=platform.python_version(),platform=platform.platform(),hardware=a.hardware,weights=WEIGHT,backend=p['backend'])
 rows=[]
 if a.command=='run' and d.exists():
  meta,rows=loadrun(d,p);require(cfg==meta['config'],'Settings changed')
  if len(rows)==len(p['schedule']):return export(d,p)
 started=now();model,lib=get_model(a,p)
 check=preflight(model,lib,p);check['setup_ns']=now()-started
 print('Live check passed. All prompt lengths fit. Setup seconds',check['setup_ns']/1e9,flush=True)
 if a.command=='check':return
 if not d.exists():
  d.mkdir(parents=True)
  meta=dict(config=cfg,ids=[secrets.token_hex(8) for _ in p['schedule']],run=secrets.token_hex(12))
  write(d/'private.json',meta)
 write(d/('startup_'+secrets.token_hex(6)+'.json'),check)
 for i in range(len(rows),len(p['schedule'])):
  key=meta['ids'][i];req=p['schedule'][i]
  r=dict(id=key,run=meta['run'],request=req,trace=[],policy_ns=0)
  tick=now();fwd=model.forward
  try:attempt(model,lib,req,r)
  except Exception as e:
   r.update(status='failed',error=type(e).__name__,text='',finish=None,tokens=None)
   print('Failed request:',type(e).__name__,str(e)[:200])
  r.update(wall_ns=now()-tick,forward=model.forward-fwd)
  write(d/(key+'.json'),r);print(i+1,'of',len(p['schedule']),r['status'],flush=True)
  if r['status']=='failed':
   print('Failure saved. Resolve error before resuming.');return 2
 export(d,p)
def export(d,p):
 _,rows=loadrun(d,p);require(len(rows)==len(p['schedule']),'Incomplete. Resume run.')
 b=io.StringIO();w=csv.writer(b);w.writerow(['id','complete','notes'])
 with zipfile.ZipFile(d/'BLIND_V50.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('RUBRIC.md',(ROOT/'RUBRIC.md').read_bytes())
  for r in sorted(rows,key=lambda x:x['id']):
   key=r['id'];t=T[r['request']['task']]
   z.writestr(key+'.txt',statement(t)+'\n\nRESPONSE\n'+(r['text'] or '[No answer]'))
   w.writerow([key,'',''])
  z.writestr('grades.csv',b.getvalue())
 print('Send only private_v50/BLIND_V50.zip for blind proof grading. Keep the private records.')
def table(rows,grades):
 out=[]
 for x in rows:
  obj=checked(x);r=x['request'];tr=x['trace']
  row=dict(task=r['task'],arm=r['arm'],id=x['id'],proof=grades[x['id']],status=x['status'],finish=x['finish'])
  for k in ['feasible','weight','rows_ok','bound','certificate']:row[k]=obj[k] if obj else None
  row.update(digits=len(tr),forced=sum(y['forced'] for y in tr),
    forced_changes=sum(y['forced'] and y['override'] for y in tr),
    soft_changes=sum(not y['forced'] and y['override'] for y in tr))
  for k in ['tokens','initial_tokens','handoff_tokens','digit_forward','prose_forward','forward','encode_ns','digit_ns','policy_ns','verify_ns','prose_ns','wall_ns']:row[k]=x.get(k)
  out.append(row)
 return out
def summary(rows):
 result={}
 for cohort in ('P','N'):
  R=[x for x in rows if x['task'][0]==cohort];d={}
  for arm in ARMS:
   q=[x for x in R if x['arm']==arm]
   d[arm]={k:sum(x[k] or 0 for x in q) for k in ('proof','digits','forced','forced_changes','soft_changes','tokens','forward','wall_ns','policy_ns')}
   d[arm].update(cases=len(q),failed=sum(x['status']!='ok' for x in q),limit=sum(x['finish']=='length' for x in q))
   if arm!='F':
    for k in ['feasible','rows_ok','certificate']:d[arm][k]=sum(bool(x[k]) for x in q)
  for field in ('certificate','proof'):
   vals={(x['task'],x['arm']):bool(x[field]) for x in R}
   d[field+'_D_vs_C']={a+'_only':sum(vals[t,a] and not vals[t,b] for t in T if t[0]==cohort) for a,b in [('D','C'),('C','D')]}
  result[cohort]=d
 return result
def analyse(d,p,path):
 meta,rows=loadrun(d,p);require(len(rows)==len(p['schedule']),'Incomplete')
 with open(path,encoding='utf-8-sig',newline='') as f:g=list(csv.DictReader(f))
 labels={x['id']:x['complete'].strip() for x in g}
 require(len(g)==len(rows) and set(labels)==set(meta['ids']) and set(labels.values())<={'0','1'},'One binary grade required per ID')
 require(all(x['status']=='ok' or labels[x['id']]=='0' for x in rows),'Missing response cannot pass')
 out=table(rows,{k:int(v) for k,v in labels.items()});stats=summary(out)
 with (d/'paired.csv').open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
 write(d/'summary.json',stats)
 with zipfile.ZipFile(d/'RESULTS_V50.zip','w',zipfile.ZIP_DEFLATED) as z:
  for n in ('paired.csv','summary.json'):z.write(d/n,n)
  z.writestr('grades.csv',Path(path).read_bytes())
  z.writestr('records.json',canon(rows))
  z.writestr('manifest.json',canon({k:v for k,v in meta['config'].items() if k not in ('platform','hardware')}))
  z.writestr('checks.json',canon([read(f) for f in sorted(d.glob('startup_*.json'))]))
 print('Retest P and new N',[(g,s['certificate_D_vs_C'],s['proof_D_vs_C']) for g,s in stats.items()])
 print('Saved RESULTS_V50.zip with unblinded responses and traces.')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['audit','check','run','export','analyse'])
 ap.add_argument('--model');ap.add_argument('--gpu',type=int,default=-1);ap.add_argument('--folder',default='private_v50')
 ap.add_argument('--hardware',default=os.getenv('QWEN_HARDWARE','unspecified'));ap.add_argument('--grades',default='grades.csv')
 a=ap.parse_args();p=locked();d=Path(a.folder)
 if a.command=='audit':
  from audit import audit
  audit();print('Offline checks passed. No model used.');return
 if a.command=='export':return export(d,p)
 if a.command=='analyse':return analyse(d,p,a.grades)
 return run(a,p,d)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:print('Stopped:',type(e).__name__,e);sys.exit(1)
