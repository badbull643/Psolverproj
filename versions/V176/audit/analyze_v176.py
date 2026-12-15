"""Post-run scoring with frozen V175 independent references; no selective omission."""
import json,collections
from pathlib import Path
from score import agree,aggregate
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text()) if p.exists() else {}
def row(co,c,arm,d,ref):
 z=read(d/'answer.json');p=read(d/'process.json');a=z.get('answer');cand=z.get('candidate');status=z.get('evidence_status')
 if not z:status='timeout' if p.get('status')=='external_timeout' else 'crash' if p.get('exit_code') not in (0,None) else 'missing'
 x=a if a is not None else cand;n=z.get('native_route',{});iv=z.get('interval')
 valid=(iv[0]<=ref['answer']<=iv[1]) if iv and type(ref['answer']) is int else None
 return dict(cohort=co,id=c['id'],arm=arm,domain=c['domain'],difficulty=c['difficulty'],status=status,
  exact_answer=a,candidate=cand,raw_value=x,reference=ref['answer'],reference_exact=ref['exact'],
  exact_match=a is not None and agree(a,ref['answer']),wrong_exact=a is not None and not agree(a,ref['answer']),
  raw_match=x is not None and agree(x,ref['answer']),wrong_raw=x is not None and not agree(x,ref['answer']),
  interval=iv,interval_covers_reference=valid,native=n.get('status'),route=n.get('route'),native_reason=n.get('reason'),
  native_paid=n.get('paid'),native_seconds=n.get('worker_elapsed',n.get('elapsed')),legacy_error=z.get('legacy_error'),
  wall=p.get('seconds',0),cpu=p.get('cpu_user',0)+p.get('cpu_system',0),exit_code=p.get('exit_code'),legacy_claim=z.get('legacy_claim'),
  earlier_checkpoint=bool(n.get('earlier_checkpoint')),retained_checkpoint=n.get('route')=='projection_checkpoint',later_timeout=n.get('later_timeout',False),
  how=z.get('how'),evidence_conflict=z.get('evidence_conflict'))
def main():
 refs=read(ROOT/'references.json');cases={co:read(ROOT/'cases'/co/'index.json') for co in ('exposed','fresh')}
 rows=[row(co,c,arm,ROOT/'results'/co/c['id']/arm,refs[co][c['id']]) for co,cs in cases.items() for c in cs for arm in ('V175','V176')]
 ag={}
 for co in ('exposed','fresh','all'):
  ag[co]={}
  for arm in ('V175','V176'):
   subset=[r for r in rows if (co=='all' or r['cohort']==co) and r['arm']==arm];ag[co][arm]=aggregate(subset);ag[co][arm]['routes']=dict(collections.Counter(r['route'] for r in subset));print(co,arm,ag[co][arm])
 for tier in ['difficulty','domain']:
  for k in dict.fromkeys(r[tier] for r in rows):
   print(tier,k,[(arm,sum(r['exact_match'] for r in rows if r[tier]==k and r['arm']==arm),sum(r['raw_match'] for r in rows if r[tier]==k and r['arm']==arm)) for arm in ('V175','V176')])
 a={(r['cohort'],r['id']):r for r in rows if r['arm']=='V175'};b={(r['cohort'],r['id']):r for r in rows if r['arm']=='V176'}
 for k in a:
  x,y=a[k],b[k]
  if x['exact_match']!=y['exact_match'] or x['raw_match']!=y['raw_match'] or y['route']=='projection_checkpoint':
   print(k,'old',x['raw_value'],x['status'],'new',y['raw_value'],y['status'],'ref',y['reference'],'route',y['route'],y['native'],y['native_reason'],'interval',y['interval'],'wall',round(y['wall'],3))
 from ladder import CASES
 mapping={(co,c['id']):c for co,cs in cases.items() for c in cs};ladder=[]
 for co,c in CASES:
  for budget in (30,120):
   r=row(co,mapping[(co,c)],'V175',ROOT/'ladder_cold'/co/c/str(budget),refs[co][c]);r['budget']=budget;ladder.append(r)
 for bgt in (30,120):
  ss=[r for r in ladder if r['budget']==bgt];print('LADDER',bgt,aggregate(ss))
  for r in ss:print(r['cohort'],r['id'],r['status'],r['raw_value'],r['interval'],r['reference'],round(r['wall'],3))
 explicit=read(ROOT/'explicit_compositions.json')
 for r in explicit:
  co,c=r['case'].split('/');r['reference']=refs[co][c]['answer'];r['matches']=agree(r.get('value'),r['reference']);print('EXPLICIT',r['case'],r.get('value'),r['matches'])
 (ROOT/'summary.json').write_text(json.dumps(dict(rows=rows,aggregates=ag,ladder=ladder,explicit=explicit),indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main()
