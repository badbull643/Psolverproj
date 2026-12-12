"""V49 development pilot. All model calls are local. No model emulation."""
from pathlib import Path
import argparse,csv,hashlib,io,json,os,platform,secrets,sys,time,zipfile
from math49 import tasks,statement,schedule,prompt,sha,canon
ROOT=Path(__file__).resolve().parent
WEIGHT='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730'
CONFIG=dict(seed=4901,temperature=0.0,max_tokens=1280,stop=['<|im_end|>','<|im_start|>'])
def require(ok,msg):
 if not ok:raise ValueError(msg)
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(2**22),b''):h.update(x)
 return h.hexdigest()
def source(p):return sha((ROOT/p).read_text(encoding='utf8').encode())
def plan():
 return dict(version='49.1',weights=WEIGHT,backend='0.3.4',context=4096,batch=256,config=CONFIG,
     schedule=schedule(),tasks=list(tasks()),files={p:source(p) for p in ['qwen49.py','math49.py','audit.py','RUBRIC.md']})
def locked():
 p=plan();require(p==json.loads((ROOT/'LOCK.json').read_text()),'Plan or code changed. Extract a clean kit.');return p
def locate(path):
 if path:return Path(path).expanduser()
 if os.getenv('QWEN_GGUF'):return Path(os.environ['QWEN_GGUF'])
 b=Path(os.getenv('OLLAMA_MODELS') or Path.home()/'.ollama'/'models')
 m=b/'manifests'/'registry.ollama.ai'/'library'/'qwen2.5'/'7b'
 require(m.is_file(),'No original qwen2.5:7b manifest. Set QWEN_GGUF to the existing model file.')
 d=next(x['digest'] for x in json.loads(m.read_text())['layers'] if x['mediaType']=='application/vnd.ollama.image.model')
 return b/'blobs'/d.replace(':','-')
def write(p,data):
 tmp=p.with_suffix('.tmp');tmp.write_bytes(canon(data));os.replace(tmp,p)
def read(p):return json.loads(p.read_bytes())
def get_model(a,p):
 path=locate(a.model)
 print('Checking local model bytes ...',flush=True)
 require(filehash(path)==WEIGHT,'Different weights. Original V7 model required. No inference started.')
 import llama_cpp as lib
 require(lib.__version__==p['backend'],'Use the original llama-cpp-python 0.3.4 environment.')
 if a.gpu and hasattr(lib,'llama_supports_gpu_offload'):require(lib.llama_supports_gpu_offload(),'GPU unavailable. Use --gpu 0 in a separate folder for CPU.')
 model=lib.Llama(model_path=str(path),n_ctx=p['context'],n_batch=p['batch'],n_gpu_layers=a.gpu,verbose=False)
 require([model.tokenize(str(i).encode(),add_bos=False,special=False) for i in range(8)]==[[i] for i in range(15,23)],'V7 digit IDs differ')
 for token in [b'<|im_start|>',b'<|im_end|>']:
  require(len(model.tokenize(token,add_bos=False,special=True))==1,'Chat delimiter unavailable')
 return model,lib
def prepare(model,p):
 batch=[];ts={t['id']:t for t in tasks()}
 for row in p['schedule']:
  t=time.perf_counter_ns();s=prompt(ts[row['task']],row['arm']);u=time.perf_counter_ns()
  require(sha(s.encode())==row['sha'],'Changed prompt')
  ids=model.tokenize(s.encode(),add_bos=False,special=True)
  require(len(ids)+CONFIG['max_tokens']<4096,'Context overflow. No truncation.')
  batch.append((ids,u-t,time.perf_counter_ns()-u))
 return batch
def infer(model,ids):
 model.reset()
 res=model.create_completion(prompt=list(ids),**CONFIG)
 c=res['choices'][0];u=res['usage']
 require(u['prompt_tokens']==len(ids) and 0<=u['completion_tokens']<=CONFIG['max_tokens'],'Token budget mismatch')
 return dict(text=c['text'],finish=c['finish_reason'],tokens=u['completion_tokens'])
def metadata(p,a):
 return dict(plan=sha(canon(p)),gpu=a.gpu,python=platform.python_version(),platform=platform.platform(),
             weights=WEIGHT,backend=p['backend'],hardware=a.hardware)
def loadrun(d,p):
 meta=read(d/'private.json')
 require(meta['config']['plan']==sha(canon(p)),'Plan differs')
 ids=meta['ids'];require(len(set(ids))==len(ids)==len(p['schedule']),'Bad anonymous IDs')
 rows=[]
 for i,(key,req) in enumerate(zip(ids,p['schedule'])):
  f=d/(key+'.json')
  if not f.exists():continue
  x=read(f);require(i==len(rows) and x['id']==key and x['request']==req and x['run']==meta['run'],'Missing row or schedule mismatch')
  rows.append(x)
 return meta,rows
