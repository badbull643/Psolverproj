"""Reproduce the uploaded V51 analysis, using Python 3.12 without -O."""
import json,zipfile,tempfile,sys,hashlib,csv,io,collections,functools,itertools,math
from pathlib import Path
if not __debug__:raise ValueError('Enable assertions')
root=Path(__file__).resolve().parent
data=root/'TOKEN_RESULTS_V51.zip'
kit=root/'Shape_Qwen_V51_Windows.zip'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(data)=='94f3d3124b1ce44b026e34f585eb920c184c740b3d0b2cdf52264e760b8dbd03'
assert digest(kit)=='f59a1cda9ff9e6c288054f8b1f6d7aaf6f8d929144da6af041f2f82e634b7a2d'
def save(records,name,d):
 path=Path(d,name)
 with path.open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
 final=root/name
 if final.exists():assert final.read_bytes()==path.read_bytes(),name
 else:final.write_bytes(path.read_bytes())
def enumeration(t):
 rows=[({i for i in range(8) if v>>i&1},t['b']>>j&1) for j,v in enumerate(t['A'])]
 matches=[x for x in map(''.join,itertools.product('01',repeat=8)) if all(sum(int(x[i]) for i in I)%2==b for I,b in rows)]
 assert len(matches)==8
 odd={}
 for key in map(''.join,itertools.product('01',repeat=5)):
  I=set();y=0
  for c,(J,b) in zip(key,rows):
   if c=='1':I^=J;y^=b
  if y:odd[key]=I
 assert len(odd)==16
 @functools.cache
 def continuations(used,n):
  if n==0:return 0
  return max([0]+[1+continuations(used|I,n-1) for I in odd.values() if not used&I])
 def possible(pre):
  if len(pre)<8:
   return {b:min([x.count('1') for x in matches if x.startswith(pre+b)],default=None) for b in '01'}
  masks=pre[8:];whole,partial=divmod(len(masks),5);used=frozenset();count=0
  for i in range(whole):
   mask=masks[5*i:5*i+5]
   if mask!='00000':
    assert not used&odd[mask];used|=odd[mask];count+=1
   else:assert not any(not used&I for I in odd.values())
  fits={mask:I for mask,I in odd.items() if not used&I} or {'00000':set()}
  return {b:max([count+int(bool(I))+continuations(used|I,4-whole) for m,I in fits.items() if m.startswith(masks[whole*5:]+b)],default=None) for b in '01'}
 return matches,continuations(frozenset(),5),possible
