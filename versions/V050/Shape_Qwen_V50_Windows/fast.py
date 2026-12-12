"""Standalone token-only diagnostic. Distinct run directory, no prose or grading."""
import qwen50 as q
from qwen50 import argparse,sys,Path,now,read,write,require,T,sha,canon,platform,secrets,csv,zipfile
from controller import replay
from verify import verify
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--gpu',type=int,default=-1);ap.add_argument('--model')
 a=ap.parse_args();p=q.locked();d=Path('token_only_v50');d.mkdir(exist_ok=True)
 cfg=dict(plan=sha(canon(p)),gpu=a.gpu,backend=p['backend'],weights=p['weights'],python=platform.python_version(),format='token-only')
 mf=d/'manifest.json'
 if mf.exists():require(read(mf)==cfg,'Settings changed')
 else:write(mf,cfg)
 jobs=[x for x in p['schedule'] if x['arm']!='F']
 rows=[];m=None
 for i,req in enumerate(jobs):
  arm=req['arm'];t=T[req['task']];path=d/('step%02d.json'%i)
  if path.exists():
   require(m is None,'Gap in token log');r=read(path)
   require(r['request']==req and r['config']==cfg,'Request changed')
  else:
   if m is None:
    tick=now();m,lib=q.get_model(a,p);test=q.preflight(m,lib,p);test['setup_ns']=now()-tick
    write(d/('startup_'+secrets.token_hex(6)+'.json'),test)
   tick=now();start=m.forward
   r=dict(request=req,config=cfg,trace=[],policy_ns=0)
   try:
    layout=q.layout(m,t,arm);r['encode_ns']=now()-tick
    q.digits(m,lib,t,arm,layout,r)
    s=replay(t,arm,r['trace']);r['objective']=verify(t,s)
    r['status']='ok'
   except Exception as e:
    r.update(status='failed',error=type(e).__name__);print('Failed:',e)
   r.update(forward=m.forward-start,wall_ns=now()-tick)
   write(path,r)
   print(i+1,'/',len(jobs),r['status'],flush=True)
   if r['status']=='failed':print('Failure retained. Resolve error before resuming.');return 2
  if r['status']=='ok':
   obj=verify(t,replay(t,arm,r['trace']))
   require(obj==r['objective'],'Certificate mismatch')
   if arm in 'HCD':require(obj['feasible'] and obj['rows_ok'],'Hard constraint violation')
  else:require(r['status']=='failed','Unknown status')
  rows.append(r)
 export(d,rows)
def export(d,rows):
 fields='task arm status feasible weight rows_ok bound certificate forced forced_changes soft_changes forward policy_ns wall_ns'.split()
 with (d/'tokens.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for r in rows:
   tr=r['trace'];x={k:r[k] for k in ['status','forward','policy_ns','wall_ns']}
   x.update(task=r['request']['task'],arm=r['request']['arm'],forced=sum(e['forced'] for e in tr),
            forced_changes=sum(e['forced'] and e['override'] for e in tr),soft_changes=sum(not e['forced'] and e['override'] for e in tr))
   x.update(r.get('objective',{}));w.writerow(x)
 with zipfile.ZipFile(d/'TOKEN_RESULTS_V50.zip','w',zipfile.ZIP_DEFLATED) as z:
  for f in [d/'manifest.json',d/'tokens.csv',*sorted(d.glob('startup_*.json'))]:z.write(f,f.name)
  z.writestr('traces.json',canon(rows))
 print('Done. Send token_only_v50/TOKEN_RESULTS_V50.zip. No written proofs were requested.')
if __name__=='__main__':
 try:sys.exit(main())
 except Exception as e:print('Stopped:',type(e).__name__,e);sys.exit(1)
