import json,collections
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
def match(v,r):
 if type(r) is bool:return type(v) is bool and v==r
 if v is None or type(v) is bool:return False
 if type(r) is int:
  try:return Fraction(str(v))==r
  except Exception:return False
 return str(v).replace(' ','')==str(r).replace(' ','')
def summary(rows):
 return dict(n=len(rows),interpreted=sum(x['interpretation'] in ('parsed','provided') for x in rows),exact=sum(x['exact'] for x in rows),certified=sum(x['certified'] for x in rows),incorrect_exact=sum(x['incorrect_exact'] for x in rows),statuses=dict(collections.Counter(x['status'] for x in rows)),exact_search_routes=dict(collections.Counter(x['search_route'] for x in rows if x['certified'] and x['search_exact'])),wall=round(sum(x['wall'] for x in rows),3),cpu=round(sum(x['cpu'] for x in rows),3))
def main():
 fresh=json.loads((ROOT/'references_fresh.json').read_text());arch=json.loads((ROOT/'references_archived.json').read_text())
 rows=[]
 for co,case,mode,budget,file in json.loads((ROOT/'jobs.json').read_text()):
  base=ROOT/'results'/co/case/mode
  z=json.loads((base/'answer.json').read_text()) if (base/'answer.json').exists() else {}
  proc=json.loads((base/'process.json').read_text())
  ref=fresh[co][case] if co in fresh else arch[co.split('_')[1]][case]['answer']
  s=z.get('evidence_status') or proc['status'];a=z.get('answer');sr=z.get('search_route',{});nr=z.get('native_route',{})
  rows.append(dict(cohort=co,case=case,mode=mode,interpretation=z.get('interpretation'),status=s,answer=a,candidate=z.get('candidate'),interval=z.get('interval'),reference=ref,exact=match(a,ref) and s in ('certified_exact','legacy_exact_claim'),certified=match(a,ref) and s=='certified_exact',incorrect_exact=s in ('certified_exact','legacy_exact_claim') and not match(a,ref),search_exact=sr.get('verified',{}).get('exact',False),search_route=sr.get('route'),native_route=nr.get('route'),search_reason=sr.get('reason'),parse_error=z.get('parse_error'),wall=proc['elapsed'],cpu=proc['cpu_user']+proc['cpu_system']))
 ag={}
 for co in dict.fromkeys(x['cohort'] for x in rows):
  for mode in dict.fromkeys(x['mode'] for x in rows if x['cohort']==co):
   y=[x for x in rows if x['cohort']==co and x['mode']==mode];ag[co+'/'+mode]=summary(y)
 for name in ('formal','original'):
  ag[name+'/full']=summary([x for x in rows if x['cohort'].startswith(name)])
 for mode in ('full','search'):
  ag['new_statements/'+mode]=summary([x for x in rows if x['cohort'] in ('controlled','prose') and x['mode']==mode])
 for k,v in ag.items():print(k,v)
 for x in rows:
  if x['incorrect_exact']:print('WRONG',x)
 (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=ag,rows=rows),indent=1)+'\n')
if __name__=='__main__':main()