with tempfile.TemporaryDirectory(dir=root) as d:
 with zipfile.ZipFile(kit) as z:
  assert not z.testzip();z.extractall(d)
 sys.path.insert(0,d)
 import review_tokens,qwen51 as q
 from repair51 import symbolic
 from offline import assess
 review_tokens.review(data)
 with zipfile.ZipFile(data) as z:
  assert not z.testzip()
  R=json.loads(z.read('records.json'));checks=json.loads(z.read('checks.json'))
  q.save_csv(Path(d,'tokens.csv'),q.signals(R));assert Path(d,'tokens.csv').read_bytes()==z.read('tokens.csv')
  print('Manifest',z.read('manifest.json').decode())
 print('Setup',[(x['setup_ns']/1e9,x['forward'],x['logit_delta']) for x in checks])
 assert all(r['status']=='ok' for r in R)
 obs={};deltas=[];details=[];outcomes=[];lookup={};traces={}
 ties=json.loads((root/'ties.json').read_bytes())
 bench={v['task']['id']:v for v in json.loads((root/'benchmark.json').read_bytes())}
 for r in sorted(R,key=lambda x:(x['request']['task'],x['request']['arm'])):
  req=r['request'];i=req['task'];a=req['arm'];t=q.T[i];s=r['audit']['result'];draft=s['draft'];changes=[]
  matches,ceiling,possible=enumeration(t);opt=min(x.count('1') for x in matches)
  assert s['witness'] in matches and s['upper']==s['lower']==opt and s['complete'] and not s['aborted']
  assert s['nodes']<=32 and draft[:8] in matches and bench[i]['opt']==opt and bench[i]['ceiling']==ceiling
  v=q.verify(t,draft);b=v['bound'];w=v['weight']
  assert b==sum(draft[j:j+5]!='00000' for j in range(8,33,5))
  if a=='T':assert list(ties[i]['counts'])==[str((w,b,v['certificate'],s['complete']))]
  assert r['forward']>=r['initial_tokens']+33
  traces[i,a]=r['trace']
  for j,e in enumerate(r['trace']):
   pre=e['prefix'];assert pre==draft[:j];chosen=e['chosen'];key=(req['sha'],pre)
   if key in obs:deltas.extend(abs(x-y) for x,y in zip(e['raw'],obs[key]))
   obs[key]=e['raw']
   bounds=possible(pre)
   assert [bounds[x] is None for x in '01']==[bool(y) for y in e['excluded']]
   assert e['forced']==(None in bounds.values())
   goal=opt if j<8 else ceiling
   lost=goal in bounds.values() and bounds[str(chosen)]!=goal
   if lost:changes.append(j+1)
   raw=int(e['raw'][1]>e['raw'][0]);assert e['override']==(raw!=chosen)
   strict=not (e['forced'] or e['tied'])
   against=strict and e['bias'][chosen]<max(e['bias'])
   details.append(dict(task=i,arm=a,index=j+1,part='assignment' if j<8 else 'proof',prefix=pre,chosen=chosen,raw_choice=raw,
    logit1_minus_0=e['raw'][1]-e['raw'][0],score1_minus_0=e['bias'][1]-e['bias'][0],
    forced=int(e['forced']),tie=int(e['tied']),strict=int(strict),changed=int(e['override']),against=int(against),
    best_if_0=bounds['0'],best_if_1=bounds['1'],lost=int(lost)))
  base='C' if a=='C' else 'D';sd=symbolic(t,base);ref=assess(t,sd)
  assert ref['result']==bench[i]['records']['solo'+base]['result']
  assert (not changes)==(w==opt and b==ceiling)
  ans=dict(task=i,arm=a,opt=opt,ceiling=ceiling,assignment=draft[:8],cost=w,masks=draft[8:],proof_bound=b,
    initial=int(w==b),symbolic_initial=int(ref['initial']),same_assignment=int(sd[:8]==draft[:8]),same_draft=int(sd==draft),
    lost_at=','.join(map(str,changes)),witness=s['witness'],replaced=int(draft[:8]!=s['witness']),raised=int(bool(s['trees'])),nodes=s['nodes'],final=int(s['complete']))
  lookup[i,a]=ans;outcomes.append(ans)
 save(details,'decisions.csv',d);save(outcomes,'outcomes.csv',d)
 print('Repeated logit values / max difference',len(deltas),max(deltas),'unique prefixes',len(obs))
 print('Counts',len(R),len(details))
 for group in ['F','S','all']:
  for a in 'CDT':
   rows=[x for x in outcomes if x['arm']==a and (group=='all' or x['task'][0]==group)]
   print(group,a,{k:sum(x[k] for x in rows) for k in ['initial','symbolic_initial','same_assignment','same_draft','replaced','raised','nodes','final']},'cost exact',sum(x['cost']==x['opt'] for x in rows),'bound tight',sum(x['proof_bound']==x['opt'] for x in rows),'neural gain/loss',[[x['task'] for x in rows if x['initial']-x['symbolic_initial']==n] for n in (1,-1)])
   for part in ['assignment','proof']:
    xs=[x for x in details if x['part']==part and x['arm']==a and (group=='all' or x['task'][0]==group)]
    print(' ',part,{k:sum(x[k] for x in xs) for k in ['forced','tie','strict','changed','against','lost']},'forced changes',sum(x['changed']*x['forced'] for x in xs),'tie 1',sum(x['chosen']*x['tie'] for x in xs))
  for a,b in ('TD','DC','TC'):
   diff=[i for i in q.T if (group=='all' or i.startswith(group)) and lookup[i,a]['initial']!=lookup[i,b]['initial']]
   print('Paired',group,a,b,[[i for i in diff if lookup[i,u]['initial']] for u in [a,b]])
 for x in details:
  if x['lost'] or x['against']:print('Decision',*x.values())
 for a in 'CDT':
  xs=[r for r in R if r['request']['arm']==a]
  print('Costs',a,{k:sum(r.get(k,r['audit'].get(k)) for r in xs) for k in ['initial_tokens','forward','wall_ns','digit_ns','policy_ns','search_ns','check_ns','replay_ns','encode_ns']})
 print('Total attempts ns',sum(r['wall_ns'] for r in R),'forwards',sum(r['forward'] for r in R))
 for i in q.T:
  j=next((j for j,(x,y) in enumerate(zip(traces[i,'T'],traces[i,'D'])) if x['chosen']!=y['chosen']),None)
  if j!=None:
   print('First D/T divergence',i,j+1)
   assert traces[i,'D'][j]['raw']==traces[i,'T'][j]['raw']
 for g in 'FS':
  systems=[t for i,t in q.T.items() if i.startswith(g)]
  sel=[bench[t['id']] for t in systems]
  for t in systems:
   from repair51 import conventional
   assert sorted(conventional(t))==sorted(enumeration(t)[0])
  print('Archived offline times in ns',g,'direct',sum(x['linear_ns']+x['linear_check_ns'] for x in sel))
  for a in 'CD':
   baselines=[x['records']['solo'+a] for x in sel]
   print('Engine',a,'total ns',sum(r['build_ns']+r['search_ns']+r['check_ns'] for r in baselines),'nodes',sum(r['result']['nodes'] for r in baselines))
 print('Ties over the 14',sum(sum(ties[i]['counts'].values()) for i in q.T))
 for a in 'CDT':
  for kind in ['strict','tie']:
   rows=[x for x in details if x['arm']==a and x[kind] and x['best_if_0']!=x['best_if_1']]
   def best(x):return int((x['best_if_0']>x['best_if_1'])==(x['part']=='assignment'))
   print(a,kind,'different attainable objectives',len(rows),'raw best',sum(x['raw_choice']==best(x) for x in rows),'chosen best',sum(x['chosen']==best(x) for x in rows))
 print('Verified.')
