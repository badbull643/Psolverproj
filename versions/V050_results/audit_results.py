"""Run from the results checkpoint with Python 3.12. No model needed."""
import hashlib,zipfile,json,csv,io,sys,tempfile,itertools,collections,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
kit=root/'Shape_Qwen_V50_Windows.zip'
data=root/'TOKEN_RESULTS_V50.zip'
assert hashlib.sha256(data.read_bytes()).hexdigest()=='61d5991e261bcade54e7f2dc9e1b4d5d46ed1c3104365b8ae9cc724c2811013c'
with tempfile.TemporaryDirectory(dir=root) as d:
 with zipfile.ZipFile(kit) as z:
  assert not z.testzip()
  z.extractall(d)
 shutil.copy(root/"summarise_tokens.py",d)
 sys.path.insert(0,d)
 import qwen50 as q
 from controller import Controller,replay
 import fast
 import summarise_tokens
 summarise_tokens.report(data)
 with zipfile.ZipFile(data) as z:
  assert not z.testzip()
  R=json.loads(z.read('traces.json'));m=json.loads(z.read('manifest.json'))
  startup=json.loads(z.read(next(x for x in z.namelist() if x.startswith('startup_'))))
  assert replay(dict(A=[1,2,4,8,16],b=21),'D',startup['canary']['trace']).startswith('10101')
  assert startup['logit_delta']<=0.05
  Path(d,'manifest.json').write_bytes(z.read('manifest.json'))
  with __import__('contextlib').redirect_stdout(io.StringIO()):fast.export(Path(d),R)
  assert Path(d,'tokens.csv').read_bytes()==z.read('tokens.csv')
 print('Forward tokens, attempt seconds, setup seconds, policy seconds',sum(r['forward'] for r in R),sum(r['wall_ns'] for r in R)/1e9,startup['setup_ns']/1e9,sum(r['policy_ns'] for r in R)/1e9)
 tags={};deltas=[];summary=collections.defaultdict(collections.Counter);detail=[]
 for r in R:
  name=r['request']['task'];arm=r['request']['arm'];t=q.T[name]
  rows=[({i for i in range(8) if a>>i&1},t['b']>>j&1) for j,a in enumerate(t['A'])]
  # Direct enumeration, independent of masking, including every lower-proof prefix.
  sol=[format(x,'08b') for x in range(256) if all(sum(int(format(x,'08b')[j]) for j in a)%2==b for a,b in rows)]
  opt=min(s.count('1') for s in sol);best=[s for s in sol if s.count('1')==opt]
  odd={}
  for k in range(32):
   mask=format(k,'05b');a=set();b=0
   for v,(I,y) in zip(mask,rows):
    if v=='1':a^=I;b^=y
   if b:odd[mask]=a
  seq=''.join(str(e['chosen']) for e in r['trace']);assign=seq[:8]
  used=set();count=0;pad=False;ok=True
  for j in range(8,33,5):
   code=seq[j:j+5]
   if code=='00000':pad=True;continue
   if code not in odd or used&odd[code] or pad:ok=False;break
   used.update(odd[code]);count+=1
  w=assign.count('1');cert=ok and assign in sol and count==w
  assert r['objective']==dict(feasible=assign in sol,weight=w,rows_ok=ok,bound=count if ok else None,certificate=cert)
  stats=summary[arm];failure=None;neutral=''
  if arm in 'HCD':
   ctrl=Controller(t,arm)
   for j in range(33):
    opts=ctrl.options(neutral)
    neutral+=str(max((i for i in (0,1) if opts[i][0] is None),key=lambda i:opts[i][1]))
   symbolic=q.verify(t,neutral)['certificate']
   stats['symbolic']+=symbolic;stats['gains']+=cert and not symbolic;stats['losses']+=symbolic and not cert
  else:symbolic=None
  for j,e in enumerate(r['trace']):
   p=e['prefix'];key=(r['request']['sha'],p)
   if key in tags:deltas.extend(abs(a-b) for a,b in zip(tags[key],e['raw']))
   tags[key]=e['raw']
   if arm not in 'HCD':continue
   if j<8:
    valid={int(x[j]) for x in sol if x.startswith(p)}
    if not failure and not any(x.startswith(p+str(e['chosen'])) for x in best):
     failure=j+1
     if arm=='D':print('D first loss',name,failure,e)
   else:
    pos=8+(j-8)//5*5
    taken=set().union(*(odd.get(p[i:i+5],set()) for i in range(8,pos,5)))
    avail=[k for k,v in odd.items() if not v&taken] or ['00000']
    valid={int(k[j-pos]) for k in avail if k.startswith(p[pos:])}
   assert valid=={i for i,x in enumerate(e['excluded']) if x is None}
   ctrlchoice=max(valid,key=lambda i:ctrl.options(p)[i][1])
   side='x' if j<8 else 'proof'
   stats[side+'_force']+=e['forced']
   stats[side+'_hard']+=e['forced'] and e['override']
   stats[side+'_soft']+=not e['forced'] and e['override']
   stats[side+'_different_symbolic']+=ctrlchoice!=e['chosen']
   if len(valid)==2:
    a,b=ctrl.options(p)
    typ='tied' if a[1]==b[1] else 'strict'
    stats[side+'_'+typ]+=1
    stats[side+'_'+typ+'_different']+=ctrlchoice!=e['chosen']
  detail.append(dict(task=name,arm=arm,minimum=opt,assignment=assign,feasible=assign in sol,weight=w,lower=count if ok else '',optimal=assign in best,certificate=cert,first_lost_optimum=failure,model_free_certificate=symbolic,model_free_assignment=neutral[:8],forward=r['forward'],seconds=r['wall_ns']/1e9))
 print('Repeated raw digit scores compared and max delta',len(deltas),max(deltas))
 for a in 'HCD':print(a,dict(summary[a]))
 with (root/'decisions.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(detail[0]));w.writeheader();w.writerows(sorted(detail,key=lambda x:(x['task'],x['arm'])))
 from repair import repair
 for x in detail:
  if x['arm']!='D' or x['certificate']:continue
  name=x['task'];t=q.T[name];v,n,cuts,ns=repair(t,x['lower'],x['assignment'])
  s=replay(t,'D',next(r['trace'] for r in R if r['request']['task']==name and r['request']['arm']=='D'))
  assert q.verify(t,v+s[8:])['certificate']
  print('Post hoc',name,v,n,cuts,ns)
