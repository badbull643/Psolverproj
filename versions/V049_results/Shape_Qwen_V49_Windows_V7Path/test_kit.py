"""Bookkeeping only. No model or generated responses."""
from qwen49 import *
import tempfile,contextlib
def fails(fn):
 try:fn()
 except (ValueError,FileNotFoundError):return
 raise AssertionError('should reject')
p=locked()
with tempfile.TemporaryDirectory(dir=ROOT) as td:
 d=Path(td);ids=[secrets.token_hex(8) for _ in range(18)]
 meta=dict(ids=ids,config={'plan':sha(canon(p))},run='offline-missing-row-test')
 write(d/'private.json',meta)
 def row(i):
  return dict(id=ids[i],request=p['schedule'][i],run=meta['run'],text='',status='failed',tokens=None,finish=None,prompt_tokens=None,wall_ns=0,build_ns=0,tokenize_ns=0,setup_ns=0)
 def put(i,x):write(d/(ids[i]+'.json'),x)
 put(1,row(1));fails(lambda:loadrun(d,p))
 put(0,row(0));assert len(loadrun(d,p)[1])==2;fails(lambda:export(d,p))
 put(0,dict(row(0),request=p['schedule'][1]));fails(lambda:loadrun(d,p))
 put(0,row(0))
 for i in range(2,18):put(i,row(i))
 with contextlib.redirect_stdout(io.StringIO()):export(d,p)
 with zipfile.ZipFile(d/'BLIND.zip') as z:
  assert set(z.namelist())=={i+'.txt' for i in ids}|{'RUBRIC.md','grades.csv'}
  for i,req in zip(ids,p['schedule']):
   text=z.read(i+'.txt').decode()
   assert text==statement(next(t for t in tasks() if t['id']==req['task']))+'\n\nRESPONSE\n[No answer]'
  g=z.read('grades.csv').decode()
 f=d/'test.csv';f.write_text(g);fails(lambda:analyse(d,p,f))
 f.write_text(g.replace(',,',',1,'));fails(lambda:analyse(d,p,f))
 f.write_text(g.replace(',,',',0,'))
 with contextlib.redirect_stdout(io.StringIO()):analyse(d,p,f)
 assert sum(read(d/'summary.json').values())==0
 fails(lambda:get_model(argparse.Namespace(model=str(f)),p))
 print('Passed schedule, gaps, resume prefix, archive fields, blank grades, impossible passes, missing-output accounting and wrong weights. No inference.')
