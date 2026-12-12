"""Replay a quick run from its ZIP. Never calls a model."""
import qwen50 as q
from controller import Controller,require,replay
from verify import verify,oracle
def report(path):
 p=q.locked()
 with q.zipfile.ZipFile(path) as z:
  m=q.json.loads(z.read('manifest.json'));R=q.json.loads(z.read('traces.json'))
 require(m['plan']==q.sha(q.canon(p)) and m['weights']==p['weights'] and m['backend']==p['backend'],'Wrong manifest')
 require([r['request'] for r in R]==[x for x in p['schedule'] if x['arm']!='F'],'Bad schedule')
 print('Cohort arm feasible optimal valid_certificate failed forced changed_by_force changed_by_bias forward_tokens wall_seconds')
 for group in 'PN':
  grade={}
  for arm in 'ABHCD':
   cases=[r for r in R if r['request']['task'][0]==group and r['request']['arm']==arm]
   valid=optimal=cert=failed=forced=hard=soft=0
   for r in cases:
    name=r['request']['task'];t=q.T[name]
    require(r['config']==m,'Mixed runs')
    grade[name,arm]=False
    if r['status']=='failed':failed+=1;continue
    require(r['status']=='ok','Bad status')
    obj=verify(t,replay(t,arm,r['trace']))
    require(obj==r['objective'],'Bad verifier result')
    if arm in 'HCD':require(obj['feasible'] and obj['rows_ok'],'Controller error')
    valid+=obj['feasible'];optimal+=obj['feasible'] and obj['weight']==oracle(t)[1]
    cert+=obj['certificate'];grade[name,arm]=obj['certificate']
    for e in r['trace']:
     forced+=e['forced'];hard+=e['forced'] and e['override'];soft+=not e['forced'] and e['override']
   print(group,arm,valid,optimal,cert,failed,forced,hard,soft,sum(r['forward'] for r in cases),round(sum(r['wall_ns'] for r in cases)/1e9,3))
  print(group,'D only, C only',*[sum(grade[i,a] and not grade[i,b] for i in q.T if i.startswith(group)) for a,b in [('D','C'),('C','D')]])
if __name__=='__main__':report(q.sys.argv[1] if len(q.sys.argv)>1 else 'token_only_v50/TOKEN_RESULTS_V50.zip')
