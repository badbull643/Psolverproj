"""Post-primary, descriptive cap-only diagnostic; not part of frozen score.
Rerun unresolved inherited general tasks with 4x nominal paid cap and
same six-second internal wall limit. Cold isolated subprocesses.
"""
import json,time
from pathlib import Path
from run import run
from score_v185 import match
from psolve import mission as M,mission_engine as E,agenda_engine as A,composition_engine as N,synthesis_engine as S,lazy_engine as P,literal_eval as L,real_symbolic as Z
ROOT=Path(__file__).resolve().parents[1]
refs=E.read(ROOT/'cases/references.json');out=[]
for j in E.read(ROOT/'cases/jobs.json'):
 if j['cohort'] in ('new_design','v190_fresh'):continue
 old=E.read(ROOT/'results'/j['cohort']/'agenda'/j['id']/'answer.json')
 if old.get('verified'):continue
 a=dict(j,cap=j['cap']*4)
 r=run(a,'agenda','budget4');d=M.normalize(E.read(ROOT/j['input']));ok=False;err=None
 try:
  if r.get('verified'):
   f={'agenda':A.verify,'composed':N.verify,'synthesized':S.verify,'lazy':P.verify,'literal':L.verify,'real-cells':Z.verify,'real-box':Z.verify_box}[r['chosen']]
   v,*_=f(d,r['certificate'],a['cap'],time.monotonic()+30)
   ok=E.norm(v)==r['answer'] and match(r['answer'],refs[j['cohort']][j['id']]['answer']) and r['total_paid']<=a['cap']
 except Exception as ex:err=repr(ex)
 proc=E.read(ROOT/'budget4'/j['cohort']/'agenda'/j['id']/'process.json')
 out.append(dict(cohort=j['cohort'],id=j['id'],cap=a['cap'],old_cap=j['cap'],verified=bool(r.get('verified')),checked_correct=ok,answer=r.get('answer'),reference=refs[j['cohort']][j['id']]['answer'],route=r.get('chosen'),paid=r.get('total_paid'),wall=proc['wall'],cpu=proc['cpu'],reason=r.get('reason'),replay_error=err,structure=r.get('structure')))
 E.dump(ROOT/'budget_probe.json',out)
