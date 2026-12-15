"""Independent scoring of every post-primary 4x paid-budget failure diagnostic."""
import time
from pathlib import Path
from psolve import mission as M,mission_engine as E,program_engine as P,literal_eval as L
from score_v185 import match
ROOT=Path(__file__).resolve().parents[1]
refs=E.read(ROOT/'cases/references.json');rows=[]
for j in E.read(ROOT/'budget_jobs.json'):
 p=ROOT/'budget_diagnostic'/j['cohort']/'learned'/j['id'];r=E.read(p/'answer.json') if (p/'answer.json').exists() else {};proc=E.read(p/'process.json');truth=refs[j['cohort']][j['id']]['answer'];ok=False;error=None
 try:
  if r.get('verified'):
   d=M.normalize(E.read(ROOT/j['input']));v,*_=P.verify(d,r['certificate'],j['cap'],time.monotonic()+30) if r['chosen']=='program' else L.verify(d,r['certificate'],j['cap'],time.monotonic()+30)
   assert E.norm(v)==r['answer'];ok=match(r['answer'],truth)
 except Exception as ex:error=repr(ex)
 rows.append(dict(cohort=j['cohort'],id=j['id'],reference=truth,answer=r.get('answer'),status=r.get('status','process_failure'),correct=ok,verified=r.get('verified',False),reason=r.get('reason'),stage=r.get('stage'),paid=r.get('total_paid'),wall=proc['wall'],replay_error=error,exit=proc['exit'],watchdog=proc['watchdog']))
E.dump(ROOT/'budget_summary.json',rows)
print(len(rows),sum(r['correct'] for r in rows))
