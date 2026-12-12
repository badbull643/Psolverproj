"""Offline validation of the V51 token ZIP."""
import qwen51 as q
from repair51 import symbolic
from offline import assess
def review(path):
 p=q.locked()
 with q.zipfile.ZipFile(path) as z:
  m=q.json.loads(z.read('manifest.json'));records=q.json.loads(z.read('records.json'))
  csvrows=list(q.csv.DictReader(q.io.StringIO(z.read('tokens.csv').decode())))
  checks=q.json.loads(z.read('checks.json'))
 q.require(m['plan']==q.sha(q.canon(p)) and m['weights']==q.WEIGHT and m['backend']==p['backend'],'Manifest')
 q.require([x['request'] for x in records]==p['token'] and len({x['run'] for x in records})==1 and len({x['id'] for x in records})==42,'Run mismatch')
 q.require(len(checks)>0,'Missing startup')
 for r in checks:
  q.require(q.replay51(dict(A=[1,2,4,8,16],b=21),'T',r['canary']['trace']).startswith('10101') and r['logit_delta']<=0.05,'Startup mismatch')
 rows=q.signals(records)
 q.require([{k:'' if v is None else str(v) for k,v in row.items()} for row in rows]==csvrows,'CSV mismatch')
 print('Verified traces and proof trees. Counts before and after repair')
 for group in ('F','S'):
  tasks=[i for i in q.T if i.startswith(group)]
  for arm in 'CDT':
   a=[x for x in rows if x['task'] in tasks and x['arm']==arm]
   print(group,arm,len(a),{k:sum(r[k] or 0 for r in a) for k in ['initial','final','nodes','lifts','ties','other_changes','wall_ns']},'failures',sum(x['status']!='ok' for x in a))
  for arm in 'CD':
   a=[assess(q.T[i],symbolic(q.T[i],arm)) for i in tasks]
   print(group,'engine only',arm,sum(x['initial'] for x in a),sum(x['result']['complete'] for x in a))
  for f in ('initial','final'):
   pairs={(x['task'],x['arm']):x[f] for x in rows}
   print(group,f,'T only / D only',*[sum(pairs[i,a]>pairs[i,b] for i in tasks) for a,b in [('T','D'),('D','T')]])
if __name__=='__main__':review(q.sys.argv[1] if len(q.sys.argv)>1 else 'private_token_v51/TOKEN_RESULTS_V51.zip')
