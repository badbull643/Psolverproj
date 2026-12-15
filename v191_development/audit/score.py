"""Reference and replay scoring after primary runs."""
import collections,csv,time
from pathlib import Path
from psolve import mission as M,mission_engine as E,lazy_engine as P,synthesis_engine as S,composition_engine as N,real_symbolic as Z,literal_eval as L,construct_unified as C
from score_v185 import construction,match
from psolve import agenda_engine as A,discovery_engine as B,inference_vm as F
ROOT=Path(__file__).resolve().parents[1]
refs=E.read(ROOT/'cases/references.json');library=E.read(ROOT/'library.json');rows=[];ag=collections.defaultdict(collections.Counter)
def inferred(program):
    if isinstance(program,dict):
        if program.get('op')=='inference':yield program['proof']
        else:
            for k,v in program.items():
                if k not in ('proof','trace'):yield from inferred(v)
    elif isinstance(program,list):
        for v in program:yield from inferred(v)

for j in E.read(ROOT/'cases/jobs.json'):
 d=M.normalize(E.read(ROOT/j['input']))
 for mode in j['modes']:
  p=ROOT/'results'/j['cohort']/mode/j['id'];proc=E.read(p/'process.json');r=E.read(p/'answer.json') if (p/'answer.json').exists() else {}
  status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None
  truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
  try:
   if r:assert r['task_digest']==M.digest(d)
   if verified:
    if d['kind']=='construct':
     checked=bool(construction(d,r));C.verify(d,r['certificate']);ok=True
    else:
     f={'discover':B.verify,'agenda':A.verify,'composed':N.verify,'synthesized':S.verify,'lazy':P.verify,'literal':L.verify,'real-cells':Z.verify,'real-box':Z.verify_box}[r['chosen']]
     v,*_=f(d,r['certificate'],j['cap'],time.monotonic()+30);assert E.norm(v)==r['answer'];checked=True
     assert r['total_paid']<=j['cap']
   if d['kind']=='evaluate':ok=match(r.get('answer'),truth) and status=='certified_exact'
   elif j.get('expected')=='construction':ok=ok and status=='certified_construction'
  except Exception as ex:reason=repr(ex);ok=False;checked=False
  cert=r.get('certificate') or {};a0=r if r.get('chosen')=='composed' else r.get('composition_attempt',{})
  stat=a0.get('stats',{});st=r.get('structure',{})
  astat=r.get('agenda',{}).get('stats',{})
  methods=list(inferred(cert.get('program')))
  try:
   for f in methods:
    if f.get('learned'):
     fragment=F.fragment(f)
     assert mode=='learned' and any(x['input']==fragment['input'] and x['ops']==fragment['ops'] for x in library),'foreign learned method claim'
  except Exception as ex:reason=repr(ex);ok=False;checked=False
  instr=collections.Counter(step['rule'] for f in methods for step in f['steps'])
  learned=sum(bool(f.get('learned')) for f in methods)

  row=dict(inference_programs=len(methods),learned_invocations=learned,inference_rules=dict(instr),agenda_proposed=astat.get('proposed',0),agenda_started=astat.get('started',0),suspensions=astat.get('suspended',0),resumptions=astat.get('resumed',0),holes=astat.get('open_hole',0),solved_obligations=astat.get('solved_obligation',0),search_reuse=astat.get('reused_subproof',0),shared_open=astat.get('shared_open_obligation',0),memo_hits=r.get('replay_memo_hits',0)+astat.get('checked_memo_hits',0),cohort=j['cohort'],id=j['id'],mode=mode,status=status,correct=bool(ok),checked=bool(checked),verified=verified,answer=r.get('answer'),reference=truth,chosen=r.get('chosen'),transformation=cert.get('transformation'),wall=proc['wall'],cpu=proc['cpu'],paid=r.get('total_paid',0),replay_error=reason,watchdog=proc['watchdog'],exit=proc['exit'],training_overlap=j.get('training_overlap',False),template_calls=stat.get('template_calls',0),depth=st.get('depth',0),operations=st.get('operations',{}),states=stat.get('states'),merged=stat.get('merged'),stage=r.get('stage'),failure=r.get('reason'),proposal_failure=a0.get('reason'),proposal_paid=a0.get('paid',0))
  E.dump(p/'replay.json',row);rows.append(row);a=ag[j['cohort']+'/'+mode];a['total']+=1;a['correct']+=ok;a['checked_correct']+=bool(ok and checked);a['wrong_claim']+=bool(not ok and verified);a['replay_errors']+=bool(reason);a['wall']+=proc['wall'];a['cpu']+=proc['cpu'];a['paid']+=row['paid'];a['template_calls']+=row['template_calls'];a['template_tasks']+=bool(row['template_calls']);a['new_proofs']+=bool(ok and checked and row['chosen'] in ('discover','agenda','composed'));a['process_failures']+=proc['exit']!=0 or proc['watchdog']
  for key in ('inference_programs','learned_invocations','agenda_proposed','agenda_started','suspensions','resumptions','holes','solved_obligations','search_reuse','shared_open','memo_hits'):a[key]+=row[key]
  print(row['cohort'],row['id'],mode,status,ok,checked,reason,flush=True)
E.dump(ROOT/'aggregates.json',ag);E.dump(ROOT/'summary.json',dict(aggregates=ag,rows=rows))
with (ROOT/'outcomes.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
