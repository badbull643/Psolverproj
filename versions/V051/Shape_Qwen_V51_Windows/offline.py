import json,zipfile,hashlib
from pathlib import Path
from controller import replay,require
from cases import cases
from repair51 import symbolic,repair,conventional
from proofcheck import check
from verify import verify,sat
from time import perf_counter_ns as now
ROOT=Path(__file__).resolve().parent
def historical():
 p=ROOT/'TOKEN_RESULTS_V50.zip'
 require(hashlib.sha256(p.read_bytes()).hexdigest()=='61d5991e261bcade54e7f2dc9e1b4d5d46ed1c3104365b8ae9cc724c2811013c','Wrong V50 input')
 T={t['id']:t for t in cases()};out={}
 with zipfile.ZipFile(p) as z:
  for r in json.loads(z.read('traces.json')):
   arm=r['request']['arm'];name=r['request']['task']
   if arm not in ('C','D','H'):continue
   s=replay(T[name],arm,r['trace']);require(verify(T[name],s)==r['objective'],'V50 mismatch')
   out[name,arm]=s
 require(len(out)==36,'missing history');return out
def assess(t,code):
 start=now();result=repair(t,code);mid=now();check(t,result);end=now()
 return dict(initial=verify(t,code)['certificate'],result=result,search_ns=mid-start,check_ns=end-mid)
def audit_record(t,drafts):
 tick=now();solutions=conventional(t);mid=now()
 require(len(set(solutions))==8 and all(sat(t,x) for x in solutions),'baseline')
 opt=min(x.count('1') for x in solutions);end=now()
 records={}
 for a in ['C','D']:
  tick2=now();s=symbolic(t,a);elapsed=now()-tick2
  records['solo'+a]=dict(build_ns=elapsed,**assess(t,s))
 for a,code in drafts.items():records[a]=assess(t,code)
 for x in records.values():
  r=x['result'];require(r['lower']<=opt<=r['upper'],'bad interval')
 return dict(task=t,opt=opt,linear_ns=mid-tick,linear_check_ns=end-mid,records=records)
if __name__=='__main__':
 from tasks51 import tasks
 old=historical()
 for t in [*cases(),*tasks()]:
  r=audit_record(t,{a:s for (i,a),s in old.items() if i==t['id']})
  print(t['id'],'passed')
 print('Checked historical drafts, new tasks and controls. No model used.')
