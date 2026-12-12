"""Offline replay and post-grading diagnostic. Python 3.12, standard library."""
import collections,csv,hashlib,io,itertools,json,sys,tempfile,zipfile,subprocess,re
from pathlib import Path
from time import perf_counter_ns
from render import certificate,prose
if not __debug__:raise ValueError('Use without -O')
root=Path(__file__).resolve().parent
def archive(name,digest):
 p=root/name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
 z=zipfile.ZipFile(p)
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 return z
def readcsv(blob):return list(csv.DictReader(io.StringIO(blob.decode('utf-8-sig'))))
def store(name,raw):
 p=root/name
 if p.exists():assert p.read_bytes()==raw,name
 else:p.write_bytes(raw)
def table(name,rows):
 b=io.StringIO()
 w=csv.DictWriter(b,fieldnames=list(rows[0]))
 w.writeheader();w.writerows(rows)
 store(name,b.getvalue().encode())
with tempfile.TemporaryDirectory(dir=root) as td:
 d=Path(td)
 with archive('V51_Blind_Grading_Checkpoint.zip','a563f6b7a53ffc2507b46f8fb2c7ad43b2b1a8bd7fcad120662802d1d2a27da6') as bc:
  bc.extractall(d/'blind')
  for line in bc.read('SHA256SUMS.txt').decode().splitlines():
   h,f=line.split(maxsplit=1);assert hashlib.sha256(bc.read(f)).hexdigest()==h
  assert subprocess.check_output([sys.executable,'freeze.py'],cwd=d/'blind').decode().splitlines()==bc.read('verification.log').decode().splitlines()
  grades=bc.read('grades.csv')
  ar={row['id']:row for row in readcsv(bc.read('arithmetic.csv'))}
 with archive('Shape_Qwen_V51_Windows.zip','f59a1cda9ff9e6c288054f8b1f6d7aaf6f8d929144da6af041f2f82e634b7a2d') as kit:
  kit.extractall(d/'kit')
 sys.path.insert(0,str(d/'kit'))
 import qwen51 as q
 with archive('PROOF_RESULTS_V51.zip','792775a03e68f264efdee2049f5cf54e4a5add5d65550379d50cb36c157918c6') as result:
  assert result.read('frozen_grades.csv')==grades
  records,summary,manifest,checks=[json.loads(result.read(n+'.json')) for n in ('records','summary','manifest','checks')]
  pairs=result.read('paired.csv')
 p=q.locked()
 assert manifest['plan']==q.sha(q.canon(p)) and manifest['backend']==p['backend'] and manifest['weights']==q.WEIGHT
 assert checks and all(q.replay51(dict(A=[1,2,4,8,16],b=21),'T',c['canary']['trace']).startswith('10101') and 0<=c['logit_delta']<=.05 for c in checks)
 assert len(records)==len(ar)==51 and len({r['run'] for r in records})==1
 assert {r['id'] for r in records}==set(ar)
 assert [r['request'] for r in records]==p['proof']
 attempts=[];linked=[];printed={};jobs=q.requests()
 assert len({x['sha'] for x in jobs})==len(jobs)==51
 scores={r['id']:int(r['complete']) for r in readcsv(grades)}
 with zipfile.ZipFile(d/'blind'/'BLIND_V51.zip') as blind:
  assert blind.read('RUBRIC.md')==(d/'kit'/'RUBRIC.md').read_bytes()
  for job,r in zip(jobs,records):
   q.validate(r,'proof')
   assert r['status']=='ok' and r['finish'] in ['length','stop'] and not r['trace']
   assert r['initial_tokens']+p['limit']<p['context'] and 0<r['tokens']<=p['limit']
   assert r['forward']==r['initial_tokens']+r['tokens']-int(r['finish']=='length')
   assert (r['tokens']==1280)==(r['finish']=='length')
   key=r['id'];i=job['task'];t=q.OLD[i];a=ar[key]
   assert job['sha']==q.sha(job['text'].encode()) and job['sha']==r['request']['sha']
   assert blind.read(key+'.txt')==(q.statement(t)+'\n\nRESPONSE\n'+r['text']).encode()
   assert scores[key]==int(a['complete'])
   vector=a['explicit_optimal_vector_in_response'];orig='';valid='';nadd=''
   if 'Candidate assignment' in job['text']:
    obj=certificate(job['text']);orig=obj['vector'];valid=int(obj['valid']);nadd=obj['adds']
    assert obj['bound']==int(a['optimum'])
    if 'repair' in job['methods']:printed[i]=job['text']
   row=dict(task=i,methods='+'.join(job['methods']),id=key,complete=scores[key],found=int(bool(vector)),explicit_vector=vector,
      supplied=orig,certificate=valid,xor_additions=nadd,limited=int(r['finish']=='length'),input=r['initial_tokens'],
      output=r['tokens'],forward=r['forward'],wall_ns=r['wall_ns'])
   attempts.append(row)
   for m in job['methods']:
    linked.append(dict(task=i,method=m,id=key,complete=scores[key],shared=len(job['methods']),status=r['status'],finish=r['finish'],input_tokens=r['initial_tokens'],tokens=r['tokens'],wall_ns=r['wall_ns']))
 buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=list(linked[0]));w.writeheader();w.writerows(linked)
 assert buf.getvalue().encode()==pairs
 store('paired.csv',pairs);table('unique.csv',attempts)
 methods=('free','linear','hybrid','repair','symbolic')
 index={(r['task'],m):r for r in attempts for m in r['methods'].split('+')}
 assert len(linked)==len(index)==60 and all((i,m) in index for i in q.OLD for m in methods)
 changed=[i for i in q.OLD if index[i,'hybrid']['id']!=index[i,'repair']['id']]
 assert set(changed)=={'P3','P5','N5'}
 print('Plan, blind answers, grades, canary and paired CSV validated.',manifest)
 print('Changed notes',changed)
 print('Setup ns, forward, reset delta',[(c['setup_ns'],c['forward'],c['logit_delta']) for c in checks])
 def totals(xs):
  return {k:sum(x[k] for x in xs) for k in ['complete','found','limited','input','output','forward','wall_ns']}
 print('Unique calls',len(attempts),totals(attempts))
 print('Passes',[(r['task'],r['methods'],r['id']) for r in attempts if r['complete']])
 print('By finish',[(k,totals([x for x in attempts if x['limited']==k])) for k in [0,1]])
 stats=dict(unique_calls=len(attempts),wall_ns=sum(r['wall_ns'] for r in attempts));comp=[]
 for group in ('P','N','both'):
  ids=[i for i in q.OLD if group=='both' or i.startswith(group)]
  sums={}
  for m in methods:
   xs=[index[i,m] for i in ids]
   print(group,m,totals(xs),'certificates and additions', (sum(r['certificate'] for r in xs),sum(r['xor_additions'] for r in xs)) if xs[0]['supplied'] else 'n/a')
   sums[m]=sum(r['complete'] for r in xs)
  for a,b in [('repair','hybrid'),('repair','symbolic'),('symbolic','linear'),('symbolic','free'),('repair','free')]:
   for k in ('complete','found'):
    wins=[[i for i in ids if index[i,x][k]>index[i,y][k]] for x,y in [(a,b),(b,a)]]
    comp.append(dict(group=group,first=a,second=b,outcome=k,first_only=' '.join(wins[0]),second_only=' '.join(wins[1]),tied=len(ids)-sum(map(len,wins))))
    if k=='complete' and (a,b) in [('repair','hybrid'),('repair','symbolic'),('symbolic','linear')]:sums[a+'_vs_'+b]=list(map(len,wins))
  if group!='both':stats[group]=sums
 assert summary==stats
 table('comparisons.csv',comp)
 for i in q.OLD:
  x,y=index[i,'repair'],index[i,'symbolic']
  assert x['supplied']==y['supplied'] and x['certificate']==y['certificate']==1
  print(i,'repair/symbolic',x['supplied'],'XOR adds',x['xor_additions'],y['xor_additions'],'found',x['found'],y['found'])
 assert len(printed)==12
 # Check rejection of known inadequate drafts, damaged assignment and overlapping proof rows.
 def rejects(prompt):
  try:prose('test',prompt)
  except AssertionError:return
  raise AssertionError('Bad draft accepted')
 for j in jobs:
  if j['task'] in changed and 'hybrid' in j['methods']:rejects(j['text'])
 rejects(printed['P6'].replace('01001000','00000000'))
 rejects(printed['P6'].replace('Add equations 1,4 modulo two.', 'Add equations 1,3 modulo two.'))
 print('All five negative rendering tests passed.')
 clock=perf_counter_ns()
 proofs=[prose(i,printed[i]) for i in q.OLD]
 elapsed=perf_counter_ns()-clock
 store('CHECKED_EXAMPLES.md',('# V51 · Repaired drafts as worked proofs\n\nPost-grading demonstration. Each proof uses the exact candidate and equation choices supplied to the repaired condition. The arithmetic and wording were produced by a deterministic template. These are separate from Qwen’s answers and grades.\n\n'+'\n\n'.join(proofs)+'\n').encode())
 print('All 12 repaired drafts rendered. Summary verified.')
 print('Post-hoc parsing, checking and rendering time ns',elapsed)