def run(a,p,d):
 started=time.perf_counter_ns()
 model,lib=get_model(a,p);batch=prepare(model,p)
 setup=time.perf_counter_ns()-started
 print('Weights and all 18 token budgets verified. Setup seconds',setup/1e9)
 if a.command=='check':return
 cfg=metadata(p,a)
 if d.exists():
  meta,rows=loadrun(d,p);require(cfg==meta['config'],'Run settings changed. Use original environment.')
 else:
  d.mkdir(parents=True);rows=[]
  meta=dict(config=cfg,ids=[secrets.token_hex(8) for _ in batch],run=secrets.token_hex(12))
  write(d/'private.json',meta)
 if len(rows)==len(batch):return export(d,p)
 for i in range(len(rows),len(batch)):
  ids,build,tok=batch[i];key=meta['ids'][i]
  r=dict(id=key,run=meta['run'],request=p['schedule'][i],prompt_tokens=len(ids),build_ns=build,tokenize_ns=tok,setup_ns=setup if i==len(rows) else 0)
  start=time.perf_counter_ns()
  try:
   answer=infer(model,ids)
   r.update(answer,status='ok' if answer['text'].strip() else 'empty')
  except Exception as e:
   r.update(status='failed',error=type(e).__name__,text='',tokens=None,finish=None)
   print('Request failed:',type(e).__name__,str(e)[:200])
  r['wall_ns']=time.perf_counter_ns()-start
  write(d/(key+'.json'),r);print(i+1,'/',len(batch),r['status'],flush=True)
  if r['status']=='failed':
   print('Stopped. Failed attempt retained. Resolve the error before resuming.')
   return 2
 export(d,p)
def export(d,p):
 _,rows=loadrun(d,p);require(len(rows)==18,'Incomplete run. Resume it first.')
 ts={t['id']:statement(t) for t in p['tasks']}
 buf=io.StringIO();w=csv.writer(buf);w.writerow(['id','complete','notes'])
 with zipfile.ZipFile(d/'BLIND.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('RUBRIC.md',(ROOT/'RUBRIC.md').read_bytes())
  for x in sorted(rows,key=lambda x:x['id']):
   key=x['id'];z.writestr(key+'.txt',ts[x['request']['task']]+'\n\nRESPONSE\n'+(x['text'] or '[No answer]'))
   w.writerow([key,'',''])
  z.writestr('grades.csv',buf.getvalue())
 print('Share only BLIND.zip with a grader. Retain the private folder locally.')
def analyse(d,p,path):
 _,rows=loadrun(d,p);require(len(rows)==18,'Incomplete')
 with open(path,encoding='utf-8-sig',newline='') as f:g=list(csv.DictReader(f))
 labels={x['id']:x['complete'].strip() for x in g}
 require(len(g)==18 and set(labels)=={x['id'] for x in rows} and set(labels.values())<={'0','1'},'Need one binary grade per anonymous ID')
 scores={}
 with open(d/'paired.csv','w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(['task','arm','id','complete','status','finish','input_tokens','output_tokens','model_ns','build_ns','tokenize_ns','setup_ns'])
  for x in rows:
   r=x['request'];v=int(labels[x['id']]);require(x['status']=='ok' or not v,'Missing answer cannot pass')
   scores.setdefault(r['task'],{})[r['arm']]=v
   w.writerow([r['task'],r['arm'],x['id'],v]+[x[k] for k in ('status','finish','prompt_tokens','tokens','wall_ns','build_ns','tokenize_ns','setup_ns')])
 summary={a:sum(x[a] for x in scores.values()) for a in ['minimal','conventional','structural']}
 summary.update(structural_only=sum(x['structural']>x['conventional'] for x in scores.values()),conventional_only=sum(x['structural']<x['conventional'] for x in scores.values()))
 print('Development pilot only. Complete out of six, then paired differences',summary)
 write(d/'summary.json',summary)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['audit','check','run','export','analyse'])
 ap.add_argument('--model');ap.add_argument('--gpu',type=int,default=-1);ap.add_argument('--folder',default='private_run')
 ap.add_argument('--hardware',default=os.getenv('QWEN_HARDWARE','unspecified'));ap.add_argument('--grades',default='grades.csv')
 a=ap.parse_args();p=locked();d=Path(a.folder)
 if a.command=='audit':
  if not __debug__:raise ValueError('Enable Python assertions')
  from audit import audit
  audit();print('Offline audit passed. No model loaded.');return
 if a.command=='export':return export(d,p)
 if a.command=='analyse':return analyse(d,p,a.grades)
 return run(a,p,d)
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:print('Stopped:',e);sys.exit(1)
